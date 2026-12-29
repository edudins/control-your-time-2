"""Saving finished sessions to a text file."""

from datetime import datetime
from pathlib import Path

from .clock import format_elapsed
from .memory import clean

DEFAULT_PATH = Path.home() / "time-record.txt"

HEADER = (
    "TIME SCHEDULE\n"
    "\n"
    "Date: YYYY-MM-DD at HH:MM:SS +ZZZZ Spent: HH:MM:SS | Task\n"
    "--------------------------------------------------\n"
)


def append_record(seconds, path=DEFAULT_PATH, when=None, task=""):
    """Add one session to the file, creating the file if it is missing.

    Raises OSError if the file cannot be written.
    """
    when = when or datetime.now().astimezone()
    line = (
        f"Date: {when:%Y-%m-%d at %H:%M:%S %z} "
        f"Spent: {format_elapsed(seconds)}"
    )
    task = clean(task)
    if task:
        line += f" | {task}"
    line += "\n"
    with open(path, "a+b") as file:  # binary: lets us look at the last byte
        size = file.seek(0, 2)
        if size == 0:
            line = HEADER + line
        else:
            file.seek(size - 1)
            if file.read(1) != b"\n":
                line = "\n" + line
        file.write(line.encode("utf-8"))
