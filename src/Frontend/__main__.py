#!.venv/bin/python

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout
import sys

from login_screen import LoginScreen
from create_account import CreateAccountScreen
from __init__ import STYLESHEETS_PATH

class RaiderTrainerFrontend(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Raider Trainer")

        with open(STYLESHEETS_PATH + "window.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        self.setCentralWidget(LoginScreen(
            lambda u, p : print(f"Attempt login: ({u}, {p})"),
            lambda: self.navigate_to_create_account_screen()
        ))

        self.show()

    def navigate_to_create_account_screen(self):
        self.setCentralWidget(CreateAccountScreen(
            lambda u, p, c : print(f"Attempt create account: ({u, p, c})")
        ))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    frontend = RaiderTrainerFrontend()
    sys.exit(app.exec())