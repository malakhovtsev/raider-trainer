
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QPushButton, QLabel

from frontend import STYLESHEETS_PATH

class HomeScreen(QWidget):
    def __init__(self, navigate_new_routine, navigate_saved_routines, navigate_to_log_in, log_out, is_logged_in, username):
        super().__init__()

        with open(STYLESHEETS_PATH + "home_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        home_screen_layout = QVBoxLayout()        

        header_bar = QFrame()
        header_bar.setObjectName("HeaderBar")

        header_bar_layout = QHBoxLayout()

        header_text = QLabel(f"<h1>Raider Trainer</h1><hr><h2>Welcome, {username}!</h2>")

        home_menu = QFrame()
        home_menu.setObjectName("HomeMenu")

        home_menu_layout = QVBoxLayout()

        menu_item_start_routine = QPushButton("Start Routine")
        menu_item_start_routine.clicked.connect(navigate_new_routine)

        menu_item_saved_routines = QPushButton("Saved Data")
        menu_item_saved_routines.clicked.connect(navigate_saved_routines)

        menu_item_log_out = QPushButton()
        if is_logged_in:
            menu_item_log_out.setText("Log Out")
            menu_item_log_out.clicked.connect(log_out)
        else:
            menu_item_log_out.setText("Log In")
            menu_item_log_out.clicked.connect(navigate_to_log_in)

        self.setLayout(home_screen_layout)
        home_screen_layout.addWidget(header_bar)
        home_screen_layout.addWidget(home_menu)

        header_bar.setLayout(header_bar_layout)
        header_bar_layout.addWidget(header_text)

        home_menu.setLayout(home_menu_layout)
        home_menu_layout.addWidget(menu_item_start_routine)
        if is_logged_in:
            home_menu_layout.addWidget(menu_item_saved_routines)
        home_menu_layout.addWidget(menu_item_log_out)