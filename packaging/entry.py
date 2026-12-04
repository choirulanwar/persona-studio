"""PyInstaller entry point for the packaged apps (see persona/app.py)."""

import os
import sys

if getattr(sys, "frozen", False):
    # A frozen Playwright defaults to a .local-browsers dir inside the bundle,
    # while `persona engine install` downloads into the user cache. Point both
    # at the same place before any Playwright process starts.
    from persona.engines import playwright_browsers_dir
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(playwright_browsers_dir()))

from persona.app import main

if __name__ == "__main__":
    sys.exit(main())
