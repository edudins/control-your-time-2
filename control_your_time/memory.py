"""Remembering task descriptions, to suggest them again."""

from pathlib import Path

DEFAULT_PATH = Path.home() / "time-tasks.txt"
LIMIT = 200  # the oldest descriptions beyond this are forgotten


def clean(task):
    """A description as it is stored: one line, single spaces."""
    return " ".join(task.split())


class TaskMemory:
    """Past task descriptions, newest first, one per line in a text file."""

    def __init__(self, path=DEFAULT_PATH):
        self.path = Path(path)

    def tasks(self):
        """All remembered descriptions. Raises OSError if unreadable."""
        try:
            text = self.path.read_text(encoding="utf-8-sig", errors="replace")
        except FileNotFoundError:
            return []
        return [task for task in map(clean, text.splitlines()) if task]

    def add(self, task):
        """Put a description first, replacing an older spelling of it."""
        task = clean(task)
        if not task:
            return
        key = task.casefold()
        others = [old for old in self.tasks() if old.casefold() != key]
        lines = [task, *others][:LIMIT]
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
        temporary.replace(self.path)  # never leaves a half-written file

    def suggest(self, typed, count=5):
        """Descriptions matching what was typed: those that start with it
        first, then those that only contain it. Newest first in each group.
        """
        key = clean(typed).casefold()
        tasks = self.tasks()
        starting = [t for t in tasks if t.casefold().startswith(key)]
        containing = [
            t for t in tasks if key in t.casefold() and t not in starting
        ]
        return (starting + containing)[:count]
