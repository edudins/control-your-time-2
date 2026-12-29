# Control Your Time

A small desktop timer for your work sessions, written in Python with Tkinter.

_Have you ever felt that there is never enough time?_

![The timer running](docs/screenshot.png)

## What it does

- Type what you are working on, then press **Start** or Enter.
- **Start** counts your working time.
- **Pause** / **Resume** leaves breaks out.
- **Stop** saves the session and its description to `time-record.txt` in your
  home folder.
- Earlier descriptions are suggested as you type.
- Closing the window also saves an open session.

## Task suggestions

![Suggestions under the task field](docs/suggestions.png)

| Key | What it does |
|---|---|
| Down, Up | Choose a suggestion. Down in an empty field lists recent tasks |
| Enter, Tab or a click | Take the suggestion |
| Escape | Close the list |
| Enter with no suggestion chosen | Start timing |

The description saved is the one in the field when you press **Stop**, so you
can still correct it while timing.

The last 200 descriptions are kept in `time-tasks.txt` in your home folder, one
per line, newest first. Delete a line to stop it being suggested.

## Install and run

You need [Python](https://www.python.org/downloads/) 3.9 or newer with Tkinter,
and [Git](https://git-scm.com/downloads). The app has no other dependencies.

Check that Tkinter is there (a small test window should open):

```
python -m tkinter
```

If it is missing:

| System | What to do |
|---|---|
| Windows | Run the Python installer again, choose **Modify** and tick **tcl/tk and IDLE** |
| macOS with Homebrew | `brew install python-tk` |
| Debian, Ubuntu | `sudo apt install python3-tk python3-venv` |
| Fedora | `sudo dnf install python3-tkinter` |

### Windows (PowerShell)

```powershell
git clone https://github.com/edudins/control-your-time-2.git
cd control-your-time-2
python -m venv .venv
.venv\Scripts\pip install .
.venv\Scripts\control-your-time
```

### macOS and Linux

```sh
git clone https://github.com/edudins/control-your-time-2.git
cd control-your-time-2
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/control-your-time
```

The last line starts the app; run it again whenever you want the timer.

Already installed? Update from inside the cloned folder with `git pull`, then run
the `pip install .` line again.

To try it without installing anything, run `python -m control_your_time`
(`python3` on macOS and Linux) inside the cloned folder.

## The record file

```
TIME SCHEDULE

Date: YYYY-MM-DD at HH:MM:SS +ZZZZ Spent: HH:MM:SS | Task
--------------------------------------------------
Date: 2026-12-29 at 23:44:06 +0200 Spent: 01:24:37 | Write the project report
```

The date is when you pressed Stop, with your offset from UTC. Whether time spent
with the computer asleep is counted depends on your operating system.

## What changed from the Java version

This is a port of [control-your-time](https://github.com/edudins/control-your-time).

| Java version | This version |
|---|---|
| Minutes and seconds did not wrap at 60: one hour showed as `01:60:3600` | `01:00:00` |
| Stop while paused saved `00:00:00` | Saves the time worked |
| Pause before Start, then Pause again, counted from 1970 | Pause is disabled until you start |
| Start while running restarted the timer and lost the time | Start is disabled while timing |
| Stop with nothing running wrote an empty record | Stop is disabled |
| Closing the window lost the session | The session is saved |
| Changing the system clock changed the measured time | Uses a monotonic clock |
| Images and the record file depended on the folder you started from | Images ship with the app; the record is in your home folder |
| A failed save showed only in the console | Shown in the window, and the time is kept |
| The window was updated from a background thread | Updated from the UI thread |

## Development

```
python -m unittest
```

See [MAP.md](MAP.md) for where things are.

Created 2021 in Java, ported to Python in 2026 · [dudins.lv](https://www.dudins.lv)
