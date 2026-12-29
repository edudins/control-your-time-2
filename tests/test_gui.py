import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from control_your_time.clock import IDLE
from control_your_time.gui import TimeWindow


class WindowTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"no display: {error}")
        self.root.withdraw()
        self.addCleanup(self.destroy)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "time-record.txt"
        self.window = TimeWindow(self.root, record_path=self.path)

    def destroy(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass  # the test closed the window

    def test_buttons_follow_the_state(self):
        window = self.window
        self.assertEqual(str(window.stop_button["state"]), "disabled")
        window.start_button.invoke()
        self.assertEqual(str(window.start_button["state"]), "disabled")
        window.pause_button.invoke()
        self.assertEqual(window.pause_button["text"], "RESUME")
        window.stop_button.invoke()
        self.assertEqual(window.clock.state, IDLE)
        self.assertIn("Spent: 00:00:00", self.path.read_text(encoding="utf-8"))

    def test_closing_saves_the_open_session(self):
        self.window.start()
        self.window.close()
        self.assertTrue(self.path.exists())

    def test_closing_while_idle_saves_nothing(self):
        self.window.close()
        self.assertFalse(self.path.exists())

    def test_failed_save_keeps_the_session(self):
        self.window.record_path = self.path.parent  # a folder, not a file
        self.window.start()
        self.assertFalse(self.window.stop())
        self.assertNotEqual(self.window.clock.state, IDLE)


if __name__ == "__main__":
    unittest.main()
