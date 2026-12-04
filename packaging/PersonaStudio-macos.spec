# PyInstaller spec for the macOS app (built on the target architecture: Intel
# on `macos-15-intel`, Apple Silicon on `macos-15`). Build from the repo root,
# after `npm run build` in dashboard/:
#     pyinstaller packaging/PersonaStudio-macos.spec --noconfirm
# Output: dist/PersonaStudio.app — double-click to start the API + dashboard.
from pathlib import Path
import re

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

ROOT = SPECPATH + "/.."
VERSION = re.search(r'^__version__ = "([^"]+)"',
                    Path(ROOT, "engine/persona/__init__.py").read_text(),
                    re.M).group(1)

datas = [(ROOT + "/dashboard/dist", "dashboard")]
# Non-Python files inside the package (the traffic saver's extension).
datas += collect_data_files("persona")
binaries = []
# The server runs `persona launch`/trust checks as child processes of this exe,
# so every engine the dashboard offers has to be importable here.
hiddenimports = collect_submodules("persona") + collect_submodules("uvicorn")
# Launch engines bundled in the app. Camoufox isn't: it needs an older Playwright.
for pkg in ("playwright", "patchright", "cloakbrowser"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h

a = Analysis(
    [ROOT + "/packaging/entry.py"],
    pathex=[ROOT + "/engine"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=["tkinter", "pytest", "camoufox"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PersonaStudio",
    # Console app inside the bundle: double-clicking opens Terminal, which is
    # where the "keep this window open" message and the server log go.
    console=True,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="PersonaStudio", upx=False)
app = BUNDLE(
    coll,
    name="PersonaStudio.app",
    bundle_identifier="com.personastudio.app",
    info_plist={
        "CFBundleDisplayName": "Persona Studio",
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": VERSION,
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "LSApplicationCategoryType": "public.app-category.developer-tools",
    },
)
