"""Shared test setup."""
import pytest


@pytest.fixture(autouse=True)
def _private_settings(tmp_path, monkeypatch):
    """Keep every test away from the real settings file (saved occasions, country)."""
    monkeypatch.setenv("CAMERA_CUPBOARD_SETTINGS", str(tmp_path / "settings" / "settings.json"))
