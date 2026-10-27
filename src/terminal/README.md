# Terminal app

Development-only terminal app for trying [auth](../auth/README.md), [workouts](../workouts/README.md), [planning](../planning/README.md) and [sessions](../session/README.md) without the GUI or a camera. It contains no app logic, only menus that call `auth`, `workouts`, `planning` and `session`, so the front end never needs it.

## Run it

```
cd src
python3 -m terminal.cli
```

For webcam rep counting, run it with the project's environment instead (set it up once with `setup/linux_mac` or `setup/windows`):

```
cd src
../.venv/bin/python -m terminal.cli
```

On Windows: `..\.venv\Scripts\python -m terminal.cli`. The first time, the operating system asks for camera permission for your terminal or editor.

It uses the real database, `data/raider.db` at the repo root. Delete that file to reset all accounts and workouts.

## Menus

Enter the number of an option and press Enter.

The app starts on the **homescreen** as a guest, like the flowchart. The homescreen offers:

- **Log in** and **Create account** (guests only). Creating an account logs you in.
- Logging in as the admin (accounts are in `data/accounts.json`) opens the **admin panel**: **List users**, **Lock user**, **Unlock user**, **Reset password** (also unlocks), **Log out** (back to the homescreen as a guest).
- For everyone, guests included:
  - **Begin new workout**: asks "Plan your own workout?". **n** starts the default workout (`data/workout_plan.json`) right away; **y** opens the **planning menu**:
    - **Show plan**, **Add exercise** / **Add rest** (option 2 offers whichever comes next, as they alternate), **Remove item**, **Move item**: edit the plan. Items are numbered from 1.
    - **Load plan from file**, **Save plan to file**: plans are JSON files; type a path.
    - **Start workout**: checks the plan and starts the **workout session** (below).
    - **Cancel**: back to the homescreen.
  - **Workout session**, following the flowchart:
    - First it asks where reps come from: **w** webcam (a camera window with pose tracking counts your reps), **s** simulated by the dummy detector, or **t** typed.
    - Before each exercise: a picture showing how to do it (in webcam mode in the camera window, space to continue; otherwise its file path).
    - Before each set: **Enter weight manually?** **y** to type it, **n** to read it, **s** to skip the exercise. In webcam mode, **n** shows the camera: hold the weight's number up and it's read automatically (green boxes show the numbers it sees), then confirm it (or press **t** in the window to type it). In the other modes, **n** uses the dummy OCR.
    - During a set: in webcam mode, get in position and press space to start (a 3-second countdown), do your reps, and press **n** in the window for the next set. Otherwise type **f** (full rep), **p** (partial rep) or **n** (next set), or watch the simulated reps. Only full reps count down, and the set ends only when you choose.
    - Rests: a live countdown; press Enter when you're ready for the next set.
    - At the end: a summary with performance per exercise, **Was the workout easy or hard?** with advice for your next plan, then **Do you want to save the workout?** (logged-in users only), then **Begin new session?** to run the same plan again.
  - **View saved workouts** (logged-in users only; guests have no storage) shows your saved workouts, newest first, with their `#` id, and offers:
    - **List workouts**: show them again.
    - **Import performance report**: asks for a JSON file path. Press Enter to use the hardcoded test report, `data/performance_report.json`.
    - **Delete workout**: asks for the `#` id shown by **List workouts**.
  - **Log out**: back to being a guest.
- **Quit**: exits the app.

To exit, choose **Quit** on the homescreen, or press Ctrl+C.

## Things to try

- **Lockout:** create `abcdefgh` / `Abcdefg1!xyz`, fail the login 3 times, log in as `admin`, choose **List users** (it shows `LOCKED`), then **Unlock user** or **Reset password**.
- **Planning:** choose **Begin new workout**, answer **y**, and try **Start workout** on the empty plan (refused), adding `squat` (not in the library), then build a plan and start it.
- **A whole workout:** **Begin new workout** → **n** (default plan) → **y** (simulate) → **n** for each weight (dummy OCR) → Enter at each rest → save it, then open **View saved workouts**.
- **Guest mode:** just start the app. **Begin new workout** works as usual, but the saved-workout options aren't there until you log in.
- **Workouts per user:** import the sample as one user, then log in as another. Their list is empty, and they can't delete the first user's workout by its id.
