"""Fixtures shared by the CLI tests."""

from __future__ import annotations

import functools

import pytest
from pytest_mock import MockerFixture

from scaldys_template.cli.settings import AppSettings


@pytest.fixture
def settings_loads(mocker: MockerFixture) -> list[AppSettings]:
    """Record every ``AppSettings`` created (each one reads the settings file)."""
    created: list[AppSettings] = []
    original = AppSettings.__init__

    @functools.wraps(original)
    def _recording(self: AppSettings) -> None:
        created.append(self)
        original(self)

    mocker.patch.object(AppSettings, "__init__", _recording)
    return created
