"""Tray controls should never leave the app hidden without a way back."""

from unittest.mock import MagicMock

from PyQt6.QtGui import QCloseEvent

import poemarcut_gui as gui


def test_close_to_tray_requires_visible_icon(monkeypatch, qapp):
    window = MagicMock()
    window._quitting = False
    window._hide_to_tray = gui.PoEMarcutGUI._hide_to_tray.__get__(window)
    window.tray_options["close_to_tray"].isChecked.return_value = True
    monkeypatch.setattr(gui.QSystemTrayIcon, "isSystemTrayAvailable", lambda: True)
    window._tray_icon.isVisible.return_value = False
    assert not window._hide_to_tray("close_to_tray")
    window.hide.assert_not_called()
    window._tray_icon.isVisible.return_value = True
    event = QCloseEvent()
    gui.PoEMarcutGUI.closeEvent(window, event)
    assert not event.isAccepted()
    window.hide.assert_called_once()
    window.settings_window.hide.assert_called_once()
    gui.PoEMarcutGUI._quit(window)
    assert window._quitting
    window.close.assert_called_once()
