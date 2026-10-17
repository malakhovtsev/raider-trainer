from auth.core import AuthService, UserRepository
from workouts.core import WorkoutRepository, WorkoutService
from .home_menu import HomeMenu

def main() -> None:
    # auth first: it creates the users table that workouts point at
    auth = AuthService(UserRepository())
    HomeMenu(auth, WorkoutService(WorkoutRepository())).run()

if __name__ == "__main__":
    main()
