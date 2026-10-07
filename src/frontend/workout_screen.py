
from PyQt6.QtWidgets import QWidget, QLabel, QGridLayout, QGroupBox, QVBoxLayout, QPushButton
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt
from PIL import Image, ImageQt

from __init__ import STYLESHEETS_PATH

class WorkoutScreen(QWidget):
    def __init__(self):
        super().__init__()

        with open(STYLESHEETS_PATH + "workout_screen.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        layout = QGridLayout()

        self.webcam_feed = QLabel()

        group_box, group_box_l = QGroupBox(), QVBoxLayout()
        group_box.setObjectName("CenterBox")

        exercise_label = QLabel("Curls: 50")
        exercise_label.setContentsMargins(10, 10, 10, 10)
        exercise_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_label = QLabel("10:00")
        time_label.setContentsMargins(10, 10, 10, 10)
        time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        select_weight_button = QPushButton("Get Weight")
        skip_routine_button = QPushButton("Skip To Next")

        self.setLayout(layout)
        layout.addWidget(exercise_label, 0, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(group_box, 0, 1, Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(time_label, 0, 2, Qt.AlignmentFlag.AlignCenter)

        group_box.setLayout(group_box_l)
        group_box_l.addWidget(self.webcam_feed)
        group_box_l.addWidget(select_weight_button)
        group_box_l.addWidget(skip_routine_button)

        self.show()

    # frame is a PIL image.
    def send_webcam_frame(self, frame: Image):
        qimage = ImageQt.ImageQt(frame)
        qimage = QImage(qimage)
        qimage.flip(Qt.Orientation.Horizontal)
        pixmap = QPixmap()
        pixmap.convertFromImage(qimage)
        self.webcam_feed.setPixmap(pixmap)
        self.show()
        
