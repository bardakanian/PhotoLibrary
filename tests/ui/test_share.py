"""Share… (the macOS share menu) and the viewer's ⋯ menu."""

import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import Qt

from photolibrary.ui import share
from photolibrary.ui.widgets.info_panel import REVEAL_LABEL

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
        self.assertEqual([action.text().split("\t")[0] for action in self.window.viewer_more_menu.actions()],
                         [REVEAL_LABEL, "Open in Default App"])
        revealed = []
        with patch.object(self.window, "reveal_item", revealed.append):
            self.window.viewer_more_menu.actions()[0].trigger()
        self.assertEqual(revealed, [item])
        self.window.viewer_share_button.click()
        self.wait_until(lambda: self.shared, message="share menu")
        self.assertEqual(self.shared, [[item.path]])
