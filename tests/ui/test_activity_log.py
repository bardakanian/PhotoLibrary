"""Status lines reach the window and the application log, with the time and version."""

import logging

from photolibrary.core import activity_log
from photolibrary.core.constants import VERSION

from .base import WindowTestCase


class ActivityLogWindowTests(WindowTestCase):
    def test_status_line_reaches_the_window_and_the_log(self):
        path = self.app_dir / "activity.log"
        log = activity_log.ActivityLog(path).start()
        level = logging.getLogger().level
        try:
            self.window.set_status("Indexing cancelled")
            self.window.set_status("Indexing cancelled")  # unchanged text is logged once
            self.window.set_status("Exporting  ·  1 of 2", log=False)
            self.assertEqual(self.window.status.text(), "Exporting  ·  1 of 2")
        finally:
            log.stop()
            logging.getLogger().setLevel(level)
        lines = path.read_text(encoding="utf-8").splitlines()
        ours = [line for line in lines if line.endswith(f" {VERSION}: Indexing cancelled")]
        self.assertEqual(len(ours), 1)
        self.assertRegex(ours[0], r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ")
        self.assertFalse(any("Exporting" in line for line in lines))
