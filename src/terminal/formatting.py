from planning.core import PlanEntry, PlannedRest
from workouts.core import Entry, RestPeriod, Workout

DATE_FORMAT = "%Y-%m-%d %H:%M"

def format_plan_entry(entry: PlanEntry) -> str:
    """One line for a planned exercise or rest."""
    if isinstance(entry, PlannedRest):
        return f"{'rest':<14} {entry.duration}s"
    return f"{entry.name:<14} {entry.reps} reps"

def format_result(entry: Entry) -> str:
    """One line for a finished exercise or rest."""
    if isinstance(entry, RestPeriod):
        return f"{'rest':<14} {entry.duration}s"
    weight = f", weight {entry.weight:g}" if entry.weight is not None else ""
    performance = f"{entry.performance:.0f}%" if entry.performance is not None else "-"
    return (f"{entry.name:<14} {entry.reps_complete} done, {entry.reps_failed} failed"
            f"{weight}, {performance}")

def format_workout(workout: Workout) -> str:
    """A saved workout: its id and date, then one line per item."""
    lines = [f"#{workout.id}  {workout.completed_at.strftime(DATE_FORMAT)}"]
    lines += [f"    {format_result(entry)}" for entry in workout.entries]
    return "\n".join(lines)
