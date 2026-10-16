import json

from planning.core import InvalidPlanError, PlanEntry, PlannedRest, WorkoutPlan
from .menu import Menu

EXERCISE_IDS = ("pushup", "biceps_curl", "db_press")

class PlanMenu(Menu):
    def __init__(self, plan: WorkoutPlan, title: str) -> None:
        super().__init__()
        self._plan = plan
        self.title = title

    def _options(self):
        return {
            "1": ("Show plan", self._show_plan),
            "2": ("Add exercise", self._add_exercise),
            "3": ("Add rest", self._add_rest),
            "4": ("Remove item", self._remove),
            "5": ("Move item", self._move),
            "6": ("Start workout", self._start),
            "7": ("Cancel", self._close),
        }

    def _on_open(self) -> None:
        if self._plan.entries:
            self._show_plan()

    def _show_plan(self) -> None:
        if not self._plan.entries:
            print("The plan is empty.")
        for number, entry in enumerate(self._plan.entries, start=1):
            print(f"  {number}) {self._format_entry(entry)}")

    def _add_exercise(self) -> None:
        print("Exercises: " + ", ".join(EXERCISE_IDS))
        name = input("Exercise: ").strip()
        reps = self._read_int("Reps: ")
        self._try(lambda: self._plan.add_exercise(name, reps))

    def _add_rest(self) -> None:
        duration = self._read_int("Rest (seconds): ")
        self._try(lambda: self._plan.add_rest(duration))

    def _remove(self) -> None:
        index = self._read_int("Item #: ") - 1
        self._try(lambda: self._plan.remove(index))

    def _move(self) -> None:
        index = self._read_int("Move item #: ") - 1
        new_index = self._read_int("To position #: ") - 1
        self._try(lambda: self._plan.move(index, new_index))

    def _start(self) -> None:
        try:
            self._plan.check_ready()
        except InvalidPlanError as e:
            print(e)
            return
        # workout sessions don't exist yet; show what would be handed to one
        print("Workout sessions aren't built yet. This plan would be sent to the session:")
        print(json.dumps(self._plan.to_json(), indent=4))
        self._close()

    def _try(self, change) -> None:
        try:
            change()
        except InvalidPlanError as e:
            print(e)
            return
        self._show_plan()

    @staticmethod
    def _read_int(prompt: str) -> int:
        text = input(prompt).strip().lstrip("#")
        return int(text) if text.isdigit() else 0

    @staticmethod
    def _format_entry(entry: PlanEntry) -> str:
        if isinstance(entry, PlannedRest):
            return f"{'rest':<14} {entry.duration}s"
        return f"{entry.name:<14} {entry.reps} reps"
