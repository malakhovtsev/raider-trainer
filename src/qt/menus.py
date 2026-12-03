
from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QPushButton, QHBoxLayout, QLabel, QLineEdit, QSpinBox, QListWidget, QScrollArea
from planning import PlanEntry, PlannedRest
from workouts import Entry, RestPeriod, Workout
from PIL import Image, ImageQt
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt
from datetime import timedelta, datetime
import cv2

def menu(element_func, data, elements: list = []):
    scroll_area = QScrollArea()
    menu = QGroupBox()
    menu_layout = QVBoxLayout()
    menu.setLayout(menu_layout)
    elements.clear()

    for datum in data:
        if data != None:
            widget = element_func(*datum)
            menu_layout.addWidget(widget)
            elements.append(widget)

    menu_layout.addStretch()
    menu.setMinimumSize(menu.width() - 20, 60 * len(elements))

    scroll_area.setWidget(menu)
    scroll_area.setWidgetResizable(False)
    return scroll_area

def bucket_menu(widgets):
    bucket_menu = QGroupBox()
    menu_layout = QVBoxLayout()
    bucket_menu.setLayout(menu_layout)

    for widget in widgets:
        if widget != None:
            menu_layout.addWidget(widget)

    menu_layout.addStretch()

    return bucket_menu

def button(text, callback = None, *callback_args):
    button = QPushButton()
    button.setText(text)
    button.adjustSize()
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

def plan_entry_block(entry: PlanEntry, delete_callback, delete_callback_args, move_callback, move_callback_args):
    block = QGroupBox()
    layout = QHBoxLayout()
    block.setLayout(layout)
    if isinstance(entry, PlannedRest):
        name_label = QLabel("Rest")
        duration_label = QLabel(f"{entry.duration} seconds")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(duration_label)
        if delete_callback != None:
            delete_button = QPushButton("Delete")
            delete_button.clicked.connect(lambda: delete_callback(*delete_callback_args))
            layout.addWidget(delete_button)
        if move_callback != None:
            move_button = QPushButton("Move")
            move_button.clicked.connect(lambda: move_callback(*move_callback_args))
            layout.addWidget(move_button)    
    else:
        name_label = QLabel(entry.name)
        duration_label = QLabel(f"{entry.reps} reps")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(duration_label)
        if delete_callback != None:
            delete_button = QPushButton("Delete")
            delete_button.clicked.connect(lambda: delete_callback(*delete_callback_args))
            layout.addWidget(delete_button)
        if move_callback != None:
            move_button = QPushButton("Move")
            move_button.clicked.connect(lambda: move_callback(*move_callback_args))
            layout.addWidget(move_button)
    return block

def performance_entry_block(entry: dict, _ = None):
    block = QGroupBox()
    layout = QHBoxLayout()
    block.setLayout(layout)

    if entry["name"] == "rest_period":
        name_label = QLabel("Rest")
        description_label = QLabel(f"{entry["duration"]} s")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(description_label)
    else:
        name_label = QLabel(entry["name"])
        performance = (entry["reps_complete"] / (entry["reps_complete"] + entry["reps_failed"])) * 100
        description_label = QLabel(f"({entry["weight"]} lb) {entry["reps_complete"]} done, {entry["reps_failed"]} missed | {performance:.1f} %")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(description_label)
    return block

def workout_header_block(workout: Workout, view_callback):
    block = QGroupBox()
    layout = QHBoxLayout()
    block.setLayout(layout)
    id_label = QLabel(str(workout.id))
    completed_label = QLabel(str(workout.completed_at))
    weekday_label = QLabel(workout.completed_at.strftime("%A"))
    view_button = QPushButton("View")
    view_button.clicked.connect(lambda: view_callback(workout))
    if datetime.now() - workout.completed_at < timedelta(days=7):
        layout.addWidget(weekday_label)
    layout.addSpacing(40)
    layout.addStretch()
    layout.addWidget(id_label)
    layout.addWidget(completed_label)
    layout.addWidget(view_button)
    return block

def workout_entry_block(entry: Entry, _ = None):
    block = QGroupBox()
    layout = QHBoxLayout()
    block.setLayout(layout)
    if isinstance(entry, RestPeriod):
        name_label = QLabel("Rest")
        description_label = QLabel(f"{entry.duration} s")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(description_label)
    else:
        name_label = QLabel(entry.name)
        performance = (entry.reps_complete / (entry.reps_complete + entry.reps_failed)) * 100
        description_label = QLabel(f"({entry.weight} lb) {entry.reps_complete} done, {entry.reps_failed} missed | {performance:.1f} %")
        layout.addWidget(name_label)
        layout.addStretch()
        layout.addWidget(description_label)
    return block

def available_exercise_block(exercise, select_callback, select_args):
    block = QGroupBox()
    layout = QHBoxLayout()
    block.setLayout(layout)
    name_label = QLabel(exercise)
    select_button = QPushButton("Select")
    select_button.clicked.connect(lambda: select_callback(*select_args))
    layout.addWidget(name_label)
    layout.addStretch()
    layout.addWidget((select_button))
    return block

def spinner(prefix, suffix, default, step, max = 999):
    spinner = QSpinBox()
    spinner.setMinimum(0)
    spinner.setValue(default)
    spinner.setMaximum(max)
    spinner.setPrefix(prefix)
    spinner.setSuffix(suffix)
    spinner.setSingleStep(step)
    return spinner

def selection_list(options):
    list = QListWidget()
    list.addItems(options)
    list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
    return list

def camera_feed(frame):
    feed = QLabel()
    image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    image = image.resize((400, 300))
    qimage = ImageQt.ImageQt(image)
    qimage = QImage(qimage)
    pixmap = QPixmap()
    pixmap.convertFromImage(qimage)
    feed.setPixmap(pixmap)
    return feed

def camera_feed_overwrite(feed, frame):
    image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    image = image.resize((400, 300))
    qimage = ImageQt.ImageQt(image)
    qimage = QImage(qimage)
    pixmap = QPixmap()
    pixmap.convertFromImage(qimage)
    feed.setPixmap(pixmap)

def image_display(image_path = None):
    display = QLabel()
    if image_path != None:
        image_display_overwrite(display, image_path)
    return display

def image_display_overwrite(display, image_path):
    image = Image.open(image_path, "r")
    image = image.resize((400, 300))
    qimage = ImageQt.ImageQt(image)
    qimage = QImage(qimage)
    pixmap = QPixmap()
    pixmap.convertFromImage(qimage)
    display.setPixmap(pixmap)

def label(text):
    return QLabel(text)