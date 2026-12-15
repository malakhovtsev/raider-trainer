# PyInstaller runs its entry script as a bare top-level script (no package
# context), but qt/gui.py uses relative imports and expects to be loaded as
# the qt package's gui submodule, the way `python -m qt.gui` loads it. This
# wrapper imports it properly instead of pointing PyInstaller at it directly.
#
# Our own packages are bundled as plain loose .py files (see raider_trainer.spec)
# rather than collected into PyInstaller's compiled archive, since that
# collection step has proven unreliable across build environments. They're
# copied next to this script's bundled location, so the ordinary import
# system finds them once that folder is on sys.path -- the same as how
# `python -m qt.gui` finds them during development.
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    base = Path(sys._MEIPASS)
    own_code_root = base.parent / "Resources" if sys.platform == "darwin" else base
    sys.path.insert(0, str(own_code_root))

from qt.gui import main

if __name__ == "__main__":
    main()
