# Planning

Builds the plan for a workout session: which exercises, how many reps, and rests in between. Weight isn't planned: it's detected during the session, before each set. The plan is handed to the session as workout plan JSON. Plans are saved and loaded as JSON files the user picks (a file dialog in the GUI), never in the database. No dependencies beyond Python 3.10+.

## For the front end

**Import from `planning` itself, not its files.** It has no printing or input.

```python
from planning import InvalidPlanError, WorkoutPlan, load_default_plan, load_plan_file, save_plan_file

library = exercise_library.keys()          # ids the user may pick, e.g. "pushup"

plan = WorkoutPlan(library)                # "Plan workout? Yes": start empty
plan = load_default_plan(library)          # "Plan workout? No": the hardcoded default, start it right away
plan = load_plan_file(path, library)       # "Load" button: path from a file dialog

try:
    plan.add_exercise("pushup", 10)
    plan.add_rest(30)
    plan.check_ready()
except InvalidPlanError as e:
    show_error(str(e))                     # display-ready text

save_plan_file(plan, path)                 # "Save" button: path from a file dialog
session = WorkoutSession(plan)             # start the workout (see session)
```

### `WorkoutPlan`

Every change is checked as it's made, so a plan is never in an invalid state. Indexes are 0-based.

| Member | Does |
|---|---|
| `WorkoutPlan(exercise_ids)` | New empty plan. Only names in `exercise_ids` can be added |
| `entries` | `tuple` of `PlannedExercise` / `PlannedRest`, in order |
| `add_exercise(name, reps)` | Adds to the end; returns the `PlannedExercise` |
| `add_rest(duration)` | Adds a rest of `duration` seconds to the end; returns the `PlannedRest` |
| `can_add_exercise`, `can_add_rest` | Which one may come next, e.g. to show only the matching button |
| `remove(index)` | Removes one entry |
| `move(index, new_index)` | Moves one entry so it ends up at `new_index` |
| `clear()` | Removes every entry |
| `check_ready()` | Raises unless the plan has at least one exercise. Call before starting |
| `to_json()` | The plan as workout plan JSON (see below) |
| `WorkoutPlan.from_json(data, exercise_ids)` | The reverse: a plan from decoded JSON |

Anything invalid raises `InvalidPlanError`, and the plan is left unchanged: an exercise not in the library, `reps` or `duration` below 1 or not whole, or an index out of range.

Also exported: `save_plan_file(plan, path)`, `load_plan_file(path, exercise_ids)`, `load_default_plan(exercise_ids)`, `DEFAULT_PLAN_PATH`.

### Data types

- `PlannedExercise`: `name`, `reps`.
- `PlannedRest`: `duration` in seconds.

## Workout plan format

A list of exercises and rest periods, in order. It mirrors the [performance report](../workouts/README.md#performance-report-format): the session takes a plan in and gives a report out.

```json
[
    {"name": "pushup", "reps": 10},
    {"name": "rest_period", "duration": 30},
    {"name": "biceps_curl", "reps": 10}
]
```

- `name` is an exercise id from the exercise library. `"rest_period"` is special and takes only `duration` (seconds).
- Exercises take `reps` (whole number, 1 or more), and nothing else. It's the planned number of **full-range** reps; the user decides when the set ends.
- Exercises and rests alternate, starting and ending with an exercise: exercise, rest, exercise, … Adding enforces this; **Start** (`check_ready`) catches orders broken by removing or moving items.
- Unknown fields are rejected, including `weight`: it's detected during the session and appears in the performance report instead.

### From plan to performance report

The [session](../session/README.md) turns each plan item into one report item, in the same order:

| Plan | Report |
|---|---|
| `name` | `name` (same) |
| `reps` | `reps_complete`: full-range reps, as judged by OpenCV. Equals `reps` unless the set was ended early |
| *(not in the plan)* | `reps_failed`: partial reps, plus the planned reps not done if the set was ended early |
| *(not in the plan)* | `weight`: added by the session, detected before the set (OCR or typed in) |
| `rest_period` + `duration` | copied as-is |

So a plan item `{"name": "biceps_curl", "reps": 12}` becomes something like `{"name": "biceps_curl", "reps_complete": 10, "reps_failed": 2, "weight": 15}`. Performance (83% here) isn't stored; it's computed from the reps, see [workouts](../workouts/README.md#performance-report-format).

The default workout is [data/workout_plan.json](../../data/workout_plan.json). Edit that file to change it.

## Exercise library

Planning doesn't read the exercise library; pass in the exercise ids that may be planned.
