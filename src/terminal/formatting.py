from workouts.core import Entry, RestPeriod

def format_result(entry: Entry) -> str:
    """One line for a finished exercise or rest, as in a saved workout or a session summary."""
    if isinstance(entry, RestPeriod):
        return f"{'rest':<14} {entry.duration}s"
    weight = f", weight {entry.weight:g}" if entry.weight is not None else ""
    performance = f"{entry.performance:.0f}%" if entry.performance is not None else "-"
    return (f"{entry.name:<14} {entry.reps_complete} done, {entry.reps_failed} failed"
            f"{weight}, {performance}")

def ask_yes_no(prompt: str) -> bool:
    return input(f"{prompt} (y/n): ").strip().lower().startswith("y")
