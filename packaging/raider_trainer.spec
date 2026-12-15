# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).parent
SRC = ROOT / "src"

# Our own packages: PyInstaller's import-graph analysis has proven flaky
# across environments (a build on GitHub's macOS runners has silently
# dropped qt.menus from the bundle even though it's a plain, statically
# visible `from .menus import ...`, and collect_submodules() didn't fix it
# either). Rather than depend on PyInstaller's analysis/collection to get
# our own pure-Python code right, each package is bundled as plain loose
# .py files (datas) and excluded from Analysis entirely; entrypoint.py adds
# that folder to sys.path so the ordinary import system loads them at
# runtime, the same way `python -m qt.gui` already does in dev. frontend/
# and tests/ aren't part of the shipped app.
OWN_PACKAGES = ["auth", "planning", "pose_track", "qt", "session", "terminal", "webcam", "workouts"]
OWN_MODULES = ["database", "formats"]

datas = [
    (str(ROOT / "style"), "style"),
    (str(ROOT / "docs" / "images" / "exercises-tutorial"), "docs/images/exercises-tutorial"),
    (str(ROOT / "data" / "accounts.json"), "data"),
    (str(ROOT / "data" / "workout_plan.json"), "data"),
    (str(ROOT / "data" / "performance_report.json"), "data"),
    (str(ROOT / "yolo26n-pose.pt"), "."),
]
datas += [(str(SRC / pkg), pkg) for pkg in OWN_PACKAGES]
datas += [(str(SRC / f"{mod}.py"), ".") for mod in OWN_MODULES]
binaries = []
hiddenimports = []

# ultralytics, easyocr and cv2 load models/plugins dynamically, so a plain
# Analysis() scan misses files PyInstaller needs to bundle; collect_all pulls
# in everything each package ships (data, native libs, hidden imports).
for pkg in ("ultralytics", "easyocr", "cv2", "torch", "torchvision"):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

# Excluding our own packages from Analysis (see OWN_PACKAGES above) also hides
# PyQt6 from it, since qt/*.py is the only place that imports it. Just hint
# it as a hidden import rather than collect_all(): PyQt6 ships its own
# PyInstaller hook that bundles its Qt frameworks correctly once Analysis
# knows it's needed, and collect_all() duplicated that work, which made
# PyInstaller try to create the same macOS framework symlink twice.
hiddenimports += ["PyQt6", "PyQt6.QtCore", "PyQt6.QtGui", "PyQt6.QtWidgets"]

a = Analysis(
    [str(ROOT / "packaging" / "entrypoint.py")],
    pathex=[str(SRC)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=OWN_PACKAGES + OWN_MODULES,
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="RaiderTrainer",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="RaiderTrainer",
)

# Finder only recognizes a double-clickable app as a .app bundle; without this,
# macOS just sees a bare Unix executable and opens it as a text file.
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="RaiderTrainer.app",
        icon=None,
        bundle_identifier="com.raidertrainer.app",
    )
