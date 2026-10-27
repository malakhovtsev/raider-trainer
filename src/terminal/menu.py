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

    @staticmethod
    def _print_options(options: dict[str, tuple[str, Callable[[], None]]]) -> None:
        # one option per line, numbers right-aligned so 10+ still line up
        width = max(len(key) for key in options)
        print()
        for key, (label, _) in options.items():
            print(f"  {key:>{width}}) {label}")

    def run(self) -> None:
        if self.title:
            print(f"\n{self.title}")
        self._on_open()
        self._is_open = True
        while self._is_open:
            # rebuilt each time, so options can change (e.g. after logging in)
            options = self._options()
            self._print_options(options)
            choice = input("> ").strip()
            if choice in options:
                options[choice][1]()
            else:
                print("Invalid choice.")
