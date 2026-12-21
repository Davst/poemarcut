"""Exercise the configured pause key independently of pricing actions."""

from unittest.mock import MagicMock

from pynput.keyboard import Key

from poemarcut import keyboard


def test_rebound_pause_key(monkeypatch):
    manager = MagicMock()
    manager.settings = keyboard.settings.PoEMSettings(keys={"stop_key": "f7"}, logic={}, gui={}, currency={})
    monkeypatch.setattr(keyboard.settings, "settings_manager", manager)
    monkeypatch.setattr(keyboard, "is_poe_game_window", lambda: True)
    listener = MagicMock()
    monkeypatch.setattr(keyboard, "Listener", listener)
    mouse = MagicMock()
    monkeypatch.setattr(keyboard, "pyautogui", mouse)
    monkeypatch.setattr(keyboard, "pydirectinput", mouse)
    states = []
    keyboard.KeyboardListenerManager().start(blocking=False, on_toggle=states.append)
    release = listener.call_args.kwargs["on_release"]
    assert release(Key.f7)
    assert release(Key.f2)
    mouse.rightClick.assert_not_called()
    assert release(Key.f7)
    assert release(Key.f2)
    mouse.rightClick.assert_called_once()
    assert states == [False, True]
