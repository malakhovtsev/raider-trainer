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

1. **Waiting for weight** before each exercise. `set_weight(w)` starts the set. Calling `end_set()` here skips the exercise: all its planned reps count as failed.
2. **In set.** Each `record_rep(full_range=True)` counts down `reps_left`. A partial rep (`full_range=False`) is recorded as failed and doesn't count down. The set ends by itself after the last full-range rep; `end_set()` ends it early; the planned reps not done count as failed (3 of 12 done: 3 complete, 9 failed).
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
| `set_number`, `set_count` | "Set 2 of 5"; during a rest, the set just done |
| `next_entry` | The item after the current one, for "Up next"; `None` at the end |
| `elapsed_seconds` | Workout timer; stops when finished |
| `results` | Finished items so far: `ExerciseResult` / `RestPeriod` from `workouts.core` |
| `set_weight(weight)`, `record_rep(full_range)`, `end_set()`, `end_rest()`, `skip()` | Events, see above |
| `report()` | The performance report JSON; only when finished |

## Plugging in OCR and OpenCV

Tuttle's code implements two small interfaces from `session.core`. The app gives them camera frames:

```python
class RepDetector:                                  # one per set
    def process(self, frame) -> list[bool]: ...     # reps finished in this frame; True = full range

class WeightReader:
    def read_weight(self, frame) -> float | None: ...
```

During a set, the GUI's camera timer calls `feed_frame(session, detector, frame)` for each frame; it records the reps and stops at the end of the set. Before a set, `session.set_weight(reader.read_weight(frame))`.

Until the real ones exist, `DummyRepDetector` (one rep per frame, full 80% of the time) and `DummyWeightReader` (a random weight) follow the same interfaces, so swapping in Tuttle's classes is a one-line change. Both take `rng=random.Random(seed)` for repeatable results.
