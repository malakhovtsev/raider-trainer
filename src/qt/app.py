from formats import resource_root
from .screen import Screen
from auth import AuthService, UserRepository, User
from workouts import WorkoutService, WorkoutRepository
from planning import WorkoutPlan
from session import WorkoutSession
from cv2 import VideoCapture
from webcam.weight_reader import OcrWeightReader
from webcam import PoseRepDetector

from terminal.home_menu import EXERCISE_IDS

class App:
    user: User
    screen: Screen
    auth_service: AuthService
    workout_service: WorkoutService
    plan: WorkoutPlan
    session: WorkoutSession
    camera: VideoCapture
    camera_index: int
    weight_reader: OcrWeightReader
    detector: PoseRepDetector

    def __init__(self):
        self.user = None
        self.screen = Screen()
        style_path = resource_root(__file__, 2) / "style" / "app.qss"
        with open(style_path) as stylesheet:
            self.screen.style(stylesheet.read())
        self.auth_service = AuthService(UserRepository())
        self.workout_service = WorkoutService(WorkoutRepository())
        self.plan = WorkoutPlan(EXERCISE_IDS)
        self.session = None
        self.camera = None
        self.camera_index = 0
        self.weight_reader = None
        self.detector = None