# -*- mode: python ; coding: utf-8 -*-
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH).parent
SRC = ROOT / "src"

# Our own packages: static analysis of the import graph has proven flaky
# across environments (a clean build has silently dropped qt.menus even
# though nothing imports it dynamically), so every submodule is collected
# explicitly instead of relying on it. frontend/ and tests/ aren't part of
# the shipped app.
OWN_PACKAGES = ["auth", "planning", "pose_track", "qt", "session", "terminal", "webcam", "workouts"]

datas = [
    (str(ROOT / "style"), "style"),
    (str(ROOT / "docs" / "images" / "exercises-tutorial"), "docs/images/exercises-tutorial"),
    (str(ROOT / "data" / "accounts.json"), "data"),
    (str(ROOT / "data" / "workout_plan.json"), "data"),
    (str(ROOT / "data" / "performance_report.json"), "data"),
    (str(ROOT / "yolo26n-pose.pt"), "."),
]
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

sys.path.insert(0, str(SRC))
for pkg in OWN_PACKAGES:
    hiddenimports += collect_submodules(pkg)

a = Analysis(
    [str(ROOT / "packaging" / "entrypoint.py")],
    pathex=[str(SRC)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
