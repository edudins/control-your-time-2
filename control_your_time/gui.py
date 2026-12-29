"""The Tkinter window."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from .clock import IDLE, PAUSED, RUNNING, Clock, format_elapsed
from .records import DEFAULT_PATH, append_record

RESOURCES = Path(__file__).parent / "res"
MENU_COLOUR = "#123456"
STATUS_COLOUR = "#103C68"
STATUS_TEXT_COLOUR = "#B6C9EC"
REFRESH_MS = 200


class TimeWindow:
    def __init__(self, root, clock=None, record_path=DEFAULT_PATH):
        self.root = root
        self.clock = clock or Clock()
        self.record_path = record_path

        root.title("Control Your Time")
        root.geometry("600x400")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)

        # Tk drops an image that Python no longer references, so keep both.
        self.icon = tk.PhotoImage(file=str(RESOURCES / "time_icon.png"))
        self.logo = tk.PhotoImage(file=str(RESOURCES / "time_logo.png"))
        root.iconphoto(True, self.icon)

        menu = tk.Frame(root, bg=MENU_COLOUR)
        menu.place(x=0, y=0, width=200, height=400)
        tk.Label(menu, image=self.logo, bg=MENU_COLOUR).pack(pady=(10, 20))
        self.start_button = self._button(menu, "START", self.start)
        self.stop_button = self._button(menu, "STOP", self.stop)
        self.pause_button = self._button(menu, "PAUSE", self.toggle_pause)

        status = tk.Frame(root, bg=STATUS_COLOUR)
        status.place(x=200, y=0, width=400, height=400)
        self.time_label = tk.Label(
            status, bg=STATUS_COLOUR, fg="white", font=("Ubuntu", 40, "bold")
        )
        self.time_label.pack(pady=(120, 10))
        self.status_label = tk.Label(
            status,
            bg=STATUS_COLOUR,
            fg=STATUS_TEXT_COLOUR,
            font=("Ubuntu", 12),
            wraplength=360,
        )
        self.status_label.pack()

        self.show("Press START to begin.")
        self._tick()

    def _button(self, parent, text, command):
        button = tk.Button(parent, text=text, width=12, command=command)
        button.pack(pady=4)
        return button

    def start(self):
        self.clock.start()
        self.show("Running ...")

    def toggle_pause(self):
        self.clock.toggle_pause()
        self.show("Paused." if self.clock.state == PAUSED else "Running ...")

    def stop(self):
        """Save the session. Returns False if it could not be saved."""
        if self.clock.state == IDLE:
            return True
        elapsed = self.clock.elapsed()
        try:
            append_record(elapsed, self.record_path)
        except OSError as error:
            # The clock is left alone, so STOP can be tried again.
            self.show(f"Could not save: {error}")
            return False
        self.clock.reset()
        self.show(f"Saved {format_elapsed(elapsed)} to {self.record_path}")
        return True

    def close(self):
        """Save a session that is still open, then close the window."""
        if self.stop() or messagebox.askyesno(
            "Control Your Time",
            "This session could not be saved. Close anyway and lose it?",
            parent=self.root,
        ):
            self.root.destroy()

    def show(self, message):
        state = self.clock.state
        self.start_button.config(state="normal" if state == IDLE else "disabled")
        self.stop_button.config(state="disabled" if state == IDLE else "normal")
        self.pause_button.config(
            state="disabled" if state == IDLE else "normal",
            text="RESUME" if state == PAUSED else "PAUSE",
        )
        self.time_label.config(text=format_elapsed(self.clock.elapsed()))
        self.status_label.config(text=message)

    def _tick(self):
        if self.clock.state == RUNNING:
            self.time_label.config(text=format_elapsed(self.clock.elapsed()))
        self.root.after(REFRESH_MS, self._tick)


def main():
    root = tk.Tk()
    TimeWindow(root)
    root.mainloop()
