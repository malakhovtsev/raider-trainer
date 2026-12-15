# Raider Tracker Fitness App

An App to track your exercising, that uses webcam for pose recognition.

## Main Links

- [Website](https://malakhovtsev.github.io/raider-trainer/)

### Download

Prebuilt Windows, macOS, and Linux builds are on the [latest release](https://github.com/malakhovtsev/raider-trainer/releases/latest), no Python setup needed.

The app isn't code-signed, so your OS will flag it as from an unidentified developer the first time you run it:

- **macOS**: right-click the app and choose "Open" (instead of double-clicking) and confirm the warning. If it still won't open, clear the quarantine flag from Terminal: `xattr -cr ~/Downloads/RaiderTrainer.app`
- **Windows**: click "More info" then "Run anyway" on the SmartScreen prompt.

## Requirements

- [Specifications](https://raidermailwright-my.sharepoint.com/:w:/g/personal/badenhop_6_wright_edu/IQAEf2PYb2aHSaE9JBbvHsKSAbgkhz-nkPDbPtC5AQWswzY?e=F8ifZC)

- Requirements/Testing Status 
    - [in Excel](https://raidermailwright-my.sharepoint.com/:x:/g/personal/tuttle_36_wright_edu/IQC4ZmQR85bhQ63KceuUriMUAS8svIz4QiC5Vkd7o-kPxJg?e=vE5M2b) 
    - [Markdown Version](/docs/Requirements.md)

- [Use Case Diagrams](https://raidermailwright-my.sharepoint.com/:u:/g/personal/tuttle_36_wright_edu/IQCN5t60JDIkQ7q1LHa4ugUEAV7ujp2ZrPL_AX3EnewOHQc?e=GMwqTW)

## Flowchart

Flowchart/diagram of planned architecture of the app

![Raider Trainer flowchart](docs/images/raider-trainer-flowchart.png)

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

## Running the App (with GUI)

The run scripts contain the commands needed to run the app with GUI in the virtual environment.

On Linux:

```
run/linux
```

On MacOS:

```
run/mac
```

On Windows:

```
run/windows
```

Alternatively, you can enter the virtual environment yourself and run:

```
cd src
python -m qt.gui
```

## Running the App (with CLI)

To run the app with CLI instead of GUI, add `_terminal` to the end of the script from `run/` or enter the virtual environment and run:

```
cd src
python -m terminal.cli
```

```
run/linux_terminal
run/mac_terminal
run/windows_terminal
```
