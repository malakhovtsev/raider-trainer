
from .screen import Screen
from auth import AuthService, UserRepository, User
from workouts import WorkoutService, WorkoutRepository

class App:
    user: User
    screen: Screen
    auth_service: AuthService
    workout_service: WorkoutService

    def __init__(self):
        self.user = None
        self.screen = Screen()
        self.auth_service = AuthService(UserRepository())
        self.workout_service = WorkoutService(WorkoutRepository())