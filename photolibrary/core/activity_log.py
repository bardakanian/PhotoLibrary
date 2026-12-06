"""The application log: errors and every status line the window shows, with the time and version.

Records go through a queue to a background thread, so a slow disk never holds up the window,
and a log file that can't be written is skipped. Never log secrets or file contents.
"""

import atexit
import logging
import logging.handlers
import os
import queue
import re
import sys
from pathlib import Path

from .constants import APP_DIR, APP_NAME, VERSION

LIMIT = 5 * 1024 * 1024
# Email addresses (Google Drive folders carry one in their path) never reach the log.
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Status lines are logged here; the window shows the same text.
STATUS = logging.getLogger("status")


def log_file() -> Path:
    # A separate PHOTO_LIBRARY_HOME (demos, smoke tests) keeps its log with its other data.
    if sys.platform == "darwin" and not os.environ.get("PHOTO_LIBRARY_HOME"):
        return Path.home() / "Library" / "Logs" / f"{APP_NAME}.log"
    return APP_DIR / "photo_library.log"


def old_log_file(path: Path) -> Path:
    """Where the previous log goes once the current one passes LIMIT: "Photo Library.old.log"."""
    return path.with_name(f"{path.stem}.old{path.suffix}")


class LineFormatter(logging.Formatter):
    """'2026-12-06 10:51:02 1.4.0: text' on every line; other records also name their level, thread and source."""

    def format(self, record: logging.LogRecord) -> str:
        text = record.getMessage()
        if record.exc_info:
            text += "\n" + self.formatException(record.exc_info)
        if record.stack_info:
            text += "\n" + self.formatStack(record.stack_info)
        if record.name != STATUS.name or record.levelno != logging.INFO:
            text = f"{record.levelname} {record.threadName} {record.name}: {text}"
        text = EMAIL.sub("<email>", text)
        stamp = self.formatTime(record, "%Y-%m-%d %H:%M:%S")
        return "\n".join(f"{stamp} {VERSION}: {line}" for line in text.splitlines() or [""])


class QuietFileHandler(logging.handlers.RotatingFileHandler):
    def handleError(self, record: logging.LogRecord) -> None:
        pass  # a line that can't be written is dropped; the app carries on


class ActivityLog:
    """The running log: stop() writes what is queued and detaches it."""

    def __init__(self, path: Path) -> None:
        self.path = path
        handler = QuietFileHandler(
            path, maxBytes=LIMIT, backupCount=1, encoding="utf-8", delay=True
        )
        # The rotated file is "<name>.old.log" rather than "<name>.log.1".
        handler.namer = lambda name: str(old_log_file(Path(name).with_suffix("")))
        handler.setFormatter(LineFormatter())
        records: queue.SimpleQueue = queue.SimpleQueue()
        self.queue_handler = logging.handlers.QueueHandler(records)
        self.listener = logging.handlers.QueueListener(records, handler)
        self.handler = handler

    def start(self) -> "ActivityLog":
        self.listener.start()
        root = logging.getLogger()
        root.addHandler(self.queue_handler)
        root.setLevel(logging.INFO)
        return self

    def stop(self) -> None:
        logging.getLogger().removeHandler(self.queue_handler)
        self.listener.stop()
        self.handler.close()


def configure(path: Path | None = None) -> ActivityLog | None:
    """Send every log record to the log file. If its folder can't be made, log to stderr instead."""
    path = path or log_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        logging.basicConfig(level=logging.INFO)
        return None
    log = ActivityLog(path).start()
    atexit.register(log.stop)
    return log
