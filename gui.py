"""Entry point of the window: python gui.py"""

import os
import sys
import traceback


def report(message):
    """pythonw has no console, so a startup failure needs its own window."""
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "gui-error.log")
    try:
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w", encoding="utf-8") as handle:
            handle.write(message)
    except OSError:
        pass
    if sys.stderr:
        print(message, file=sys.stderr)
    elif sys.platform == "win32":
        import ctypes

        ctypes.windll.user32.MessageBoxW(None, message[-1500:], "Migratify", 0x10)


def run():
    if sys.version_info < (3, 10):
        report("Migratify needs Python 3.10 or newer / Нужен Python 3.10 или новее.")
        return 1
    try:
        from migratify.web.app import main

        main()
    except Exception:
        report(traceback.format_exc())
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())
