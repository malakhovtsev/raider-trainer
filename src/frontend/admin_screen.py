
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox, QScrollArea, QGridLayout, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt

from __init__ import STYLESHEETS_PATH

class AdminScreen(QWidget):
    def __init__(self, usernames, unlock_user):
        super().__init__()

        with open(STYLESHEETS_PATH + "admin_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        admin_screen_layout = QVBoxLayout()

        admin_screen_header = QLabel("Administration")

        user_info_list_box = QGroupBox()

        user_info_list_box_layout = QVBoxLayout()

        user_info_list = QScrollArea()

        user_info_list_layout = QVBoxLayout()

        self.setLayout(admin_screen_layout)
        admin_screen_layout.addWidget(admin_screen_header)
        admin_screen_layout.addWidget(user_info_list_box)

        user_info_list_box.setLayout(user_info_list_box_layout)
        user_info_list_box_layout.addWidget(user_info_list)

        user_info_list.setLayout(user_info_list_layout)
        for user in usernames:
            user_info = self.user_info_block(user, False, unlock_user)
            user_info_list_layout.addWidget(user_info)

    def user_info_block(self, username, locked, unlock_user):
        info_block = QGroupBox()
        info_block_layout = QHBoxLayout()
        info_block_username_label = QLabel(username)
        locked_label = QLabel()
        unlock_user_button = QPushButton("Unlock User")
        unlock_user_button.clicked.connect(lambda: unlock_user(username))

        if locked:
            locked_label.setText("Locked")
            unlock_user_button.setEnabled(True)
        else:
            locked_label.setText("Unlocked")
            unlock_user_button.setEnabled(False)

        info_block.setLayout(info_block_layout)
        info_block_layout.addWidget(info_block_username_label)
        info_block_layout.addWidget(locked_label)
        info_block_layout.addWidget(unlock_user_button)

        return info_block