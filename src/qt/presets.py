
from .menus import menu, bucket_menu, button, line_edit, user_block, plan_entry_block, available_exercise_block, spinner, selection_list, camera_feed
from .app import App
from . import session
from planning import InvalidPlanError

def home_preset(app: App):
    screen = app.screen
    screen.clear()
    screen.title("Raider Trainer")

    if app.user is None:
        screen.prompt("Logged in as guest")
        screen.contents([
            menu(button, [
                ("Start Workout", workout_quick_preset, app),
                ("Log In", login_preset, app)
            ])
        ])
    else:
        screen.prompt(f"Welcome, {app.user.username}!")
        screen.contents([
            menu(button, [
                ("Start Workout", workout_quick_preset, app),
                ("Saved Workouts", None, None),
                ("Log In", login_preset, app)
            ])
        ])


def login_preset(app: App, prompt = "", username = ""):
    screen = app.screen
    login_menu_elements = []
    login_fields = menu(line_edit, [
            ("Username", 12, False),
            ("Password", 20, True)
        ], login_menu_elements)

    [username_field, password_field] = login_menu_elements
    username_field.setText(username)

    screen.clear()
    screen.title("Log In")
    screen.prompt(prompt)
    screen.contents([
        login_fields,
        menu(button, [
            ("Log In", session.login, app, login_preset, username_field.text, password_field.text, home_preset, admin_preset),
            ("Create Account", create_account_preset, app),
            ("Return Home", home_preset, app)
        ])
    ])

def create_account_preset(app: App, prompt = "", username = "", password = ""):
    screen = app.screen
    create_account_menu_elements = []
    create_account_fields = menu(line_edit, [
            ("Username", 12, False),
            ("Password", 20, False),
        ], create_account_menu_elements)

    [username_field, password_field] = create_account_menu_elements
    username_field.setText(username)
    password_field.setText(password)

    screen.clear()
    screen.title("Create Account")
    screen.prompt(prompt)
    screen.contents([
        create_account_fields,
        menu(button, [
            ("Create Account", session.register, app, create_account_preset, username_field.text, password_field.text, home_preset),
            ("Return to Log In", login_preset, app),
            ("Return Home", home_preset, app)
        ])
    ])

def admin_preset(app: App):
    screen = app.screen

    user_block_data = []

    def lock_user_callback(username):
        session.lock_user(app, admin_preset, username)

    def unlock_user_callback(username):
        session.unlock_user(app, admin_preset, username)

    def reset_password_callback(username):
        admin_preset_reset_password(app, username)

    for user in app.auth_service.list_users():
        user_block_data.append((user.username, user.locked, lock_user_callback, unlock_user_callback, reset_password_callback))

    screen.clear()
    screen.title("Admin Menu")
    screen.contents([
        menu(user_block, user_block_data),
        menu(button, [
            ("End Admin Session", session.logout_to_home, app, home_preset)
        ])
    ])

def admin_preset_reset_password(app: App, username, prompt = ""):
    screen = app.screen
    screen.clear()
    screen.title(f"Reset password for {username}")
    screen.prompt(prompt)

    field_elements = []
    field = menu(line_edit, [
        ("New Password", 20, False),
    ], field_elements)

    [new_password_field] = field_elements

    screen.contents([
        field,
        menu(button, [
            ("Reset Password", session.reset_password, app, admin_preset_reset_password, admin_preset, username, new_password_field.text),
            ("Back to Admin Panel", admin_preset, app)
        ])
    ])

def workout_quick_preset(app: App):
    screen = app.screen
    screen.clear()
    screen.title("Start Workout")
    screen.prompt("Would you like to plan your own workout?")
    screen.contents([
        menu(button, [
            ("Yes", workout_plan_preset, app),
            ("No", session.default_plan, app, workout_loading_preset)
        ])
    ])

def workout_plan_preset(app: App, prompt = ""):
    screen = app.screen
    screen.clear()
    screen.prompt(prompt)
    screen.title("Workout Planning")

    plan_entries = []
    for index, entry in enumerate(app.plan.entries):
        plan_entries.append((entry, session.remove_plan_entry, (app, workout_plan_preset, index), workout_move_plan_preset, (app, index)))

    option_buttons = None
    try:
        app.plan.check_ready()
        option_buttons = [
            ("Load Plan from File", session.load_plan, app, workout_plan_preset),
            ("Save Plan to File", session.save_plan, app, workout_plan_preset),
            ("Start Workout", workout_loading_preset, app),
            ("Cancel", home_preset, app)
        ]
    except:
        option_buttons = [
            ("Load Plan from File", session.load_plan, app, workout_plan_preset),
            ("Save Plan to File", session.save_plan, app, workout_plan_preset),
            ("Cancel", home_preset, app)
        ]

    if len(app.plan.entries) > 0:
        option_buttons.insert(0, ("Clear Plan", session.clear_plan, app, workout_plan_preset))
        try:
            app.plan.check_ready()
        except InvalidPlanError as e:
            screen.prompt(str(e))

    if app.plan.can_add_exercise:
        option_buttons.insert(0, ("Add Exercise", workout_plan_add_preset, app))
    if app.plan.can_add_rest:
        option_buttons.insert(0, ("Add Rest", workout_plan_rest_preset, app))

    screen.contents([
        menu(plan_entry_block, plan_entries),
        menu(button, option_buttons)
    ])

def workout_move_plan_preset(app: App, move_index):
    screen = app.screen
    screen.clear()
    screen.title("Workout Planning")

    plan_entries = []
    for index, entry in enumerate(app.plan.entries):
        if (index == move_index):
            plan_entries.append((entry, None, None, None, None))
        else:
            plan_entries.append((entry, None, None, workout_move_plan_preset, (app, index)))

    move_option_buttons = []
    if move_index > 0:
        move_option_buttons.append(("Move Up", session.move_plan_entry, app, workout_move_plan_preset, move_index, move_index - 1))
    if move_index < len(app.plan.entries) - 1:
        move_option_buttons.append(("Move Down", session.move_plan_entry, app, workout_move_plan_preset, move_index, move_index + 1))
    move_option_buttons.append(("End Move", workout_plan_preset, app))

    screen.contents([
        menu(plan_entry_block, plan_entries),
        menu(button, move_option_buttons)
    ])

def workout_plan_add_preset(app: App):
    screen = app.screen
    screen.clear()
    screen.title("Workout Planning")

    plan_entries = []
    for index, entry in enumerate(app.plan.entries):
        plan_entries.append((entry, None, None, None, None))

    exercise_selection_list = selection_list(app.plan.exercise_ids)
    reps_spinner = spinner("Reps: ", " reps", 15, 5)

    def get_selected_exercise():
        item = exercise_selection_list.currentItem()
        if item != None:
            return item.text()
        return None

    screen.contents([
        bucket_menu([
            exercise_selection_list
        ]),
        menu(plan_entry_block, plan_entries),
        bucket_menu([
            reps_spinner,
            button("Add Exercise", session.add_exercise, app, workout_plan_preset, get_selected_exercise, reps_spinner.value),
            button("Cancel", workout_plan_preset, app)
        ])
    ])

def workout_plan_rest_preset(app: App):
    screen = app.screen
    screen.clear()
    screen.title("Workout Planning")

    plan_entries = []
    for index, entry in enumerate(app.plan.entries):
        plan_entries.append((entry, None, None, None, None))

    rest_duration_spinner = spinner("Duration: ", " seconds", 30, 15)

    screen.contents([
        menu(plan_entry_block, plan_entries),
        bucket_menu([
            rest_duration_spinner,
            button("Add Rest", session.add_rest, app, workout_plan_preset, rest_duration_spinner.value),
            button("Cancel", workout_plan_preset, app)
        ])
    ])

def workout_loading_preset(app: App, prompt = "", load = False):
    screen = app.screen
    screen.clear()

    if load == False:
        screen.prompt("Starting workout...")

    plan_entries = []
    for index, entry in enumerate(app.plan.entries):
        plan_entries.append((entry, None, None, None, None))

    screen.contents([
        menu(plan_entry_block, plan_entries),
        menu(button, [
            ("Cancel", session.cancel_workout, app, home_preset)
        ])
    ])

    while load:
        if app.camera == None:
            screen.prompt("Starting camera...")
            session.start_camera(app)
            screen.prompt("Started camera.")
            break

        if not app.camera.isOpened():
            screen.prompt("Couldn't open camera.")
            app.camera = None
            break

        if app.weight_reader == None:
            screen.prompt("Starting weight reader...")
            session.start_weight_reader(app)
            screen.prompt("Started weight reader.")
            break

        if app.session == None:
            session.start_workout_session(app)
            break

        workout_session_preset(app)
        return

    screen.update(workout_loading_preset, (app, prompt, True))

def workout_session_preset(app: App, _ = None):
    screen = app.screen
    screen.clear()

    camera_frame = app.camera.read()

    screen.contents([
        bucket_menu([
            camera_feed(camera_frame)
        ])
    ])

    screen.update(workout_session_preset, (app, None))