# Session

Runs a workout: takes a [workout plan](../planning/README.md), goes through it set by set and rest by rest, and produces the [performance report](../workouts/README.md#performance-report-format). No dependencies beyond Python 3.10+.

## For the front end

**Import only from `session.core`.** It has no printing or input, and **it never waits**: every method updates the session and returns immediately. You feed it events (a typed weight, a rep the camera saw, a button press), so it fits a Qt timer or button callback without threads or async. Call it from one thread; for Qt, the main thread.

```python
from session.core import SessionState, WorkoutSession

session = WorkoutSession(plan)              # a planning.core.WorkoutPlan with at least one exercise

# what to show depends on session.state:
if session.state == SessionState.WAITING_FOR_WEIGHT:
    ...                                      # "Enter weight manually?": textfield, or OCR
    session.set_weight(15)                   # or None for bodyweight / unreadable
elif session.state == SessionState.IN_SET:
    ...                                      # show session.current.name, session.reps_left
    session.record_rep(full_range=True)      # from OpenCV, once per rep
elif session.state == SessionState.RESTING:
    ...                                      # show session.rest_seconds_left
    session.end_rest()                       # when it hits 0, or the user skips
elif session.state == SessionState.FINISHED:
    report = session.report()                # performance report JSON
    if user:                                 # guests can't save
        workouts.save_workout(user.username, report)
```

"Skip to next" can call `session.skip()`, which ends the current set or rest.

### The flow

1. **Waiting for weight** before each exercise. `set_weight(w)` starts the set. Calling `end_set()` here skips the exercise; it's recorded with 0 reps.
2. **In set.** Each `record_rep(full_range=True)` counts down `reps_left`. A partial rep (`full_range=False`) is recorded as failed and doesn't count down. The set ends by itself after the last full-range rep; `end_set()` ends it early and keeps the reps so far.
3. **Resting** for each rest period. `rest_seconds_left` counts down by itself; call `end_rest()` to move on.
4. **Finished** after the last item. `report()` gives the performance report, and `results` the same as objects (`ExerciseResult.performance` is the percentage).

Calling a method in the wrong state, e.g. `record_rep()` while resting, raises `SessionStateError` with display-ready text, and changes nothing.

### `WorkoutSession`

| Member | Is |
|---|---|
| `state` | `SessionState`: `WAITING_FOR_WEIGHT`, `IN_SET`, `RESTING` or `FINISHED` |
| `entries`, `index`, `current` | The plan items, the 0-based position, and the current `PlannedExercise` / `PlannedRest` (`None` when finished) |
| `weight`, `reps_complete`, `reps_failed`, `reps_left` | The current set so far |
| `rest_seconds_left` | Seconds left in the current rest, never below 0 |
| `results` | Finished items so far: `ExerciseResult` / `RestPeriod` from `workouts.core` |
| `set_weight(weight)`, `record_rep(full_range)`, `end_set()`, `end_rest()`, `skip()` | Events, see above |
| `report()` | The performance report JSON; only when finished |

## Plugging in OCR and OpenCV

The session doesn't call the camera code; the camera code calls the session. Whatever Tuttle's code looks like inside, it connects in two places:

- **Weight (OCR):** read a weight from the camera, then `session.set_weight(weight)`, or `None` if it can't read one.
- **Reps (OpenCV):** whenever a rep finishes, `session.record_rep(full_range=...)`: `True` if it was a full range of motion.

Until those exist, `session.core` has stand-ins with the same output, for the terminal and for testing a GUI without a camera:

| Stand-in | Does |
|---|---|
| `DummyWeightReader().read_weight()` | A random weight from 5, 10, 15, 20, 25 |
| `DummyRepDetector().next_rep()` | One rep, immediately: `True` (full) 80% of the time, else `False` |

Both take `rng=random.Random(seed)` for repeatable results.

## Layout

| Folder | Purpose | Front end needs it? |
|---|---|---|
| `core/` | `WorkoutSession`, `SessionState`, the dummies. Its `__init__.py` is the public API | **Yes, only this** |
| `tests/` | Unit tests | No |

## Try it in the terminal

See [the terminal app](../terminal/README.md).

## Tests

```
cd src
python3 -m unittest session.tests.test_session
```
