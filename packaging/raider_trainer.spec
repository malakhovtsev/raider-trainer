# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).parent
SRC = ROOT / "src"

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
for pkg in ("ultralytics", "easyocr", "cv2"):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

a = Analysis(
    [str(SRC / "qt" / "gui.py")],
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
