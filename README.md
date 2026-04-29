# Ananta - The Clock

Ananta is a complete and feature-rich clock application built with Python and Tkinter. It provides a beautiful and user-friendly interface for various time-related functionalities and productivity tools.

## Features

- **World Clock**: Keep track of time across different time zones worldwide. Add custom time zones to monitor simultaneously.
- **Timer**: Set countdown timers with a sleek visual progress indicator.
- **Alarm**: Set multiple alarms with customizable sound styles (Classic Bell, Digital Beep, Soft Chime, Urgent Alert, Low Tone).
- **Stopwatch**: A precision stopwatch for tracking elapsed time with lap recording capability.
- **Focus & Productivity Tools**: A dedicated hub containing techniques to boost productivity:
  - Pomodoro Timer (25 min work / 5 min break)
  - Breathing Exercise (Guided cycles)
  - Flowtime Tracker
  - 52/17 Rule (52 min work / 17 min break)
  - 90-Min Focus (Deep work cycle)
  - 3-3-3 Method
- **Dark/Light Theme**: Built-in toggle for Dark and Light modes to suit your preference.

## Prerequisites

- **Python 3.x**
- **Tkinter** (Usually comes pre-installed with Python)

### Dependencies

Install the required third-party library using `pip`:

```bash
pip install pytz
```

**Optional Dependency (for advanced alarm sounds):**
```bash
pip install pygame
```
*(If `pygame` is not installed, the app will gracefully fall back to the default system bell sound.)*

## How to Run

Navigate to the project directory and execute the main Python script:

```bash
python Code.py.py
```
*(Note: You can rename `Code.py.py` to `ananta_clock.py` or any other preferred name).*
