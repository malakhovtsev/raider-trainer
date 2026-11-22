
from .app import App
from planning import InvalidPlanError

def login(app: App, login_preset, get_username, get_password, home_preset, admin_preset):
    username = get_username()
    password = get_password()
    result = app.auth_service.login(username, password)
    if result.ok:
        app.user = result.user
        if not result.user.is_admin:
            home_preset(app)
        else:
            admin_preset(app)
    else:
        login_preset(app, result.message, username)

def register(app: App, preset, get_username, get_password, home_preset):
    username = get_username()
    password = get_password()

    result = app.auth_service.register(username, password)
    if result.ok:
        app.auth_service.login(username, password)
        home_preset(app)
    else:
        preset(app, result.message, username, password)

def lock_user(app: App, preset, username):
    app.auth_service.lock_user(username)
    preset(app)

def unlock_user(app: App, preset, username):
    app.auth_service.unlock_user(username)
    preset(app)

def reset_password(app: App, fail_preset, success_preset, username, get_password):
    success = app.auth_service.reset_password(username, get_password())
    if success:
        success_preset(app)
    else:
        fail_preset(app, username, "Password reset failed!")

def logout_to_home(app: App, home_preset):
    app.user = None
    home_preset(app)

def remove_plan_entry(app: App, workout_plan_preset, index):
    try:
        app.plan.remove(index)
        workout_plan_preset(app)
    except InvalidPlanError as e:
        workout_plan_preset(app, str(e))

def move_plan_entry(app: App, workout_plan_move_preset, move_index, to_index):
    try:
        app.plan.move(move_index, to_index)
        workout_plan_move_preset(app, to_index)
    except InvalidPlanError as e:
        workout_plan_move_preset(app, move_index, str(e))

def add_rest(app: App, workout_plan_preset, get_rest_duration):
    try:
        app.plan.add_rest(get_rest_duration())
        workout_plan_preset(app)
    except InvalidPlanError as e:
        workout_plan_preset(app, str(e))

def add_exercise(app: App, workout_plan_preset, get_exercise_id, get_reps):
    if not get_exercise_id() in app.plan.exercise_ids:
        return
    try:
        app.plan.add_exercise(get_exercise_id(), get_reps())
        workout_plan_preset(app)
    except InvalidPlanError as e:
        workout_plan_preset(app, str(e))

def load_plan():
    pass

def save_plan():
    pass

def clear_plan(app: App, preset):
    app.plan.clear()
    preset(app)