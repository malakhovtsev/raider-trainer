#!.venv/bin/python

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout
import sys

from login_screen import LoginScreen
from create_account import CreateAccountScreen
from home_screen import HomeScreen
from admin_screen import AdminScreen
from __init__ import STYLESHEETS_PATH

class RaiderTrainerFrontend(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Raider Trainer")

        with open(STYLESHEETS_PATH + "window.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        self.navigate_to_login_screen()

        self.show()

    def navigate_to_login_screen(self):
        self.setCentralWidget(LoginScreen(
            self.attempt_login,
            self.navigate_to_create_account_screen
        ))

    def attempt_login(self, username, password):
        print(f"Attempt login: ({username}, {password})")
        if username == "user":
            self.navigate_to_home_screen()
        if username == "admin":
            self.navigate_to_admin_screen()

    def navigate_to_create_account_screen(self):
        self.setCentralWidget(CreateAccountScreen(
            lambda u, p, c : print(f"Attempt create account: ({u, p, c})")
        ))

    def navigate_to_home_screen(self):
        self.setCentralWidget(HomeScreen(
            lambda: print("Navigate to new routine screen"),
            lambda: print("Navigate to saved routines screen"),
            self.navigate_to_login_screen
        ))

    def navigate_to_admin_screen(self):
        self.setCentralWidget(AdminScreen(
            ["Fern", "Andrii", "Nate"],
            self.attempt_unlock_user
        ))

    def attempt_unlock_user(self, username):
        print(f"Attempt unlock user: {username}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    frontend = RaiderTrainerFrontend()
    sys.exit(app.exec())