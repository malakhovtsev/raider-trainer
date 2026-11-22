
from .screen import Screen
from auth import AuthService, UserRepository, User
from workouts import WorkoutService, WorkoutRepository
from planning import WorkoutPlan

EXERCISE_IDS = ["pushup", "biceps-curl"] # stand-in

class App:
    user: User
    screen: Screen
    auth_service: AuthService
    workout_service: WorkoutService
    plan: WorkoutPlan

    def __init__(self):
        self.user = None
        self.screen = Screen()
        with open("../style/app.qss") as stylesheet:
            self.screen.style(stylesheet.read())
        self.auth_service = AuthService(UserRepository())
        self.workout_service = WorkoutService(WorkoutRepository())
        self.plan = WorkoutPlan(EXERCISE_IDS)