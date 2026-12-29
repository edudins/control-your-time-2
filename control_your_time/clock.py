"""The stopwatch, with no user interface."""

import time

IDLE, RUNNING, PAUSED = "idle", "running", "paused"


def format_elapsed(seconds):
    """Format a number of seconds as HH:MM:SS."""
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class Clock:
    """A stopwatch that is idle, running or paused.

    It reads a monotonic clock, so changing the system time does not
    change the measured duration.
    """

    def __init__(self, now=time.monotonic):
        self._now = now
        self.reset()

    def reset(self):
        self.state = IDLE
        self._counted = 0.0  # seconds from the finished stretches
        self._since = 0.0  # when the current stretch began

    def start(self):
        """Start a new session. Does nothing unless the clock is idle."""
        if self.state == IDLE:
            self.state = RUNNING
            self._since = self._now()

    def toggle_pause(self):
        """Pause or resume. Does nothing while the clock is idle."""
        if self.state == RUNNING:
            self._counted = self.elapsed()
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = RUNNING
            self._since = self._now()

    def elapsed(self):
        """Seconds worked in this session, pauses left out."""
        if self.state == RUNNING:
            return self._counted + self._now() - self._since
        return self._counted
