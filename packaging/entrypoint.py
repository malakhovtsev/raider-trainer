# PyInstaller runs its entry script as a bare top-level script (no package
# context), but qt/gui.py uses relative imports and expects to be loaded as
# the qt package's gui submodule, the way `python -m qt.gui` loads it. This
# wrapper imports it properly instead of pointing PyInstaller at it directly.
from qt.gui import main

if __name__ == "__main__":
    main()
