
from .menus import menu, bucket_menu, button, line_edit, user_block, plan_entry_block, available_exercise_block, spinner, selection_list, camera_feed, label, camera_feed_overwrite, performance_entry_block, workout_header_block, workout_entry_block, image_display, image_display_overwrite
from .app import App
from . import session
from planning import InvalidPlanError
from session import SessionState
import math
from webcam import PoseRepDetector
import cv2
from terminal import tutorials
from terminal.webcam_set import _BackgroundOcr, _draw_readings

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
                ("Saved Workouts", saved_workout_preset, app),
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
    reps_spinner = spinner("Reps: ", " reps", 10, 5, 100)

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

    rest_duration_spinner = spinner("Duration: ", " seconds", 30, 15, 600)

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

    def retry_open_camera():
        session.start_camera(app)

    retry_open_camera_button = button("Retry Open Camera", retry_open_camera)
    retry_open_camera_button.setVisible(False)

    screen.contents([
        menu(plan_entry_block, plan_entries),
        bucket_menu([
            button("Cancel", session.cancel_workout, app, home_preset),
            retry_open_camera_button
        ])
    ])

    def update_load():
        if app.camera == None:
            screen.prompt("Starting camera...")
            session.start_camera(app)
            screen.prompt("Started camera.")
            return

        if not app.camera.isOpened():
            screen.prompt("Couldn't open camera.")
            retry_open_camera_button.setVisible(True)
            return

        if app.weight_reader == None:
            screen.prompt("Starting weight reader...")
            session.start_weight_reader(app)
            screen.prompt("Started weight reader.")
            return

        if app.session == None:
            session.start_workout_session(app)
            return

        workout_session_preset(app)
        return

    screen.update(update_load)

def workout_session_preset(app: App):
    screen = app.screen
    screen.clear()

    set_blocks = [None, None]
    for entry in app.plan.entries:
        set_blocks.append(plan_entry_block(entry, None, None, None, None))

    ok, camera_frame = app.camera.read()
    feed = camera_feed(camera_frame)

    instructions_image = image_display()
    instructions_image.setVisible(False)
    instructions_image_set = False
    instructions_has_image = False

    feed_visible = True
    reading_weight = False
    ocr = None

    set_number = 1
    set_number_inc = True

    reps_failed = 0
    reps_complete = 0
    reps_missed = 0

    weight_spinner = spinner("Weight: ", " lb", 10, 5, 30)

    def detect_weight():
        nonlocal ocr
        nonlocal reading_weight
        reading_weight = True
        ocr = _BackgroundOcr(app.weight_reader)

    def cancel_detect_weight():
        nonlocal ocr
        nonlocal reading_weight
        reading_weight = False
        if ocr != None:
            ocr.stop()
        ocr = None
            
    def accept_weight():
        session.set_weight(app, weight_spinner.value())

    accept_weight_button = button("Set Weight", accept_weight)
    detect_weight_button = button("Detect Weight", detect_weight)
    cancel_detect_weight_button = button("Cancel Detect", cancel_detect_weight)

    def skip_set():
        nonlocal reps_missed
        reps_missed = app.session.reps_left
        app.session.skip()

    set_x_label = label(f"Set {set_number}")
    skip_set_button = button("Skip Set", skip_set)
    reps_label = label(f"{app.session.reps_left} reps remaining")

    reps_complete_label = label("reps complete")
    reps_failed_label = label("reps failed")
    reps_skipped_label = label("reps skipped")

    rest_remaining_label = label("")
    skip_rest_button = button("Skip Rest", app.session.skip)

    workout_complete_label = label("Workout complete")
    end_workout_button = button("End Workout", post_workout_preset, app)

    screen.contents([
        bucket_menu([
            feed,
            instructions_image
        ]),
        bucket_menu([
            set_x_label,
            *set_blocks,
            weight_spinner,
            accept_weight_button,
            detect_weight_button,
            cancel_detect_weight_button,
            reps_label,
            reps_complete_label,
            reps_failed_label,
            reps_skipped_label,
            skip_set_button,
            rest_remaining_label,
            skip_rest_button,
            workout_complete_label,
            end_workout_button
        ])
    ])

    def update_screen():
        nonlocal instructions_image_set
        nonlocal instructions_has_image
        nonlocal feed_visible
        nonlocal reading_weight
        nonlocal ocr
        nonlocal set_number
        nonlocal set_number_inc
        nonlocal reps_failed
        nonlocal reps_complete
        nonlocal reps_missed

        ok, camera_frame = app.camera.read()

        if not reading_weight:
            camera_frame = cv2.flip(camera_frame, 1)

        session_waiting_for_weight = app.session.state == SessionState.WAITING_FOR_WEIGHT
        weight_spinner.setVisible(session_waiting_for_weight)
        detect_weight_button.setVisible(session_waiting_for_weight and not reading_weight)
        cancel_detect_weight_button.setVisible(session_waiting_for_weight and reading_weight)
        accept_weight_button.setVisible(session_waiting_for_weight)

        if session_waiting_for_weight and not instructions_image_set:
            tutorial_path = tutorials.tutorial_image(app.session.current.name)
            instructions_has_image = tutorial_path != None
            if instructions_has_image:
                image_display_overwrite(instructions_image, tutorial_path)
            instructions_image_set = True
        if not session_waiting_for_weight:
            instructions_image_set = False
            reading_weight = False

        if session_waiting_for_weight and reading_weight:
            ocr.give(camera_frame)
            _draw_readings(camera_frame, ocr.readings)
            weight = ocr.confirmed_weight(set())
            if weight != None:
                weight_spinner.setValue(weight)
                reading_weight = False
                ocr.stop()

        if session_waiting_for_weight and not set_number_inc:
            set_number_inc = True
            set_number = set_number + 1
            set_x_label.setText(f"Set {set_number}")
            reps_missed = 0
            reps_failed = 0
            reps_complete = 0

        session_in_set = app.session.state == SessionState.IN_SET

        session_rest = app.session.state == SessionState.RESTING
        rest_remaining_label.setText(f"{app.session.rest_seconds_left:.0f} seconds remaining")
        rest_remaining_label.setVisible(session_rest)
        skip_rest_button.setVisible(session_rest)

        if session_rest and app.session.rest_seconds_left == 0:
            app.session.end_rest()

        for i in range(2, len(app.plan.entries) + 2):
            set_blocks[i].setVisible(app.session.index == i - 2 and (session_in_set or session_rest or session_waiting_for_weight))
        
        session_finished = app.session.state == SessionState.FINISHED
        set_x_label.setVisible(not session_finished)
        workout_complete_label.setVisible(session_finished)
        end_workout_button.setVisible(session_finished)

        skip_set_button.setVisible(session_in_set)
        reps_label.setVisible(session_in_set)
        reps_complete_label.setVisible(session_in_set or session_rest)
        reps_failed_label.setVisible(session_in_set or session_rest)
        reps_skipped_label.setVisible(session_rest)

        if session_in_set:
            if app.detector == None:
                app.detector = PoseRepDetector(app.session.current.name)
            else:
                for full in app.detector.process(camera_frame):
                    if app.session.reps_left > 0:
                        app.session.record_rep(full)
                        if full:
                            reps_complete = reps_complete + 1
                        else:
                            reps_failed = reps_failed + 1
                camera_frame = app.detector.annotated_frame
                

        if session_in_set and app.session.reps_left == 0:
            app.session.end_set()

        if session_in_set and set_number_inc:
            set_number_inc = False

        reps_label.setText(f"{app.session.reps_left} reps remaining")
        reps_complete_label.setText(f"{reps_complete} reps completed")
        reps_failed_label.setText(f"{reps_failed} reps failed")
        reps_skipped_label.setText(f"{reps_missed} reps skipped")

        # plan_entry_block_overwrite(set_block, app.session.current)

        instructions_image.setVisible(not feed_visible)
        feed.setVisible(feed_visible)

        if instructions_has_image and session_waiting_for_weight and not reading_weight:
            feed.setVisible(False)
            feed_visible = False
        if session_in_set or reading_weight:
            instructions_image.setVisible(False)
            feed_visible = True

        camera_feed_overwrite(feed, camera_frame)

    update_screen()
    screen.update(update_screen)

def post_workout_preset(app: App, easy_choice = None, alt_prompt = ""):
    screen = app.screen
    screen.clear()

    if easy_choice == None:
        screen.prompt("Was the workout easy or hard?")
        screen.contents([
            menu(button, [
                ("Easy", post_workout_preset, app, True),
                ("Hard", post_workout_preset, app, False)
            ])
        ])
        return

    if easy_choice == True:
        screen.prompt("Nice work! Next time, add a set or increase the weight when you plan your workout.")

    if easy_choice == False:
        screen.prompt("Good effort! Next time, try fewer sets or a lighter weight when you plan your workout.")

    if alt_prompt != "":
        screen.prompt(alt_prompt)

    performance_blocks = []
    for entry in app.session.report():
        performance_blocks.append((entry, None))

    save_workout_button = button("Save Workout", session.save_workout, app, post_workout_preset)
    save_workout_button.setVisible(app.user != None)
    export_performance_report_button = button("Export Performance Report", session.export_performance_report, app, post_workout_preset)
    home_button = button("Return Home", session.cancel_workout, app, home_preset)

    screen.contents([
        menu(performance_entry_block, performance_blocks),
        bucket_menu([
            save_workout_button,
            export_performance_report_button,
            home_button
        ])
    ])

def saved_workout_preset(app: App, workout = None, prompt = ""):
    screen = app.screen
    screen.clear()
    screen.title("Saved Workouts")
    screen.prompt(prompt)

    def view_workout(workout):
        saved_workout_preset(app, workout)

    workouts = app.workout_service.list_workouts(app.user.username)
    wk = []
    for user_workout in workouts:
        wk.append((user_workout, view_workout))
    
    if workout == None:
        screen.contents([
            menu(workout_header_block, wk),
            menu(button, [
                ("Return Home", home_preset, app),
                ("Import Performance Report", session.import_performance_report, app, saved_workout_preset)
            ])
        ])
    else:
        performance = []
        for entry in workout.entries:
            performance.append((entry, None))
        screen.contents([
            menu(workout_entry_block, performance),
            menu(button, [
                ("Back to List", saved_workout_preset, app),
                ("Delete Workout", session.delete_workout, app, saved_workout_preset, workout.id),
            ])
        ])
