
from .app import App

def login(app: App, preset, get_username, get_password, home_preset, admin_preset):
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
        if result.user == None:
            preset(app, f"Login failed. No account exists with the username \"{username}\".")
        elif result.user.locked:
            preset(app, f"Login failed because account is locked.", username)
        elif result.attempts_left > 0:
            preset(app, f"Login failed because password was incorrect. {result.attempts_left} remaining.", username)
        else:
            app.auth_service.lock_user(username)
            preset(app, f"Password was incorrect. Account \"{username}\" was locked. Contact an admin to unlock it.", username)

def register(app: App, preset, get_username, get_password, get_confirm_password, home_preset):
    username = get_username()
    password = get_password()
    confirm_password = get_confirm_password()

    if password != confirm_password:
        preset(app, "Passwords do not match.")
        return

    result = app.auth_service.register(username, password)
    if result.ok:
        home_preset(app)
    else:
        preset(app, "Couldn't create account.")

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