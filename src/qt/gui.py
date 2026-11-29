
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtGui import QFont
import sys

from .app import App
from .presets import home_preset

def main():
    qt = QApplication(sys.argv)
    qt.setFont(QFont("arial", 20))
    app = App()
    window = QMainWindow()
    window.setWindowTitle("Raider Trainer")
    window.setCentralWidget(app.screen)
    home_preset(app)
    window.show()
    sys.exit(qt.exec())

if __name__ == "__main__":
    main()