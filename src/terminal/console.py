import math
import sys
import time
from collections.abc import Callable
from getpass import getpass

def read_password(prompt: str = "Password: ") -> str:
    # no TTY (e.g. piped input): can't read keystrokes, so fall back to hidden input
    if not sys.stdin.isatty():
        return getpass(prompt)

    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars = []

    if sys.platform == "win32":
        import msvcrt
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"):
                break
            if ch == "\x03":
                raise KeyboardInterrupt
            if ch in ("\x00", "\xe0"):  # special key prefix, skip next code
                msvcrt.getwch()
            elif ch == "\b":
                if chars:
                    chars.pop()
                    sys.stdout.write("\b \b")
            else:
                chars.append(ch)
                sys.stdout.write("*")
            sys.stdout.flush()
    else:
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            while True:
                ch = sys.stdin.read(1)
                if ch in ("\r", "\n"):
                    break
                if ch == "\x03":
                    raise KeyboardInterrupt
                if ch in ("\x7f", "\b"):
                    if chars:
                        chars.pop()
                        sys.stdout.write("\b \b")
                else:
                    chars.append(ch)
                    sys.stdout.write("*")
                sys.stdout.flush()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    sys.stdout.write("\n")
    return "".join(chars)

def prompt_credentials() -> tuple[str, str]:
    return input("Username: ").strip(), read_password()

def ask_yes_no(prompt: str) -> bool:
    return input(f"{prompt} (y/n): ").strip().lower().startswith("y")

def read_int(prompt: str) -> int:
    # anything that isn't a whole number becomes 0, which callers reject with their own message
    text = input(prompt).strip().lstrip("#")
    return int(text) if text.isdigit() else 0

def wait_for_enter_with_timer(seconds_left: Callable[[], float], label: str) -> None:
    """Show a live countdown on one line until the user presses Enter; keeps waiting after 0."""
    if not sys.stdin.isatty():
        # piped input can't be polled; just wait for the line
        input(f"{label}: {seconds_left():.0f}s. Press Enter to continue. ")
        return
    while True:
        left = seconds_left()
        status = f"{label}: {math.ceil(left)}s left" if left > 0 else f"{label} over"
        # padded so a shorter line fully covers the previous one
        sys.stdout.write(f"\r{status}. Press Enter to continue. ".ljust(60))
        sys.stdout.flush()
        if _enter_pressed(timeout=0.25):
            sys.stdout.write("\n")
            return

def _enter_pressed(timeout: float) -> bool:
    if sys.platform == "win32":
        import msvcrt
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if msvcrt.kbhit() and msvcrt.getwch() in ("\r", "\n"):
                return True
            time.sleep(0.02)
        return False
    import select
    ready, _, _ = select.select([sys.stdin], [], [], timeout)
    if ready:
        sys.stdin.readline()
        return True
    return False
