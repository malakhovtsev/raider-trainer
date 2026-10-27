#!.venv/bin/python

from auth.core import AuthService, UserRepository

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QFont
import sys
import cv2
from PIL import Image
import json

from frontend.login_screen import LoginScreen
from frontend.create_account import CreateAccountScreen
from frontend.home_screen import HomeScreen
from frontend.admin_screen import AdminScreen
from frontend.plan_workout_screen import PlanWorkoutScreen
from frontend.workout_screen import WorkoutScreen
from frontend.__init__ import STYLESHEETS_PATH, EXERCISE_LIBRARY_PATH, EXERCISE_ORDER_PATH

class RaiderTrainerFrontend(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Raider Trainer")

        with open(STYLESHEETS_PATH + "window.qss") as stylesheet:
            self.setStyleSheet(stylesheet.read())

        self.auth_service = AuthService(UserRepository())

        self.user = None

        self.timer = QTimer()
        self.timer.setInterval(100)
        self.timer.setSingleShot(False)
        self.timer.timeout.connect(self.process)
        self.timer.start()

        self.video = cv2.VideoCapture(0)

        with open(EXERCISE_LIBRARY_PATH) as exercise_json:
            self.exercise_library = json.load(exercise_json)

        with open(EXERCISE_ORDER_PATH) as exercise_order_json:
            self.exercise_order = json.load(exercise_order_json)

        self.workout_plan = []
        self.workout_screen_select_area = None
        self.workout_screen_select_index = None

        self.navigate_to_home_screen()

        self.show()

    def process(self):
        screen = self.centralWidget()
        if isinstance(screen, WorkoutScreen):
            camera_success, camera_frame = self.video.read()
            if camera_success:
                camera_frame_image = Image.fromarray(cv2.cvtColor(camera_frame, cv2.COLOR_BGR2RGB))
                screen.send_webcam_frame(camera_frame_image)
        
    def navigate_to_login_screen(self):
        self.setCentralWidget(LoginScreen(
            self.attempt_login,
            self.navigate_to_create_account_screen,
            self.navigate_to_home_screen
        ))

    def log_out(self):
        self.user = None
        self.navigate_to_home_screen()

    def attempt_login(self, username, password):
        result = self.auth_service.login(username, password)
        if result.ok:
            self.user = result.user
            if result.user.is_admin:
                self.navigate_to_admin_screen()
            else:
                self.navigate_to_home_screen()
        else:
            print(result.message)

    def navigate_to_create_account_screen(self):
        self.setCentralWidget(CreateAccountScreen(
            self.attempt_create_account,
            self.navigate_to_login_screen
        ))

    def attempt_create_account(self, username, password, confirm_password):
        if not password == confirm_password:
            print("Passwords do not match.")
            return
        result = self.auth_service.register(username, password)
        if result.ok:
            self.user = result.user
            self.navigate_to_home_screen()
        else:
            print(result.message)

    def navigate_to_home_screen(self):
        username = "guest"
        if self.user != None:
            username = self.user.username
        self.setCentralWidget(HomeScreen(
            self.navigate_to_plan_workout_screen,
            lambda: print("Navigate to saved routines screen"),
            self.navigate_to_login_screen,
            self.log_out,
            self.user != None,
            username
        ))

    def navigate_to_admin_screen(self):
        self.setCentralWidget(AdminScreen(
            self.auth_service.list_users(),
            self.attempt_unlock_user,
        ))

    def attempt_unlock_user(self, username):
        self.auth_service.unlock_user(username)

    def navigate_to_plan_workout_screen(self):
        self.setCentralWidget(PlanWorkoutScreen(
            self.exercise_library,
            self.exercise_order,
            True,
            self.workout_plan,
            self.workout_screen_select_area,
            self.workout_screen_select_index,
            self.navigate_to_home_screen,
            self.navigate_to_home_screen,
            self.navigate_to_workout_screen,
            self.modify_workout_screen_selection,
            self.modify_workout_screen_details,
            self.modify_workout_plan
        ))

    def navigate_to_workout_screen(self):
        self.setCentralWidget(WorkoutScreen())

    def modify_workout_screen_selection(self, select_area, select_index):
        pass

    def modify_workout_screen_details(self, area, index, field, increase):
        pass

    def modify_workout_plan(self, index, action, exercise):
        pass

def run_app():
    app = QApplication(sys.argv)
    app.setFont(QFont("serif", 20))
    frontend = RaiderTrainerFrontend()
    sys.exit(app.exec())

if __name__ == "__main__":
    run_app()