"""Merchant title recognition and hotkey gating."""

from unittest.mock import MagicMock

import pytest
from pynput.keyboard import Key
from PyQt6.QtGui import QImage

from poemarcut import keyboard, merchant


def test_title_requires_letter_contrast():
    header = QImage(180, 36, QImage.Format.Format_RGB32)
    header.fill(0xFFFFE6A0)
    assert not merchant.matches_merchant(header)
    assert not merchant.matches_merchant(QImage())

    # Draw representative vertical strokes independently of the detector's samples.
    for start in (12, 32, 42, 55, 72, 92, 105, 120, 133, 148, 160):
        for x in range(start, start + 3):
            for y in range(10, 28):
                header.setPixel(x, y, 0xFF151515)
    assert merchant.matches_merchant(header)
    assert merchant.matches_merchant(header.scaled(135, 27))


@pytest.fixture
def pricing(monkeypatch):
    manager = MagicMock()
    manager.settings = keyboard.settings.PoEMSettings(keys={}, logic={}, gui={}, currency={})
    manager.settings.logic.merchant_only = True
    monkeypatch.setattr(keyboard.settings, "settings_manager", manager)
    monkeypatch.setattr(keyboard, "is_poe_game_window", lambda: True)
    actions = MagicMock()
    monkeypatch.setattr(keyboard, "pyautogui", actions)
    monkeypatch.setattr(keyboard, "pydirectinput", actions)
    monkeypatch.setattr(keyboard, "pyperclip", actions)
    monkeypatch.setattr(keyboard, "_last_price", 100)
    monkeypatch.setattr(keyboard, "_last_type", "chaos")
    visible = MagicMock(return_value=False)
    monkeypatch.setattr(keyboard, "merchant_visible", visible)
    return actions, visible


@pytest.mark.parametrize("key", [Key.f1, Key.f2, Key.f3, Key.f4])
def test_closed_panel_blocks_pricing(key, pricing):
    actions, visible = pricing
    keyboard.settings.settings_manager.settings.logic.enter_after_calcprice = False
    assert keyboard.on_release(key)
    visible.assert_called_once_with()
    assert not actions.mock_calls
    assert keyboard._last_price is None
    assert keyboard._last_type is None


def test_only_bound_pricing_keys_check_the_header(pricing):
    actions, visible = pricing
    config = keyboard.settings.settings_manager.settings
    config.keys.rightclick_key = "f8"
    assert keyboard.on_release(Key.f2)
    assert keyboard.on_release(Key.space)
    assert not keyboard.on_release(Key.f6)
    visible.assert_not_called()
    visible.side_effect = [True, False]
    assert keyboard.on_release(Key.f8)
    assert keyboard.on_release(Key.f8)
    actions.rightClick.assert_called_once_with()
    assert visible.call_count == 2


def test_disabled_setting_skips_capture(pricing):
    actions, visible = pricing
    keyboard.settings.settings_manager.settings.logic.merchant_only = False
    assert keyboard.on_release(Key.f2)
    actions.rightClick.assert_called_once_with()
    visible.assert_not_called()


def test_capture_failure_blocks_action(monkeypatch):
    monkeypatch.setattr(merchant.sys, "platform", "win32")
    monkeypatch.setattr(merchant.ctypes, "windll", MagicMock(), raising=False)
    monkeypatch.setattr(merchant, "_capture_header", MagicMock(side_effect=OSError))
    assert not merchant.merchant_visible()


def test_rebound_toggle_works_without_merchant_and_respects_focus(monkeypatch, pricing):
    actions, visible = pricing
    keyboard.settings.settings_manager.settings.keys.stop_key = "f7"
    listener = MagicMock()
    monkeypatch.setattr(keyboard, "Listener", listener)
    states = []
    manager = keyboard.KeyboardListenerManager()
    manager.start(blocking=False, on_toggle=states.append)
    release = listener.call_args.kwargs["on_release"]
    assert release(Key.f7)
    assert states == [False]
    assert release(Key.f2)
    visible.assert_not_called()
    monkeypatch.setattr(keyboard, "is_poe_game_window", lambda: False)
    assert release(Key.f7)
    assert states == [False]
    monkeypatch.setattr(keyboard, "is_poe_game_window", lambda: True)
    assert release(Key.f7)
    assert states == [False, True]
    visible.return_value = True
    assert release(Key.f2)
    actions.rightClick.assert_called_once_with()


def test_capture_uses_desktop_coordinates_on_another_monitor(monkeypatch):
    windows = MagicMock()
    monkeypatch.setattr(merchant.ctypes, "windll", windows, raising=False)

    def client_rect(hwnd, rect):
        rect._obj.bottom = 1440
        return True

    def to_screen(hwnd, point):
        point._obj.x -= 3440
        point._obj.y += 50
        return True

    user = windows.user32
    user.GetClientRect.side_effect = client_rect
    user.ClientToScreen.side_effect = to_screen
    windows.gdi32.BitBlt.return_value = False
    assert merchant._capture_header(123).isNull()
    user.GetDC.assert_called_once_with(None)
    user.ReleaseDC.assert_called_once_with(None, user.GetDC.return_value)
    assert windows.gdi32.BitBlt.call_args.args[3:8] == (180, 36, user.GetDC.return_value, -3086, 126)
