from planning import InvalidPlanError, WorkoutPlan, load_plan_file, save_plan_file
from .console import read_int
from .formatting import format_plan_entry
from .menu import Menu

class PlanMenu(Menu):
    def __init__(self, plan: WorkoutPlan, title: str) -> None:
        super().__init__()
        self.plan = plan
        """The plan being edited; replaced when one is loaded from a file."""
        self.title = title
        self.started = False
        """True once the user chose Start workout with a valid plan."""

    def _options(self):
        # exercises and rests alternate, so only the one allowed next is offered
        add = (("Add exercise", self._add_exercise) if self.plan.can_add_exercise
               else ("Add rest", self._add_rest))
        actions = [
            ("Show plan", self._show_plan),
            add,
            ("Remove item", self._remove),
            ("Move item", self._move),
            ("Load plan from file", self._load),
            ("Save plan to file", self._save),
            ("Start workout", self._start),
            ("Cancel", self._close),
        ]
        return {str(number): action for number, action in enumerate(actions, start=1)}

    def _on_open(self) -> None:
        if self.plan.entries:
            self._show_plan()

    def _show_plan(self) -> None:
        if not self.plan.entries:
            print("The plan is empty.")
        for number, entry in enumerate(self.plan.entries, start=1):
            print(f"  {number}) {format_plan_entry(entry)}")

    def _add_exercise(self) -> None:
        print("Exercises: " + ", ".join(self.plan.exercise_ids))
        name = input("Exercise: ").strip()
        reps = read_int("Reps: ")
        self._try(lambda: self.plan.add_exercise(name, reps))

    def _add_rest(self) -> None:
        duration = read_int("Rest (seconds): ")
        self._try(lambda: self.plan.add_rest(duration))

    def _remove(self) -> None:
        index = read_int("Item #: ") - 1
        self._try(lambda: self.plan.remove(index))

    def _move(self) -> None:
        index = read_int("Move item #: ") - 1
        new_index = read_int("To position #: ") - 1
        self._try(lambda: self.plan.move(index, new_index))

    def _load(self) -> None:
        # the GUI opens a file dialog here; the terminal asks for the path
        path = input("Plan file to load: ").strip()
        try:
            self.plan = load_plan_file(path, self.plan.exercise_ids)
        except InvalidPlanError as e:
            print(e)
            return
        self._show_plan()

    def _save(self) -> None:
        path = input("Save plan as (e.g. my_plan.json): ").strip()
        try:
            save_plan_file(self.plan, path)
        except InvalidPlanError as e:
            print(e)
            return
        print(f"Saved to {path}.")

    def _start(self) -> None:
        try:
            self.plan.check_ready()
        except InvalidPlanError as e:
            print(e)
            return
        self.started = True
        self._close()

    def _try(self, change) -> None:
        try:
            change()
        except InvalidPlanError as e:
            print(e)
            return
        self._show_plan()
