
from PyQt6.QtWidgets import QWidget, QGridLayout, QFormLayout, QGroupBox, QLabel, QLineEdit, QPushButton, QFrame, QVBoxLayout
from PyQt6.QtCore import Qt

from frontend import STYLESHEETS_PATH

class CreateAccountScreen(QWidget):
    def __init__(self, attempt_create_account, navigate_to_log_in):
        super().__init__()

        create_account_screen_layout = QGridLayout(self)

        with open(STYLESHEETS_PATH + "create_account.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        create_account_frame = QFrame()

        create_account_frame_layout = QVBoxLayout()
        create_account_frame.setLayout(create_account_frame_layout)

        create_account_area_layout = QFormLayout()
        create_account_area = QGroupBox()
        create_account_area.setLayout(create_account_area_layout)

        create_account_area_header = QLabel("<h1>Create Account</h1>")
        create_account_area_header.setObjectName("Header")
        create_account_area_header.setAutoFillBackground(False)

        username_text_input_label = QLabel("Username")

        username_text_input = QLineEdit()
        username_text_input.setMaxLength(12)

        password_text_input_label = QLabel("Password")

        password_text_input = QLineEdit()
        password_text_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_text_input.setMaxLength(18)

        confirm_password_text_input_label = QLabel("Confirm Password")

        confirm_password_text_input = QLineEdit()
        confirm_password_text_input.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_password_text_input.setMaxLength(18)

        create_account_button = QPushButton(text="Create Account")
        create_account_button.clicked.connect(lambda: attempt_create_account(username_text_input.text(), password_text_input.text(), confirm_password_text_input.text()))

        back_to_login_button = QPushButton(text="Back to Log In")
        back_to_login_button.clicked.connect(navigate_to_log_in)

        create_account_screen_layout.addWidget(create_account_frame, 0, 0, Qt.AlignmentFlag.AlignCenter)

        create_account_frame_layout.addWidget(create_account_area_header)
        create_account_frame_layout.addWidget(create_account_area)
        create_account_frame_layout.addWidget(create_account_button)
        create_account_frame_layout.addWidget(back_to_login_button)

        create_account_area_layout.addWidget(username_text_input_label)
        create_account_area_layout.addWidget(username_text_input)
        create_account_area_layout.addWidget(password_text_input_label)
        create_account_area_layout.addWidget(password_text_input)
        create_account_area_layout.addWidget(confirm_password_text_input_label)
        create_account_area_layout.addWidget(confirm_password_text_input)
        