import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from control_your_time.clock import IDLE
from control_your_time.gui import TimeWindow
from control_your_time.memory import TaskMemory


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
        self.memory = TaskMemory(self.path.with_name("time-tasks.txt"))
        self.window = TimeWindow(self.root, record_path=self.path, memory=self.memory)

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

    def record(self):
        return self.path.read_text(encoding="utf-8")

    def test_task_is_recorded_remembered_and_cleared(self):
        entry = self.window.task_entry
        entry.text.set("Write report")
        entry.submit()
        self.window.stop()
        self.assertIn("| Write report\n", self.record())
        self.assertEqual(self.memory.tasks(), ["Write report"])
        self.assertEqual(entry.text.get(), "")

    def test_typing_suggests_and_enter_takes_the_choice(self):
        self.memory.add("Write report")
        entry = self.window.task_entry
        entry.text.set("wri")
        self.assertTrue(entry.is_open)
        entry.move(1)
        entry.submit()
        self.assertEqual(entry.text.get(), "Write report")
        self.assertFalse(entry.is_open)
        self.assertEqual(self.window.clock.state, IDLE)  # not started yet

    def test_tab_takes_the_first_match(self):
        self.memory.add("Write report")
        entry = self.window.task_entry
        entry.text.set("rep")
        entry.complete()
        self.assertEqual(entry.text.get(), "Write report")

    def test_enter_does_not_resume_a_paused_session(self):
        self.window.start()
        self.window.toggle_pause()
        self.window.task_entry.submit()
        self.assertEqual(self.window.status_label["text"], "Paused.")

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
