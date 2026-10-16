from typing import Callable

class Menu:
    """Base for a numbered terminal menu. Subclasses provide title and options."""

    title: str | None = None

    def __init__(self) -> None:
        self._is_open = False

    def _options(self) -> dict[str, tuple[str, Callable[[], None]]]:
        """Menu key -> (label, action to run when chosen)."""
        raise NotImplementedError

    def _close(self) -> None:
        self._is_open = False

    def _on_open(self) -> None:
        """Runs once after the title is shown. Override to show something first."""

    def run(self) -> None:
        options = self._options()
        if self.title:
            print(f"\n{self.title}")
        self._on_open()
        self._is_open = True
        while self._is_open:
            print("\n" + "  ".join(f"{key}) {label}" for key, (label, _) in options.items()))
            choice = input("> ").strip()
            if choice in options:
                options[choice][1]()
            else:
                print("Invalid choice.")
