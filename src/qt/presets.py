
from .menus import menu, button, line_edit, user_block
from .app import App
from . import session

def home_preset(app: App):
    screen = app.screen
    screen.clear()
    screen.title("Raider Trainer")

    if app.user is None:
        screen.prompt("Logged in as guest")
        screen.contents([
            menu(button, [
                ("Start Workout", None, None),
                ("Log In", login_preset, app)
            ])
        ])
    else:
        screen.prompt(f"Welcome, {app.user.username}!")
        screen.contents([
            menu(button, [
                ("Start Workout", None, None),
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