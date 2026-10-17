# Workouts

Saves finished workouts per user, from the performance report JSON produced at the end of a workout. Stored in the same SQLite file as [auth](../auth/README.md); no dependencies beyond Python 3.10+.

## For the front end

**Import only from `workouts.core`.** Like `auth.core`, it has no printing or input.

```python
from auth.core import AuthService, UserRepository
from workouts.core import InvalidReportError, WorkoutRepository, WorkoutService

auth = AuthService(UserRepository())
workouts = WorkoutService(WorkoutRepository())

try:
    workouts.save_workout(user.username, report)
except InvalidReportError as e:
    show_error(str(e))

for workout in workouts.list_workouts(user.username):
    ...
workouts.delete_workout(user.username, workout.id)
```

### `WorkoutService`

| Method | Returns |
|---|---|
| `save_workout(username, report)` | `Workout`; raises `InvalidReportError` if the report is malformed |
| `import_report_file(username, path)` | Same as `save_workout`, reading the report from a JSON file |
| `list_workouts(username)` | `list[Workout]`, newest first |
| `delete_workout(username, workout_id)` | `bool`: `False` if that user has no such workout |

Every method takes the username, so a user only ever sees or deletes their own workouts. Guests (nobody logged in) have no username, so they can't save or view workouts; don't offer those actions to them. Passing a username with no account raises `UnknownUserError`.

### Data types

- `Workout`: `id`, `username`, `completed_at` (`datetime`, set when saved), `entries`.
- `entries` is a tuple, in workout order, of:
  - `ExerciseResult`: `name`, `reps_complete`, `reps_failed`, `weight` (`None` if not given), and `performance`: computed, see below.
  - `RestPeriod`: `duration` in seconds.

## Performance report format

A list of exercises and rest periods, in the order they were done. A hardcoded one for testing lives in [data/performance_report.json](../../data/performance_report.json) (`SAMPLE_REPORT_PATH`):

```json
[
    {"name": "biceps_curl", "reps_complete": 10, "reps_failed": 2, "weight": 15},
    {"name": "rest_period", "duration": 30},
    {"name": "db_press", "reps_complete": 6, "reps_failed": 2}
]
```

- `name` is the exercise id. `"rest_period"` is special and takes only `duration` (seconds).
- Exercises require `reps_complete` (full-range reps, as judged by OpenCV) and `reps_failed` (partial reps), both whole numbers. `weight` is optional.
- There's no `performance` field. It's computed whenever it's needed, as `ExerciseResult.performance` = `reps_complete` / (`reps_complete` + `reps_failed`) × 100, or `None` when no reps were attempted. Not storing it means it can never disagree with the reps, and a formula change applies to old workouts too.
- Unknown fields are rejected, so typos like `reps_completed` fail loudly instead of being dropped.

## Storage

Workouts are a `workouts` table in the database shared with auth (`data/raider.db` at the repo root by default, set in `src/database.py`). Each row has the owner's `username` (a foreign key to `users`), `completed_at`, and the validated report as JSON text. Pass the same path to both repositories if you choose another location, and create the `UserRepository` first.

## Layout

| Folder | Purpose | Front end needs it? |
|---|---|---|
| `core/` | `WorkoutService`, data types, report parsing. Its `__init__.py` is the public API | **Yes, only this** |
| `data/` | `WorkoutRepository`: all SQLite access. Re-exported by `core` | No |
| `tests/` | Unit tests | No |

## Tests

```
cd src
python3 -m unittest workouts.tests.test_workouts
```
