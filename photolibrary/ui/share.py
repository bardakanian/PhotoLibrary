"""The macOS share menu (AirDrop, Messages, Mail, Notes…) for files, shown next to a widget."""

import sys
from pathlib import Path

from PySide6.QtCore import QRect
from PySide6.QtWidgets import QWidget

SHARE_LABEL = "Share…"

# The picker must outlive the call that shows it, or its menu can go away with it.
_picker = None


def share_available() -> bool:
    """True on macOS with PyObjC installed; elsewhere Share… is left out."""
    if sys.platform != "darwin":
        return False
    try:
        import AppKit  # noqa: F401
    except ImportError:
        return False
    return True


def share_label(count: int) -> str:
    return SHARE_LABEL if count <= 1 else f"Share {count:,} Items…"


def show_share_menu(paths: list[Path], anchor: QWidget, rect: QRect | None = None) -> tuple[bool, str | None]:
    """Show the share menu for `paths`, pointing at `rect` in `anchor` (its whole area by default).

    Doesn't touch the disk: check that the files exist off the UI thread first.
    """
    global _picker
    if not share_available():
        return False, "Sharing is available on macOS only."
    if not paths:
        return False, "Nothing to share."
    import objc
    from AppKit import NSMaxYEdge, NSSharingServicePicker
    from Foundation import NSMakeRect, NSURL

    window = anchor.window()
    area = rect if rect is not None else anchor.rect()
    corner = anchor.mapTo(window, area.topLeft())
    try:
        # winId() of a top-level Qt window is its NSView, whose coordinates match Qt's (flipped).
        view = objc.objc_object(c_void_p=int(window.winId()))
        _picker = NSSharingServicePicker.alloc().initWithItems_(
            [NSURL.fileURLWithPath_(str(path)) for path in paths])
        _picker.showRelativeToRect_ofView_preferredEdge_(
            NSMakeRect(corner.x(), corner.y(), max(area.width(), 1), max(area.height(), 1)), view, NSMaxYEdge)
    except Exception as exc:  # anything PyObjC raises is reported, not fatal
        return False, str(exc)
    return True, None
