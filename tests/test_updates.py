"""Test update scheduling without downloading or installing software."""

from unittest.mock import MagicMock

import pytest

from poemarcut import update


@pytest.mark.parametrize("restart", [False, True])
def test_apply_only_after_exit(monkeypatch, restart):
    client = MagicMock()
    monkeypatch.setattr(update, "manager", lambda: client)
    client.get_update_pending_restart.return_value = None
    update.apply_on_exit(restart=restart)
    client.wait_exit_then_apply_updates.assert_not_called()
    release = client.check_for_updates.return_value
    release.TargetFullRelease.Version = "1.2.3"
    assert update.download_update() == "1.2.3"
    client.download_updates.assert_called_once_with(release)
    pending = release.TargetFullRelease
    client.get_update_pending_restart.return_value = pending
    assert update.download_update() == "1.2.3"
    client.download_updates.assert_called_once()
    update.apply_on_exit(restart=restart)
    client.wait_exit_then_apply_updates.assert_called_once_with(pending, silent=True, restart=restart)


def test_no_update(monkeypatch):
    client = MagicMock()
    monkeypatch.setattr(update, "manager", lambda: client)
    client.get_update_pending_restart.return_value = None
    client.check_for_updates.return_value = None
    assert update.download_update() is None
    client.download_updates.assert_not_called()
