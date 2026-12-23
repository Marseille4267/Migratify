"""The local server behind the window.

It can act on the user's YouTube Music account, so it listens on 127.0.0.1 only
and every API request must carry a key that is new on each start. Web pages
elsewhere in the browser can neither read it nor send that header here.
"""

import hmac
import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

from .controller import UiError

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
}
MAX_BODY = 20 * 1024 * 1024
KEY_HEADER = "X-Migratify-Key"


def _text(body, name):
    return str(body.get(name) or "")


ACTIONS = {
    "ping": lambda c, b: None,
    "link": lambda c, b: c.link(_text(b, "text")),
    "signOut": lambda c, b: c.sign_out(),
    "start": lambda c, b: c.start(
        destination=_text(b, "destination"), name=_text(b, "name"),
        playlist_id=_text(b, "playlistId"), smart=bool(b.get("smart")),
        reverse=bool(b.get("reverse")), dry_run=bool(b.get("dryRun"))),
    "startBatch": lambda c, b: c.start_batch(smart=bool(b.get("smart"))),
    "stop": lambda c, b: c.stop(),
    "review": lambda c, b: c.review(),
    "find": lambda c, b: c.find(_text(b, "destination"), _text(b, "key")),
    "pick": lambda c, b: c.pick(_text(b, "destination"), _text(b, "key"), _text(b, "videoId")),
    "drop": lambda c, b: c.drop(_text(b, "destination"), _text(b, "key")),
    "resetProgress": lambda c, b: c.reset_progress(),
    "clearHistory": lambda c, b: c.clear_history(),
    "settings": lambda c, b: c.configure(lang=b.get("lang"), theme=b.get("theme")),
    "clearBackground": lambda c, b: c.clear_background(),
    "openBatchFolder": lambda c, b: c.open_batch_folder(),
    "refreshBatch": lambda c, b: c.refresh_batch(),
}


class AppServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, controller, port=0, grace=8.0, first_grace=120.0):
        super().__init__(("127.0.0.1", port), Handler)
        self.controller = controller
        self.key = secrets.token_urlsafe(24)
        self.grace = grace  # after the window is gone
        self.first_grace = first_grace  # waiting for it to appear
        self.closing = threading.Event()
        self.lock = threading.Lock()
        self.streams = 0
        self.seen_window = False
        self.idle_since = time.monotonic()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_port}/#k={self.key}"

    def stream_opened(self):
        with self.lock:
            self.streams += 1
            self.seen_window = True

    def stream_closed(self):
        with self.lock:
            self.streams -= 1
            self.idle_since = time.monotonic()

    def abandoned(self):
        with self.lock:
            limit = self.grace if self.seen_window else self.first_grace
            return self.streams == 0 and time.monotonic() - self.idle_since > limit

    def _watch(self):
        """Stop when the window is closed, saving a migration in progress."""
        while not self.closing.wait(0.5):
            if self.abandoned():
                self.closing.set()
        self.controller.shutdown()
        time.sleep(1.2)  # let open streams say goodbye
        self.shutdown()

    def run(self):
        threading.Thread(target=self._watch, daemon=True).start()
        try:
            self.serve_forever()
        finally:
            self.server_close()

    def handle_error(self, request, client_address):
        pass  # a window closed mid-request is not worth reporting


class Handler(BaseHTTPRequestHandler):
    server_version = "Migratify"

    def log_message(self, *args):
        pass  # there may be no console at all (pythonw)

    # -- helpers -------------------------------------------------------
    def _send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8", errors="replace")
        self._send(status, "application/json; charset=utf-8", body)

    def _local_host(self):
        """Refuse other host names (DNS rebinding)."""
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _authorized(self):
        given = self.headers.get(KEY_HEADER, "")
        return hmac.compare_digest(given.encode("utf-8"), self.server.key.encode("utf-8"))

    # -- requests ------------------------------------------------------
    def do_GET(self):
        path = self.path.split("?")[0]
        if not self._local_host():
            return self._send(403, "text/plain", b"forbidden")
        if path in STATIC:
            name, content_type = STATIC[path]
            with open(os.path.join(STATIC_DIR, name), "rb") as handle:
                return self._send(200, content_type, handle.read())
        if not path.startswith("/api/"):
            return self._send(404, "text/plain", b"not found")
        if not self._authorized():
            return self._send(403, "text/plain", b"forbidden")
        if path == "/api/stream":
            return self._stream()
        if path == "/api/background":
            found = self.server.controller.background()
            if found:
                return self._send(200, found[1], found[0])
        return self._send(404, "text/plain", b"not found")

    def _stream(self):
        """Push the state as one JSON object per line while the window is open."""
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.server.stream_opened()
        version = -1
        try:
            while not self.server.closing.is_set():
                state = self.server.controller.wait(version, timeout=1.0)
                line = ""  # an empty line keeps the connection checked
                if state:
                    version = state["version"]
                    line = json.dumps(state, ensure_ascii=False)
                self.wfile.write((line + "\n").encode("utf-8", errors="replace"))
                self.wfile.flush()
                time.sleep(0.1)  # many tracks a second need not mean many updates
            self.wfile.write(b'{"bye": true}\n')
        except OSError:
            pass
        finally:
            self.server.stream_closed()

    def do_POST(self):
        if not (self._local_host() and self._authorized()):
            return self._send(403, "text/plain", b"forbidden")
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if not 0 <= length <= MAX_BODY:
            return self._json(413, {"ok": False, "error": "too_big", "detail": ""})
        data = self.rfile.read(length)
        name = self.path.split("?")[0].removeprefix("/api/")
        controller = self.server.controller
        try:
            if name == "csv":
                result = controller.load_csv(unquote(self.headers.get("X-Filename", "")), data)
            elif name == "background":
                result = controller.set_background(data)
            elif name == "quit":
                self.server.closing.set()
                result = None
            elif name in ACTIONS:
                body = json.loads(data or b"{}")
                result = ACTIONS[name](controller, body if isinstance(body, dict) else {})
            else:
                return self._json(404, {"ok": False, "error": "internal", "detail": name})
        except UiError as error:
            return self._json(200, {"ok": False, "error": error.code, "detail": error.detail})
        except Exception as error:
            return self._json(200, {"ok": False, "error": "internal",
                                    "detail": f"{type(error).__name__}: {error}"})
        self._json(200, {"ok": True, "data": result})
