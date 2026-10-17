from typing import Callable

class Menu:
    """Base for a numbered terminal menu. Subclasses provide title and options."""

    title: str | None = None

    def __init__(self) -> None:
        self._is_open = False

    def _options(self) -> dict[str, tuple[str, Callable[[], None]]]:
        """Menu key -> (label, action to run when chosen). Rebuilt before every choice."""
        raise NotImplementedError

    def _close(self) -> None:
        self._is_open = False

    def _on_open(self) -> None:
        """Runs once after the title is shown. Override to show something first."""

    def run(self) -> None:
        if self.title:
            print(f"\n{self.title}")
        self._on_open()
        self._is_open = True
        while self._is_open:
            # rebuilt each time, so options can change (e.g. after logging in)
            options = self._options()
            print("\n" + "  ".join(f"{key}) {label}" for key, (label, _) in options.items()))
            choice = input("> ").strip()
            if choice in options:
                options[choice][1]()
            else:
                print("Invalid choice.")
