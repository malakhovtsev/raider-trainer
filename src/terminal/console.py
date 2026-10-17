import sys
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
