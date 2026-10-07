
from PyQt6.QtWidgets import QWidget, QLabel
from PyQt6.QtGui import QPixmap
from PIL import Image, ImageQt
import cv2

class WorkoutScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.webcam_feed = QLabel(self)
        self.show()

    # cv2 frame is a BGR numpy array.
    def send_webcam_frame(self, cv2_frame):
        frame = Image.fromarray(cv2.cvtColor(cv2_frame, cv2.COLOR_BGR2RGB))
        qimage = ImageQt.ImageQt(frame)
        pixmap = QPixmap.convertFromImage(qimage)
        self.webcam_feed.setPixmap(pixmap)
        self.show()
        
