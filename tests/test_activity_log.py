"""The application log file: format, roll-over and failures."""

import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from photolibrary.core import activity_log
from photolibrary.core.constants import VERSION


class ActivityLogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "Photo Library.log"
        self.log = activity_log.ActivityLog(self.path).start()
        self.addCleanup(self.log.stop)
        self.addCleanup(logging.getLogger().setLevel, logging.getLogger().level)

    def lines(self):
        self.log.stop()
        return self.path.read_text(encoding="utf-8").splitlines()

    def test_status_lines_carry_time_and_version(self):
        activity_log.STATUS.info("Moved 3 items to the Trash")
        line = self.lines()[-1]
        self.assertRegex(line, r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ")
        self.assertTrue(line.endswith(f" {VERSION}: Moved 3 items to the Trash"), line)

    def test_errors_name_level_thread_and_source_on_every_line(self):
        try:
            raise ValueError("bad file")
        except ValueError:
            logging.getLogger("photolibrary.test").exception("Could not read")
        lines = self.lines()
        self.assertIn(f" {VERSION}: ERROR MainThread photolibrary.test: Could not read", lines[0])
        self.assertTrue(all(line.split(" ")[2] == f"{VERSION}:" for line in lines))
        self.assertIn("ValueError: bad file", lines[-1])

    def test_rolls_over_to_old_log(self):
        self.log.handler.maxBytes = 10
        activity_log.STATUS.info("first line, long enough")
        activity_log.STATUS.info("second")
        self.assertNotIn("first", "\n".join(self.lines()))
        self.assertIn("first", (self.path.parent / "Photo Library.old.log").read_text(encoding="utf-8"))

    def test_unwritable_log_is_skipped(self):
        self.log.stop()
        blocker = self.path.parent / "blocker"
        blocker.write_text("")
        log = activity_log.ActivityLog(blocker / "x.log").start()
        try:
            activity_log.STATUS.info("dropped")  # no exception, nothing printed
        finally:
            log.stop()
        self.assertTrue(blocker.is_file())

    def test_separate_data_folder_keeps_its_own_log(self):
        with patch.dict("os.environ", {"PHOTO_LIBRARY_HOME": "/tmp/demo"}):
            self.assertEqual(activity_log.log_file().name, "photo_library.log")


if __name__ == "__main__":
    unittest.main()
