
from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QPushButton, QHBoxLayout, QLabel, QLineEdit

def menu(element_func, data, elements: list = []):
    menu = QGroupBox()
    menu_layout = QVBoxLayout()
    menu.setLayout(menu_layout)
    elements.clear()

    for datum in data:
        widget = element_func(*datum)
        menu_layout.addWidget(widget)
        elements.append(widget)

    menu_layout.addStretch()

    return menu

def button(text, callback = None, *callback_args):
    button = QPushButton()
    button.setText(text)
    if callback != None:
        button.clicked.connect(lambda: callback(*callback_args))

    return button

def user_block(username, locked, lock_callback, unlock_callback, reset_password_callback):
    block = QGroupBox()
    block_layout = QHBoxLayout()
    block.setLayout(block_layout)

    username_label = QLabel()
    locked_label = QLabel()
    lock_button = QPushButton()
    reset_password_button = QPushButton()

    username_label.setText(username)
    if (locked):
        locked_label.setText("Locked")
        lock_button.setText("Unlock")
        if unlock_callback != None:
            lock_button.clicked.connect(lambda: unlock_callback(username))
    else:
        locked_label.setText("Unlocked")
        lock_button.setText("Lock")
        if lock_callback != None:
            lock_button.clicked.connect(lambda: lock_callback(username))

    reset_password_button.setText("Reset Password")
    if reset_password_callback != None:
        reset_password_button.clicked.connect(lambda: reset_password_callback(username))

    block_layout.addWidget(username_label)
    block_layout.addSpacing(10)
    block_layout.addWidget(locked_label)
    block_layout.addStretch()
    block_layout.addWidget(lock_button)
    block_layout.addWidget(reset_password_button)

    return block

def line_edit(placeholder_text = "", max_length = 20, password = False):
    line_edit = QLineEdit()
    line_edit.setPlaceholderText(placeholder_text)
    line_edit.setMaxLength(max_length)
    if password:
        line_edit.setEchoMode(QLineEdit.EchoMode.Password)
    return line_edit