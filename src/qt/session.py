
from .app import App, EXERCISE_IDS
from planning import InvalidPlanError, save_plan_file, load_plan_file, load_default_plan
from PyQt6.QtWidgets import QFileDialog
from session import WorkoutSession, SessionState
from cv2 import VideoCapture
from webcam.weight_reader import OcrWeightReader
from json import JSONEncoder
from terminal.webcam_set import _BackgroundOcr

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

def load_plan(app: App, preset):
    dialog = QFileDialog()
    dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
    (q_url, ok) = dialog.getOpenFileUrl()
    if not q_url.isValid():
        preset(app)
        return
    
    try:
        app.plan = load_plan_file(q_url.path(), EXERCISE_IDS)
        preset(app)
    except InvalidPlanError as e:
        preset(app, str(e))

def save_plan(app: App, preset):
    dialog = QFileDialog()
    dialog.setFileMode(QFileDialog.FileMode.AnyFile)
    (q_url, ok) = dialog.getSaveFileUrl()
    if not q_url.isValid():
        preset(app)
        return
    
    try:
        save_plan_file(app.plan, q_url.path())
        preset(app)
    except InvalidPlanError as e:
        preset(app, str(e))

def default_plan(app: App, preset):
    app.plan = load_default_plan(EXERCISE_IDS)
    preset(app)

def clear_plan(app: App, preset):
    app.plan.clear()
    preset(app)

def start_workout_session(app: App):
    app.session = WorkoutSession(app.plan)

def cancel_workout(app: App, home_preset):
    app.session = None
    app.camera = None
    app.weight_reader = None
    app.detector = None
    home_preset(app)

def start_camera(app: App):
    app.camera = VideoCapture(app.camera_index)
    if not app.camera.isOpened() and app.camera_index != 0:
        app.camera_index = 0
        app.camera = VideoCapture(0)

def start_weight_reader(app: App):
    app.weight_reader = OcrWeightReader()

def set_weight(app: App, weight):
    if app.session.state == SessionState.WAITING_FOR_WEIGHT:
        app.session.set_weight(weight)

def save_workout(app: App, post_workout_preset):
    if app.user != None:
        try:
            app.workout_service.save_workout(app.user.username, app.session.report())
            post_workout_preset(app, True, "Workout saved.")
        except Exception as e:
            post_workout_preset(app, True, str(e) + "   ")

def export_performance_report(app: App, post_workout_preset):
    dialog = QFileDialog()
    dialog.setFileMode(QFileDialog.FileMode.AnyFile)
    (q_url, ok) = dialog.getSaveFileUrl()
    if not q_url.isValid():
        return
    try:
        export_file = open(q_url.path(), "w")
        encoder = JSONEncoder()
        export_file.write(encoder.encode(app.session.report()))
        post_workout_preset(app, True, f"Report saved to {q_url.path()}")
    except Exception as e:
        post_workout_preset(app, True, str(e) + " ")

def import_performance_report(app: App, preset):
    dialog = QFileDialog()
    dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
    (q_url, ok) = dialog.getOpenFileUrl()
    if not q_url.isValid():
        return
    try:
        app.workout_service.import_report_file(app.user.username, q_url.path())
        preset(app)
    except Exception as e:
        preset(app, None, str(e))

def delete_workout(app: App, preset, workout_id):
    app.workout_service.delete_workout(app.user.username, workout_id)
    preset(app, None)