import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from control_your_time.records import HEADER, append_record

WHEN = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone(timedelta(hours=2)))
LINE = "Date: 2026-01-02 at 03:04:05 +0200 Spent: 00:01:05\n"


class RecordsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "time-record.txt"

    def read(self):
        return self.path.read_text(encoding="utf-8")

    def test_new_file_gets_one_header(self):
        append_record(65, self.path, WHEN)
        append_record(65, self.path, WHEN)
        self.assertEqual(self.read(), HEADER + LINE + LINE)

    def test_task_is_written_on_the_same_line(self):
        append_record(65, self.path, WHEN, " Fix\nthe   bug ")
        self.assertEqual(self.read(), HEADER + LINE[:-1] + " | Fix the bug\n")

    def test_line_without_newline_is_not_glued_to(self):
        self.path.write_bytes(b"old line")
        append_record(65, self.path, WHEN)
        self.assertEqual(self.read(), "old line\n" + LINE)

    def test_unwritable_path_raises(self):
        with self.assertRaises(OSError):
            append_record(65, self.path.parent, WHEN)


if __name__ == "__main__":
    unittest.main()
