# Raider Tracker Fitness App

An App to track your exercising, that uses webcam for pose recognition.

## Main Links

- [Website](https://malakhovtsev.github.io/raider-trainer/)
- [Download App](https://github.com/malakhovtsev/raider-trainer/releases/latest)

> The app isn't code-signed, so your OS will flag it as from an unidentified developer the first time you run it:
>
> - **macOS**: right-click the app and choose "Open" (instead of double-clicking) and confirm the warning. If it still won't open, clear the quarantine flag from Terminal: `xattr -cr ~/Downloads/RaiderTrainer.app`
> - **Windows**: click "More info" then "Run anyway" on the SmartScreen prompt.

## Setup

The setup scripts create a python virtual environment to install the dependencies for this project into.

On Linux:

```
setup/linux
```

On MacOS:

```
setup/mac
```

On Windows:

```
cmd setup/windows
```

On Linux, if the setup or the camera window fails on a minimal install, add the system packages first (Debian/Ubuntu: `sudo apt install python3-venv libgl1 libglib2.0-0 libxcb1`). If the camera window complains about a "Qt platform plugin" on Wayland, run with `QT_QPA_PLATFORM=xcb`.

The first webcam workout downloads the OCR models, so it needs an internet connection once.

If you're using a python linter or syntax completion tool, you'll have to update the interpreter path to be `.venv/bin/python` so that it can see the installed packages.

## Running the App

The run scripts contain the commands needed to run the app in the virtual environment.

With GUI:

```
run/linux
run/mac
run/windows
```

With CLI instead, add `_terminal` to the end of the script:

```
run/linux_terminal
run/mac_terminal
run/windows_terminal
```

Alternatively, you can enter the virtual environment yourself and run:

```
cd src
python -m qt.gui          # GUI
python -m terminal.cli    # CLI
```

## Requirements

Flowchart/diagram of the app's architecture:

![Raider Trainer flowchart](docs/images/raider-trainer-flowchart.png)

Full requirements list and completion status: [docs/Requirements.md](/docs/Requirements.md)
