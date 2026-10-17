# Source

Each folder is one part of the app. The logic packages have a `core/` folder: that's the only part other code should import, and it never prints or asks for input.

| Folder | What it does | Owner |
|---|---|---|
| [auth](auth/README.md) | Accounts, login, lockout, admin actions | Andrii |
| [workouts](workouts/README.md) | Saving, listing and deleting finished workouts (performance reports) | Andrii |
| [planning](planning/README.md) | Building a workout plan: exercises, reps, rests | Andrii |
| [session](session/README.md) | Running a plan set by set and producing the performance report | Andrii |
| [terminal](terminal/README.md) | Terminal version of the whole app, for trying everything without the GUI | Andrii |
| [tests](tests/README.md) | Unit tests for the packages above | Andrii |
| `frontend` | PyQt GUI | Fern |
| `pose_track` | Pose tracking and rep counting with OpenCV | Tuttle |
| `database.py` | Opens the shared SQLite database, `data/raider.db` | Andrii |
| `formats.py` | Helpers shared by the plan and report JSON formats | Andrii |

How they connect: a **plan** (planning) is run by a **session**, which produces a **performance report**, which **workouts** saves for the logged-in user (**auth**).

Run the terminal app with `cd src && python3 -m terminal.cli`.
