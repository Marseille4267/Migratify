import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from fakes import FakeApi, song

from migratify.client import YouTubeMusic
from migratify.web.app import running_instance
from migratify.web.controller import Controller, UiError
from migratify.web.server import KEY_HEADER, AppServer

CURL = ("curl 'https://music.youtube.com/youtubei/v1/browse' "
        "-H 'cookie: __Secure-3PAPISID=test-value' -H 'x-goog-authuser: 0'")
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 16


def csv_bytes(*rows):
    lines = ["Track Name,Artist Name(s),Duration (ms)"]
    lines += [f"{title},{artist},{seconds * 1000}" for title, artist, seconds in rows]
    return "\n".join(lines).encode("utf-8")


FIRST = ("Alpha", "Band", 200)
SECOND = ("Bravo", "Band", 180)
LONGER = ("Delta", "Band", 150)  # only a much longer version exists


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.api = FakeApi([song("a", *FIRST), song("b", *SECOND), song("d", "Delta", "Band", 300)])
        self.revealed = []
        self.controller = self.make()

    def make(self):
        def open_client(path=None):
            return YouTubeMusic(self.api, sleep=lambda _: None)

        controller = Controller(self.root, open_client=open_client, anonymous=open_client,
                                reveal=self.revealed.append, pause=0)
        self.addCleanup(controller.shutdown)
        return controller

    def finish(self):
        self.controller.worker.join(10)
        self.assertFalse(self.controller.snapshot()["job"]["running"])
        return self.controller.snapshot()

    def codes(self):
        return [entry["code"] for entry in self.controller.snapshot()["log"] if entry["code"]]

    def fails_with(self, code, action, *args, **kwargs):
        with self.assertRaises(UiError) as caught:
            action(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)


class ControllerTest(Base):
    def test_liked_songs_end_up_in_file_order(self):
        self.controller.link(CURL)
        self.assertEqual(self.controller.snapshot()["account"], "Tester")
        self.controller.load_csv("mine.csv", csv_bytes(FIRST, SECOND))
        self.controller.start(destination="liked")
        state = self.finish()
        self.assertEqual(self.api.liked, ["b", "a"])  # the newest like is shown first
        self.assertEqual(state["stats"]["migrated"], 2)
        self.assertEqual((state["job"]["done"], state["job"]["added"]), (2, 2))
        self.assertIn("summary", self.codes())

    def test_dry_run_needs_no_account_and_changes_nothing(self):
        self.controller.load_csv("mine.csv", csv_bytes(FIRST))
        self.fails_with("err_auth_first", self.controller.start, destination="liked")
        self.controller.start(destination="liked", dry_run=True)
        self.finish()
        self.assertEqual(self.api.liked, [])
        self.assertTrue(os.path.exists(self.controller.dry_report_path))

    def test_start_explains_what_is_missing(self):
        self.controller.link(CURL)
        self.fails_with("err_csv_first", self.controller.start)
        self.controller.load_csv("mine.csv", csv_bytes(FIRST))
        self.fails_with("err_pick_playlist", self.controller.start, destination="existing")
        self.fails_with("csv_empty", self.controller.load_csv, "empty.csv", b"")

    def test_running_again_continues_the_same_playlist(self):
        self.controller.link(CURL)
        self.controller.load_csv("Road.csv", csv_bytes(FIRST, SECOND))
        for _ in range(2):
            self.controller.start(destination="new")
            self.finish()
        self.assertEqual(self.api.titles, {"PL1": "Road"})
        self.assertEqual(self.api.playlists["PL1"], ["a", "b"])
        self.assertIn("playlist_continued", self.codes())

    def test_existing_playlist(self):
        self.api.create_playlist("Old", "")
        self.controller.link(CURL)
        self.controller.load_csv("mine.csv", csv_bytes(FIRST))
        self.controller.start(destination="existing", playlist_id="PL1")
        self.finish()
        self.assertEqual(self.api.playlists["PL1"], ["a"])

    def test_unmatched_track_can_be_picked_by_hand(self):
        self.controller.link(CURL)
        self.controller.load_csv("mine.csv", csv_bytes(LONGER, ("Ghost", "Nobody", 100)))
        self.controller.start()
        self.finish()
        items = {item["title"]: item for item in self.controller.review()}
        self.assertEqual(set(items), {"Delta", "Ghost"})

        delta = items["Delta"]
        found = self.controller.find(delta["destination"], delta["key"])
        self.assertEqual(found[0]["videoId"], "d")
        self.controller.pick(delta["destination"], delta["key"], "d")
        self.assertEqual(self.api.liked, ["d"])

        ghost = items["Ghost"]
        self.controller.drop(ghost["destination"], ghost["key"])
        self.assertEqual(self.controller.review(), [])
        self.assertEqual(self.controller.snapshot()["stats"], {"migrated": 1, "review": 0})
        self.fails_with("review_gone", self.controller.pick, delta["destination"], delta["key"], "d")

    def test_stop_keeps_what_was_done(self):
        self.controller.link(CURL)
        self.controller.load_csv("mine.csv", csv_bytes(SECOND, FIRST))
        search = self.api.search

        def stop_during_first(query, filter=None):
            self.controller.stop()
            return search(query, filter)

        self.api.search = stop_during_first
        self.controller.start()
        state = self.finish()
        self.assertEqual(state["job"]["done"], 1)
        self.assertIn("stopped_user", self.codes())

    def test_batch_makes_a_playlist_per_file(self):
        self.controller.link(CURL)
        self.fails_with("batch_empty", self.controller.start_batch)
        self.controller.open_batch_folder()
        self.assertEqual(self.revealed, [self.controller.batch_dir])
        for name, track in (("Night", FIRST), ("Run", SECOND)):
            with open(os.path.join(self.controller.batch_dir, f"{name}.csv"), "wb") as handle:
                handle.write(csv_bytes(track))
        self.controller.start_batch()
        self.finish()
        self.assertEqual(self.api.titles, {"PL1": "Night", "PL2": "Run"})
        self.assertEqual(self.api.playlists, {"PL1": ["a"], "PL2": ["b"]})

    def test_rejected_login_keeps_the_saved_session(self):
        self.controller.link(CURL)
        with open(self.controller.auth_path, "rb") as handle:
            saved = handle.read()
        self.api.fail["get_account_info"] = [KeyError("accountName")]
        self.fails_with("auth_rejected", self.controller.link, CURL.replace("test-value", "other"))
        self.fails_with("auth_url", self.controller.link, "https://music.youtube.com/")
        with open(self.controller.auth_path, "rb") as handle:
            self.assertEqual(handle.read(), saved)

    def test_saved_session_and_settings_survive_a_restart(self):
        self.controller.link(CURL)
        self.controller.configure(lang="en", theme="light")
        self.controller.set_background(PNG)
        self.fails_with("bad_image", self.controller.set_background, b"<svg/>")

        again = self.make()
        again.connect_saved()
        state = again.snapshot()
        self.assertEqual((state["lang"], state["theme"], state["account"]), ("en", "light", "Tester"))
        self.assertEqual(again.background(), (PNG, "image/png"))
        again.clear_background()
        self.assertIsNone(again.background())

        again.sign_out()
        self.assertFalse(os.path.exists(again.auth_path))
        self.assertFalse(again.snapshot()["connected"])

    def test_reset_and_clear_history(self):
        self.controller.link(CURL)
        self.controller.load_csv("mine.csv", csv_bytes(FIRST, ("Ghost", "Nobody", 100)))
        self.controller.start()
        self.finish()
        self.controller.reset_progress()
        self.assertEqual(self.controller.snapshot()["stats"], {"migrated": 1, "review": 0})
        self.controller.clear_history()
        self.assertEqual(self.controller.snapshot()["stats"]["migrated"], 0)


class ServerTest(Base):
    def setUp(self):
        super().setUp()
        self.server = AppServer(self.controller, grace=0.3, first_grace=30)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        self.addCleanup(self.thread.join, 10)
        self.addCleanup(self.server.closing.set)
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(self, path, data=None, key=True, **headers):
        if key:
            headers[KEY_HEADER] = self.server.key
        request = urllib.request.Request(f"http://127.0.0.1:{self.server.server_port}{path}",
                                         data=data, headers=headers)
        return self.opener.open(request, timeout=10)

    def status(self, *args, **kwargs):
        try:
            with self.request(*args, **kwargs) as response:
                return response.status
        except urllib.error.HTTPError as error:
            error.close()
            return error.code

    def post(self, name, body=None, **headers):
        data = body if isinstance(body, bytes) else json.dumps(body or {}).encode()
        with self.request(f"/api/{name}", data=data, **headers) as response:
            return json.load(response)

    def test_page_is_served_but_the_api_needs_the_key(self):
        for path in ("/", "/app.js", "/app.css", "/icon.svg"):
            self.assertEqual(self.status(path, key=False), 200, path)
        self.assertEqual(self.status("/api/stream", key=False), 403)
        self.assertEqual(self.status("/api/signOut", data=b"{}", key=False), 403)
        self.assertEqual(self.status("/api/ping", data=b"{}", Host="evil.example"), 403)
        self.assertEqual(self.status("/../controller.py", key=False), 404)
        self.assertEqual(self.status("/api/nothing", data=b"{}"), 404)

    def test_actions_and_errors(self):
        self.assertTrue(self.post("ping")["ok"])
        self.assertEqual(self.post("start", {"destination": "liked"})["error"], "err_auth_first")
        self.assertTrue(self.post("csv", csv_bytes(FIRST), **{"X-Filename": "%D0%BC.csv"})["ok"])
        self.assertEqual(self.controller.snapshot()["csv"], {"name": "м.csv", "count": 1})

    def test_stream_reports_state_and_server_stops_when_the_window_closes(self):
        response = self.request("/api/stream")
        state = json.loads(response.readline())
        self.assertFalse(state["connected"])
        self.post("csv", csv_bytes(FIRST), **{"X-Filename": "one.csv"})
        for _ in range(50):
            line = response.readline().strip()
            if line and json.loads(line)["csv"]:
                break
        else:
            self.fail("the new file never reached the stream")
        response.close()
        self.thread.join(15)
        self.assertFalse(self.thread.is_alive())

    def test_second_launch_finds_the_running_window(self):
        lock = os.path.join(self.root, "window.json")
        self.assertIsNone(running_instance(lock))
        with open(lock, "w", encoding="utf-8") as handle:
            json.dump({"port": self.server.server_port, "key": self.server.key}, handle)
        self.assertEqual(running_instance(lock), self.server.url)
        with open(lock, "w", encoding="utf-8") as handle:
            json.dump({"port": self.server.server_port, "key": "stale"}, handle)
        self.assertIsNone(running_instance(lock))

    def test_quit_says_goodbye(self):
        with self.request("/api/stream") as response:
            response.readline()
            self.assertTrue(self.post("quit")["ok"])
            self.assertIn(b'"bye"', response.read())


if __name__ == "__main__":
    unittest.main()
