# Terminal app

Development-only terminal app for trying [auth](../auth/README.md) and [workouts](../workouts/README.md) without the GUI. It contains no app logic, only menus that call `auth.core` and `workouts.core`, so the front end never needs it.

## Run it

```
cd src
python3 -m terminal.cli
```

It uses the real database, `data/raider.db` at the repo root. Delete that file to reset all accounts and workouts.

## Menus

Enter the number of an option and press Enter.

**Main menu:** **Log in**, **Create account**, **Quit**.

- Logging in as `admin` (password `Admin#Pass13`) opens the **admin panel**: **List users**, **Lock user**, **Unlock user**, **Log out**.
- Logging in as any other account opens the **workouts menu**:
  - **List workouts**: your saved workouts, newest first, with their `#` id.
  - **Import performance report**: asks for a JSON file path. Press Enter to use the hardcoded test report, `data/performance_report.json`.
  - **Delete workout**: asks for the `#` id shown by **List workouts**.
  - **Log out**: back to the main menu.

To exit, choose **Log out** and then **Quit**, or press Ctrl+C.

## Things to try

- **Lockout:** create `abcdefgh` / `Abcdefg1!xyz`, fail the login 3 times, log in as `admin`, choose **List users** (it shows `LOCKED`), then **Unlock user**.
- **Workouts per user:** import the sample as one user, then log in as another. Their list is empty, and they can't delete the first user's workout by its id.
