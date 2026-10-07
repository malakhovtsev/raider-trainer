
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt
from PIL import Image, ImageQt

class WorkoutScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.setLayout(layout)
        self.webcam_feed = QLabel()
        layout.addWidget(self.webcam_feed)
        self.show()

    # frame is a PIL image.
    def send_webcam_frame(self, frame: Image):
        width = self.webcam_feed.width()
        height = self.webcam_feed.height()
        qimage = ImageQt.ImageQt(frame)
        qimage = QImage(qimage)
        qimage.flip(Qt.Orientation.Horizontal)
        pixmap = QPixmap()
        pixmap.convertFromImage(qimage)
        self.webcam_feed.setPixmap(pixmap)
        self.show()
        
