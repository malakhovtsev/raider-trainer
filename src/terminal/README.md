# Terminal app

Development-only terminal app for trying [auth](../auth/README.md), [workouts](../workouts/README.md) and [planning](../planning/README.md) without the GUI. It contains no app logic, only menus that call `auth.core`, `workouts.core` and `planning.core`, so the front end never needs it.

## Run it

```
cd src
python3 -m terminal.cli
```

It uses the real database, `data/raider.db` at the repo root. Delete that file to reset all accounts and workouts.

## Menus

Enter the number of an option and press Enter.

**Main menu:** **Log in**, **Create account**, **Continue as guest**, **Quit**.

- Logging in as `admin` (password `Admin#Pass13`) opens the **admin panel**: **List users**, **Lock user**, **Unlock user**, **Log out**.
- Logging in as any other account, or **Continue as guest**, opens the **home menu**:
  - **Begin new workout**: asks "Plan your own workout?". **n** loads the default workout (`data/workout_plan.json`), **y** starts an empty plan. Either way it opens the **planning menu**:
    - **Show plan**, **Add exercise**, **Add rest**, **Remove item**, **Move item**: edit the plan. Items are numbered from 1.
    - **Start workout**: checks the plan and prints the workout plan JSON that will be handed to the session (sessions aren't built yet).
    - **Cancel**: back to the home menu.
  - Logged-in users only (guests have no storage):
    - **List workouts**: your saved workouts, newest first, with their `#` id.
    - **Import performance report**: asks for a JSON file path. Press Enter to use the hardcoded test report, `data/performance_report.json`.
    - **Delete workout**: asks for the `#` id shown by **List workouts**.
  - **Log out** (or **Back to main menu** for guests): back to the main menu.

To exit, choose **Log out** (or **Back to main menu**) and then **Quit**, or press Ctrl+C.

## Things to try

- **Lockout:** create `abcdefgh` / `Abcdefg1!xyz`, fail the login 3 times, log in as `admin`, choose **List users** (it shows `LOCKED`), then **Unlock user**.
- **Planning:** choose **Begin new workout**, answer **y**, and try **Start workout** on the empty plan (refused), adding `squat` (not in the library), then build a plan and start it.
- **Guest mode:** choose **Continue as guest**. **Begin new workout** works as usual, but the saved-workout options aren't there.
- **Workouts per user:** import the sample as one user, then log in as another. Their list is empty, and they can't delete the first user's workout by its id.
