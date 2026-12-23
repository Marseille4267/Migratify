"""Starting the server and opening the window."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.request
import webbrowser

from .controller import Controller
from .server import KEY_HEADER, AppServer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WINDOW_SIZE = "1100,820"


def browser_command(url):
    """A Chromium browser in 'app' mode gives a window without tabs or address bar."""
    flags = [f"--app={url}", f"--window-size={WINDOW_SIZE}"]
    if sys.platform == "win32":
        bases = [os.environ.get(name) for name in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
        for relative in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            for base in filter(None, bases):
                path = os.path.join(base, relative)
                if os.path.exists(path):
                    return [path, *flags]
    elif sys.platform == "darwin":
        for name in ("Google Chrome", "Microsoft Edge", "Chromium"):
            if os.path.isdir(f"/Applications/{name}.app"):
                return ["open", "-na", name, "--args", *flags]
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            path = shutil.which(name)
            if path:
                return [path, *flags]
    return None


def open_window(url):
    command = browser_command(url)
    if command:
        try:
            subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except OSError:
            pass
    webbrowser.open(url)


def running_instance(path):
    """URL of a Migratify already serving this folder: two would overwrite each other."""
    try:
        with open(path, encoding="utf-8") as handle:
            saved = json.load(handle)
        request = urllib.request.Request(
            f"http://127.0.0.1:{int(saved['port'])}/api/ping", data=b"{}",
            headers={KEY_HEADER: str(saved["key"])})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=2) as response:
            if json.load(response).get("ok"):
                return f"http://127.0.0.1:{int(saved['port'])}/#k={saved['key']}"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description="Migratify window")
    parser.add_argument("--no-window", action="store_true", help="only print the address")
    parser.add_argument("--port", type=int, default=0)
    options = parser.parse_args(argv)

    show = (lambda url: print(url, flush=True)) if options.no_window else open_window
    lock_path = os.path.join(root, "data", "window.json")
    existing = running_instance(lock_path)
    if existing:
        show(existing)
        return

    controller = Controller(root)
    server = AppServer(controller, options.port)
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    with open(lock_path, "w", encoding="utf-8") as handle:
        json.dump({"port": server.server_port, "key": server.key}, handle)
    threading.Thread(target=controller.connect_saved, daemon=True).start()
    show(server.url)
    try:
        server.run()
    except KeyboardInterrupt:
        controller.shutdown()
    finally:
        if os.path.exists(lock_path):
            os.remove(lock_path)
