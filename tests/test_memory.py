import tempfile
import unittest
from pathlib import Path

from control_your_time.memory import LIMIT, TaskMemory


class MemoryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.memory = TaskMemory(Path(folder.name) / "time-tasks.txt")

    def test_missing_file_means_no_tasks(self):
        self.assertEqual(self.memory.tasks(), [])
        self.assertEqual(self.memory.suggest("a"), [])

    def test_newest_first_without_repeats(self):
        for task in ["Write report", "Email", "  write   REPORT "]:
            self.memory.add(task)
        self.assertEqual(self.memory.tasks(), ["write REPORT", "Email"])

    def test_empty_description_is_not_stored(self):
        self.memory.add("   ")
        self.assertEqual(self.memory.tasks(), [])

    def test_matches_at_the_start_come_first(self):
        for task in ["Review code", "Code review", "Lunch"]:
            self.memory.add(task)
        self.memory.add("Fix the code")
        self.assertEqual(
            self.memory.suggest("CODE"),
            ["Code review", "Fix the code", "Review code"],
        )

    def test_letters_outside_english(self):
        self.memory.add("Ēdienkarte")
        self.assertEqual(self.memory.suggest("ēdi"), ["Ēdienkarte"])

    def test_oldest_are_forgotten(self):
        for number in range(LIMIT + 1):
            self.memory.add(f"task {number}")
        self.assertEqual(len(self.memory.tasks()), LIMIT)
        self.assertNotIn("task 0", self.memory.tasks())


if __name__ == "__main__":
    unittest.main()
