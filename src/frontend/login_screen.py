
from PyQt6.QtWidgets import QWidget, QLineEdit, QVBoxLayout, QPushButton, QGroupBox, QGridLayout, QLabel
from PyQt6.QtCore import Qt

from frontend import STYLESHEETS_PATH

class LoginScreen(QWidget):
    def __init__(self, attempt_login, navigate_to_create_account_screen, navigate_home):
        super().__init__()

        login_screen_layout = QGridLayout(self)

        with open(STYLESHEETS_PATH + "login_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        login_area_layout = QVBoxLayout()
        login_area = QGroupBox()
        login_screen_layout.addWidget(login_area, 0, 0, Qt.AlignmentFlag.AlignCenter)
        login_area.setLayout(login_area_layout)

        login_area_header = QLabel("<h1>Log In</h1>")
        login_area_header.setObjectName("Header")
        login_area_header.setAutoFillBackground(False)

        username_text_input = QLineEdit()
        username_text_input.setPlaceholderText("Username")
        username_text_input.setMaxLength(12)

        password_text_input = QLineEdit()
        password_text_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_text_input.setPlaceholderText("Password")
        password_text_input.setMaxLength(18)

        login_button = QPushButton(text="Log In")
        login_button.clicked.connect(lambda: attempt_login(username_text_input.text(), password_text_input.text()))

        create_account_button = QPushButton(text="Create Account")
        create_account_button.clicked.connect(navigate_to_create_account_screen)

        home_button = QPushButton(text="Return to Home")
        home_button.clicked.connect(navigate_home)

        login_area_layout.addWidget(login_area_header)
        login_area_layout.addWidget(username_text_input)
        login_area_layout.addWidget(password_text_input)
        login_area_layout.addWidget(login_button)
        login_area_layout.addWidget(create_account_button)
        login_area_layout.addWidget(home_button)