"""Everything the window can do. Knows nothing about HTTP, so it can be tested."""

import collections
import copy
import itertools
import json
import os
import subprocess
import sys
import threading
import time

from ytmusicapi import YTMusic

from .. import engine, session
from ..auth import AuthError
from ..client import Blocked, Offline, SessionExpired, YouTubeMusic
from ..store import LIKED, Store, playlist_destination
from ..tracks import CsvError, Track, read_csv, read_csv_bytes

LOG_LIMIT = 200
THEMES = ("dark", "light")
LANGUAGES = ("en", "ru")


class UiError(Exception):
    """A problem to show the user; code is translated by the page."""

    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code = code
        self.detail = detail


def open_folder(path):
    if os.name == "nt":
        os.startfile(path)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])


def open_anonymous():
    """Search needs no account, so a dry run works before signing in."""
    return YouTubeMusic(YTMusic())


def image_type(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def idle_job():
    return {"running": False, "stopping": False, "kind": "single", "dry": False,
            "total": 0, "done": 0, "added": 0, "found": 0, "skipped": 0,
            "review": 0, "error": 0, "started": 0.0, "elapsed": 0}


class Controller:
    def __init__(self, root, open_client=YouTubeMusic.open, anonymous=open_anonymous,
                 reveal=open_folder, pause=0.5):
        self.root = root
        self.open_client = open_client
        self.anonymous = anonymous
        self.reveal = reveal
        self.pause = pause

        data = os.path.join(root, "data")
        self.auth_path = os.path.join(data, "browser.json")
        self.legacy_auth_path = os.path.join(root, "oauth.json")
        self.headers_path = os.path.join(root, "headers.txt")
        self.failed_path = os.path.join(root, "failed_songs.csv")
        self.dry_report_path = os.path.join(data, "dry_run.csv")
        self.settings_path = os.path.join(data, "settings.json")
        self.background_path = os.path.join(data, "background")
        self.batch_dir = os.path.join(root, "csv_batch")

        self.changed = threading.Condition(threading.RLock())
        self.exclusive = threading.RLock()  # held by anything that edits the store
        self.stop_event = threading.Event()
        self.worker = None
        self.version = 0
        self.client = None
        self.account = None
        self.connecting = False
        self.csv = None  # (file name, tracks)
        self.playlists = []
        self.batch = []
        self.job = idle_job()
        self.entries = collections.deque(maxlen=LOG_LIMIT)
        self.entry_ids = itertools.count(1)
        self.settings = {"lang": None, "theme": "dark", "background": None, "backgroundVersion": 0}
        self._load_settings()
        self.store = Store(os.path.join(data, "state.json"))
        self.stats = {}
        self._refresh_stats()
        self._refresh_batch()
        if self.store.damaged_backup:
            self.log("warn", "state_damaged", path=self.store.damaged_backup)

    # -- state ---------------------------------------------------------
    def _touch(self):
        with self.changed:
            self.version += 1
            self.changed.notify_all()

    def log(self, kind, code=None, text="", match="", **params):
        with self.changed:
            self.entries.append({"id": next(self.entry_ids), "kind": kind, "code": code,
                                 "text": text, "match": match, "params": params})
            self._touch()

    def _refresh_stats(self):
        with self.changed:
            self.stats = {"migrated": self.store.done_count(),
                          "review": len(self.store.review_items())}
            self._touch()

    def snapshot(self):
        with self.changed:
            job = dict(self.job)
            if job["running"]:
                job["elapsed"] = int(time.monotonic() - job["started"])
            del job["started"]
            return copy.deepcopy({
                "version": self.version,
                "lang": self.settings["lang"],
                "theme": self.settings["theme"],
                "background": self.settings["backgroundVersion"] if self.settings["background"] else 0,
                "connected": self.client is not None,
                "account": self.account,
                "connecting": self.connecting,
                "csv": {"name": self.csv[0], "count": len(self.csv[1])} if self.csv else None,
                "stats": self.stats,
                "job": job,
                "log": list(self.entries),
                "playlists": self.playlists,
                "batch": self.batch,
            })

    def wait(self, known_version, timeout):
        """A fresh snapshot once something changed, or None after the timeout."""
        with self.changed:
            if self.version == known_version:
                self.changed.wait(timeout)
            if self.version == known_version:
                return None
            return self.snapshot()

    def _require_idle(self):
        if self.job["running"]:
            raise UiError("busy")

    def _require_account(self):
        if self.client is None:
            raise UiError("err_auth_first")

    def _guard(self, action):
        """Run a foreground request, turning service failures into messages."""
        try:
            return action()
        except SessionExpired:
            self._disconnect()
            raise UiError("stopped_session")
        except Blocked:
            raise UiError("stopped_blocked")
        except Offline:
            raise UiError("stopped_offline")

    # -- settings ------------------------------------------------------
    def _load_settings(self):
        try:
            with open(self.settings_path, encoding="utf-8") as handle:
                saved = json.load(handle)
            self.settings.update({k: v for k, v in saved.items() if k in self.settings})
        except (OSError, ValueError, AttributeError):
            pass  # first run, or an unreadable file: defaults are fine

    def _save_settings(self):
        os.makedirs(os.path.dirname(self.settings_path), exist_ok=True)
        with open(self.settings_path, "w", encoding="utf-8") as handle:
            json.dump(self.settings, handle)
        self._touch()

    def configure(self, lang=None, theme=None):
        if lang in LANGUAGES:
            self.settings["lang"] = lang
        if theme in THEMES:
            self.settings["theme"] = theme
        self._save_settings()

    def set_background(self, data):
        mime = image_type(data)
        if not mime:
            raise UiError("bad_image")
        os.makedirs(os.path.dirname(self.background_path), exist_ok=True)
        with open(self.background_path, "wb") as handle:
            handle.write(data)
        self.settings["background"] = mime
        self.settings["backgroundVersion"] += 1
        self._save_settings()

    def clear_background(self):
        if os.path.exists(self.background_path):
            os.remove(self.background_path)
        self.settings["background"] = None
        self._save_settings()

    def background(self):
        if not self.settings["background"] or not os.path.exists(self.background_path):
            return None
        with open(self.background_path, "rb") as handle:
            return handle.read(), self.settings["background"]

    # -- account -------------------------------------------------------
    def _connecting(self, value):
        self.connecting = value
        self._touch()

    def _signed_in(self, client, name):
        self.client = client
        self.account = name
        self.log("good", "auth_ok", name=name)
        self.refresh_playlists()

    def _disconnect(self):
        self.client = None
        self.account = None
        self.playlists = []
        self._touch()

    def connect_saved(self):
        """Sign in with whatever an earlier run left behind."""
        self._connecting(True)
        try:
            for path in (self.auth_path, self.legacy_auth_path):
                if os.path.exists(path):
                    try:
                        client = self.open_client(path)
                        self._signed_in(client, client.account_name())
                    except Offline:
                        self.log("warn", "auth_offline")
                    except Exception:
                        self.log("warn", "auth_saved_expired")
                    return
            if os.path.exists(self.headers_path):
                try:
                    text = session.read_headers_file(self.headers_path)
                    self._signed_in(*session.sign_in_with(text, self.auth_path, self.open_client))
                except Exception:
                    self.log("warn", "auth_saved_expired")
        finally:
            self._connecting(False)

    def link(self, text):
        self._require_idle()
        self._connecting(True)
        try:
            client, name = session.sign_in_with(text, self.auth_path, self.open_client)
        except AuthError as error:
            raise UiError(f"auth_{error.code}")
        except Offline:
            raise UiError("auth_offline")
        except Exception:
            raise UiError("auth_rejected")
        finally:
            self._connecting(False)
        self._signed_in(client, name)

    def sign_out(self):
        self._require_idle()
        for path in (self.auth_path, self.legacy_auth_path, self.headers_path):
            if os.path.exists(path):
                os.remove(path)
        self._disconnect()
        self.log("info", "signed_out")

    def refresh_playlists(self):
        if self.client is None:
            return
        try:
            self.playlists = [
                {"id": p["playlistId"], "title": p.get("title") or "?", "count": p.get("count")}
                for p in self.client.playlists()
            ]
        except SessionExpired:
            self._disconnect()
        except Exception:
            self.log("warn", "playlists_failed")
        self._touch()

    # -- files ---------------------------------------------------------
    def load_csv(self, name, data):
        self._require_idle()
        try:
            tracks = read_csv_bytes(data)
        except CsvError as error:
            raise UiError(f"csv_{error.code}", error.detail)
        except Exception as error:
            raise UiError("internal", str(error))
        self.csv = (os.path.basename(name) or "library.csv", tracks)
        self.log("info", "csv_loaded", name=self.csv[0], count=len(tracks))

    def _batch_files(self):
        if not os.path.isdir(self.batch_dir):
            return []
        return sorted(f for f in os.listdir(self.batch_dir) if f.lower().endswith(".csv"))

    def _read_batch(self):
        """(file name, tracks or None if it can't be read) for every CSV."""
        result = []
        for name in self._batch_files():
            try:
                result.append((name, read_csv(os.path.join(self.batch_dir, name))))
            except Exception:
                result.append((name, None))
        return result

    def _refresh_batch(self):
        self.batch = [{"name": name, "count": len(tracks) if tracks else None}
                      for name, tracks in self._read_batch()]
        self._touch()

    def refresh_batch(self):
        self._refresh_batch()

    def open_batch_folder(self):
        os.makedirs(self.batch_dir, exist_ok=True)
        self.reveal(self.batch_dir)
        self._refresh_batch()

    # -- migration -----------------------------------------------------
    def start(self, destination="liked", name="", playlist_id="", smart=True,
              reverse=False, dry_run=False):
        if destination not in ("liked", "new", "existing"):
            raise UiError("internal", "unknown destination")
        with self.exclusive:
            self._require_idle()
            if not dry_run:
                self._require_account()
            if not self.csv:
                raise UiError("err_csv_first")
            chosen = next((p for p in self.playlists if p["id"] == playlist_id), None)
            if destination == "existing" and not dry_run and not chosen:
                raise UiError("err_pick_playlist")
            file_name, tracks = self.csv
            name = name.strip() or os.path.splitext(file_name)[0]
            self._begin("single", len(tracks), dry_run)

        def job():
            client = self.client or self.anonymous()
            target = None
            if not dry_run:
                if destination == "liked":
                    target = LIKED
                    self.store.name_destination(LIKED, "liked")
                elif destination == "new":
                    target = self._playlist_named(client, name)
                else:
                    target = playlist_destination(chosen["id"])
                    self.store.name_destination(target, chosen["title"])
            queue = tracks if dry_run else engine.ordered(tracks, target, reverse)
            self._migrate(client, queue, target, smart, dry_run)

        self._spawn(job)

    def start_batch(self, smart=True):
        with self.exclusive:
            self._require_idle()
            self._require_account()
            files = [(name, tracks) for name, tracks in self._read_batch() if tracks]
            if not files:
                raise UiError("batch_empty")
            self._begin("batch", sum(len(tracks) for _, tracks in files), False)

        def job():
            for file_name, tracks in files:
                if self.stop_event.is_set() or self.client is None:
                    break
                name = os.path.splitext(file_name)[0]
                self.log("info", "batch_file", name=name, count=len(tracks))
                target = self._playlist_named(self.client, name)
                if self._migrate(self.client, tracks, target, smart, False).stopped:
                    break

        self._spawn(job)

    def stop(self):
        if self.job["running"]:
            self.stop_event.set()
            self.job["stopping"] = True
            self._touch()

    def shutdown(self, timeout=30):
        self.stop()
        if self.worker:
            self.worker.join(timeout)

    def _playlist_named(self, client, name):
        known = engine.remembered_playlist(client, self.store, name)
        if known:
            self.log("info", "playlist_continued", name=name)
            return playlist_destination(known)
        playlist_id = client.create_playlist(name)
        self.store.remember_playlist(name, playlist_id)
        self.store.save()
        self.log("good", "playlist_created", name=name)
        return playlist_destination(playlist_id)

    def _begin(self, kind, total, dry_run):
        self.stop_event.clear()
        with self.changed:
            self.job = dict(idle_job(), running=True, kind=kind, total=total,
                            dry=dry_run, started=time.monotonic())
            self._touch()

    def _spawn(self, job):
        def run():
            try:
                job()
            except SessionExpired:
                self._disconnect()
                self.log("warn", "stopped_session")
            except Blocked:
                self.log("warn", "stopped_blocked")
            except Offline:
                self.log("warn", "stopped_offline")
            except Exception as error:
                self.log("error", "internal", detail=f"{type(error).__name__}: {error}")
            finally:
                try:
                    self.store.save()
                    self._refresh_stats()
                    self.refresh_playlists()
                finally:
                    with self.changed:
                        self.job["elapsed"] = int(time.monotonic() - self.job["started"])
                        self.job["running"] = False
                        self.job["stopping"] = False
                        self._touch()

        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()

    def _migrate(self, client, tracks, target, smart, dry_run):
        outcomes = []

        def on_outcome(outcome):
            outcomes.append(outcome)
            match = outcome.match
            with self.changed:
                self.job["done"] += 1
                self.job[outcome.status] += 1
                self.log(outcome.status, text=outcome.track.label,
                         match=f"{', '.join(match.artists)} - {match.title}" if match else "",
                         reason=outcome.detail)
                self._refresh_stats()

        summary = engine.migrate(tracks, client, self.store, target, smart=smart,
                                 dry_run=dry_run, on_outcome=on_outcome,
                                 should_stop=self.stop_event.is_set, pause=self.pause)
        counts = {key: getattr(summary, key) for key in
                  ("processed", "total", "added", "found", "skipped", "review", "errors")}
        self.log("good", "summary_dry" if dry_run else "summary", **counts)
        if dry_run:
            engine.write_dry_report(self.dry_report_path, outcomes)
            self.log("info", "dry_report", path=self.dry_report_path)
        elif self.store.export_review(self.failed_path) and summary.review:
            self.log("info", "failed_saved", path=self.failed_path)
        if summary.stopped:
            last = next((o.detail for o in reversed(outcomes) if o.status == "error"), "")
            self.log("warn", f"stopped_{summary.stopped}", detail=last)
            if summary.stopped == "session":
                self._disconnect()
        return summary

    # -- review --------------------------------------------------------
    def review(self):
        with self.exclusive:
            self._require_idle()
            return [
                {"destination": destination, "key": key, "artists": entry["artists"],
                 "title": entry["title"], "duration": entry["duration"],
                 "reason": entry["reason"], "where": self.store.destination_name(destination)}
                for destination, key, entry in self.store.review_items()
            ]

    def _entry(self, destination, key):
        entry = self.store.data["review"].get(destination, {}).get(key)
        if not entry:
            raise UiError("review_gone")
        return entry

    def find(self, destination, key):
        with self.exclusive:
            self._require_idle()
            entry = self._entry(destination, key)
        track = Track(entry["title"], tuple(entry["artists"]), entry["duration"],
                      entry["row"], entry.get("album", ""))
        client = self.client or self.anonymous()
        candidates = self._guard(lambda: engine.find_match(client, track)[1][:5])
        return [{"videoId": c.video_id, "title": c.title, "artists": list(c.artists),
                 "duration": c.duration} for c in candidates]

    def pick(self, destination, key, video_id):
        with self.exclusive:
            self._require_idle()
            self._require_account()
            entry = self._entry(destination, key)
            if not video_id:
                raise UiError("internal", "no video id")
            self._guard(lambda: engine.add_to(self.client, destination, video_id))
            self.store.mark_done(destination, key, video_id)
            self._review_changed()
            self.log("added", text=" - ".join(filter(None, [", ".join(entry["artists"]), entry["title"]])))

    def drop(self, destination, key):
        with self.exclusive:
            self._require_idle()
            self.store.drop_review(destination, key)
            self._review_changed()

    def _review_changed(self):
        self.store.save()
        self.store.export_review(self.failed_path)
        self._refresh_stats()

    def reset_progress(self):
        """Clear the counters and the list of failed tracks."""
        with self.exclusive:
            self._require_idle()
            self.store.clear_review()
            self.store.export_review(self.failed_path)
            with self.changed:
                self.job = idle_job()
                self.entries.clear()
            self._refresh_stats()
            self.log("info", "progress_reset")

    def clear_history(self):
        """Forget what was migrated; the same tracks can then be added again."""
        with self.exclusive:
            self._require_idle()
            self.store.clear_history()
            self._refresh_stats()
            self.log("info", "history_cleared")
