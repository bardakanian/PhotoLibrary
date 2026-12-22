"""Share… (the macOS share menu) and the viewer's ⋯ menu."""

import sys
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QPushButton

from photolibrary.ui import share
from photolibrary.ui.widgets.info_panel import REVEAL_LABEL, InfoPanel

from .base import WindowTestCase


class ShareModuleTests(unittest.TestCase):
    def test_only_offered_on_macos(self):
        with patch.object(share.sys, "platform", "win32"):
            self.assertFalse(share.share_available())
        if sys.platform == "darwin":
            self.assertTrue(share.share_available())

    def test_label_counts_several_items(self):
        self.assertEqual(share.share_label(1), "Share…")
        self.assertEqual(share.share_label(3), "Share 3 Items…")


class ShareWindowTests(WindowTestCase):
    def setUp(self):
        super().setUp()
        self.shared = []
        patcher = patch.object(self.window, "_show_share_menu",
                               lambda paths, anchor, rect: self.shared.append(list(paths)) or (True, None))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_right_click_shares_every_selected_item(self):
        self.click_row(0)
        self.click_row(1, Qt.KeyboardModifier.ShiftModifier)
        items = self.window.selected_items()
        self.assertEqual(len(items), 2)
        chosen = []

        def choose(menu, *args):
            chosen.append([action.text() for action in menu.actions()])
            next(action for action in menu.actions() if action.text() == "Share 2 Items…").trigger()

        with patch.object(share, "share_available", return_value=True), \
                patch("photolibrary.ui.main_window.share_available", return_value=True), \
                patch.object(self.window, "_exec_menu", choose):
            self.window._grid_context_menu(self.view.visualRect(self.window.model.index(0, 0)).center())
        self.wait_until(lambda: self.shared, message="share menu")
        self.assertEqual(self.shared, [[item.path for item in items]])

    def test_info_panel_button_shares_the_selection(self):
        self.window.info_panel.show()
        self.click_row(2)
        item = self.window.selected_items()[0]
        self.window.info_panel.share_button.click()
        self.wait_until(lambda: self.shared, message="share menu")
        self.assertEqual(self.shared, [[item.path]])

    def test_missing_file_is_reported_instead_of_shared(self):
        self.click_row(0)
        item = self.window.selected_items()[0]
        item.path.unlink()
        with patch.object(self.window, "_error") as error:
            self.window.share_items([item], self.view.viewport())
            self.wait_until(lambda: error.called, message="error shown")
        self.assertEqual(self.shared, [])
        self.assertIn(item.path.name, error.call_args.args[1])

    def test_viewer_has_share_and_a_more_menu(self):
        self.window.open_viewer(0)
        item = self.window.viewer.current_item
        self.assertEqual([action.text().split("\t")[0] for action in self.window.viewer_more_menu.actions()
                          if action.isVisible()],
                         [REVEAL_LABEL, "Open in Default App"])
        revealed = []
        with patch.object(self.window, "reveal_item", revealed.append):
            self.window.viewer_more_menu.actions()[0].trigger()
        self.assertEqual(revealed, [item])
        self.window.viewer_share_button.click()
        self.wait_until(lambda: self.shared, message="share menu")
        self.assertEqual(self.shared, [[item.path]])

    def share_while(self, moving_on) -> list:
        """Share the photo in the viewer, and call `moving_on` while the drive is still answering."""
        self.window.open_viewer(0)
        path, answered, real_exists = self.window.viewer.current_item.path, threading.Event(), Path.exists

        def slow_exists(asked, *args, **kwargs):
            if asked == path:
                answered.wait(5)
            return real_exists(asked, *args, **kwargs)

        with patch.object(Path, "exists", slow_exists):
            button = self.window.viewer_more_button
            self.window.share_items(self.window.target_items(), button, button.rect())
            moving_on()
            answered.set()
            self.window.io_pool.waitForDone(5000)
            self.settle(0.2)
        return self.shared

    def test_share_waits_for_a_slow_drive(self):
        self.assertEqual(len(self.share_while(lambda: None)), 1)

    def test_share_is_dropped_after_leaving_the_viewer(self):
        self.assertEqual(self.share_while(self.window.close_viewer), [])

    def test_share_is_dropped_after_moving_to_another_photo(self):
        self.assertEqual(self.share_while(lambda: self.window.viewer.step(1)), [])

    def test_narrow_viewer_bar_moves_share_into_the_menu_and_clips_nothing(self):
        window, viewer = self.window, self.window.viewer
        share_button = window.viewer_share_button
        if not share.share_available():
            self.skipTest("macOS only")
        window.settings.info_panel_visible = True
        window.info_panel.show()
        window.open_viewer(0)
        viewer.set_faces_available(True)
        viewer.live_button.show()
        viewer.position_label.setText("12,345 of 31,058")
        share_action = window.viewer_more_menu.actions()[-1]

        def buttons():
            return [button for button in (viewer.fit_button, viewer.faces_button, viewer.live_button,
                                          window.viewer_info_button, window.viewer_more_button, share_button)
                    if button.isVisible()]

        window.resize(1500, 800)
        self.settle(0.2)
        self.assertTrue(share_button.isVisible())
        self.assertFalse(share_action.isVisible())
        self.assertIn("Faces", viewer.faces_button.text())
        for width in (1100, 1000, 900):
            window.resize(width, 600)
            self.settle(0.2)
            for button in buttons():
                self.assertGreaterEqual(button.width(), button.sizeHint().width(), f"{button.text()} at {width}")
            self.assertGreaterEqual(viewer.position_label.width(), viewer.position_label.sizeHint().width())
            self.assertLessEqual(viewer.position_label.geometry().right(), window.viewer_info_button.x())
        self.assertFalse(share_button.isVisible())
        self.assertTrue(share_action.isVisible())
        share_action.trigger()
        self.wait_until(lambda: self.shared, message="share menu")
        window.resize(1500, 800)
        self.settle(0.2)
        self.assertTrue(share_button.isVisible())

    def test_info_panel_opens_no_stray_window(self):
        class Watcher(QObject):
            windows = []

            def eventFilter(self, watched, event):
                if event.type() == QEvent.Type.Show and isinstance(watched, QPushButton) and watched.isWindow():
                    self.windows.append(watched.text())
                return False

        watcher = Watcher()
        self.app.installEventFilter(watcher)
        try:
            with patch("photolibrary.ui.widgets.info_panel.share_available", return_value=True):
                panel = InfoPanel()
        finally:
            self.app.removeEventFilter(watcher)
        self.assertEqual(watcher.windows, [])
        self.assertFalse(panel.share_button.isHidden())
