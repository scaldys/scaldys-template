"""
Unit tests for the ``settings`` command (``scaldys_template.cli.commands.cmd_settings``).

The commands use the settings the app callback loaded, through ``get_app_settings(ctx)``,
instead of reading the settings file again.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from scaldys_template.cli.cli import app
from scaldys_template.cli.settings import AppSettings
from scaldys_template.common.app_location import AppLocation

pytestmark = pytest.mark.unit

runner = CliRunner()


def _ini(dirs: dict[int, Path]) -> Path:
    return dirs[AppLocation.AppDataDir] / AppSettings.SETTINGS_FILE_NAME


def _save_level(level: str) -> None:
    settings = AppSettings()
    settings.log_level = level
    settings.save()


class TestLoadedOnce:
    @pytest.mark.parametrize("args", [["settings"], ["settings", "log", "warning"]])
    def test_settings_file_read_once(self, isolated_app_location, settings_loads, args) -> None:
        result = runner.invoke(app, args)

        assert result.exit_code == 0, result.output
        assert len(settings_loads) == 1


class TestSettingsCommand:
    def test_show_prints_level(self, isolated_app_location) -> None:
        _save_level("error")

        result = runner.invoke(app, ["settings"])

        assert result.exit_code == 0, result.output
        assert "error" in result.output

    def test_show_without_file_creates_none(self, isolated_app_location) -> None:
        result = runner.invoke(app, ["settings"])

        assert result.exit_code == 0, result.output
        assert not _ini(isolated_app_location).exists()

    def test_set_level_persists(self, isolated_app_location) -> None:
        result = runner.invoke(app, ["settings", "log", "warning"])

        assert result.exit_code == 0, result.output
        assert "log_level = warning" in _ini(isolated_app_location).read_text(encoding="utf-8")

    def test_invalid_level_exits_1_and_keeps_file(self, isolated_app_location) -> None:
        _save_level("info")

        result = runner.invoke(app, ["settings", "log", "loud"])

        assert result.exit_code == 1
        assert "not a valid log level" in result.output
        assert "log_level = info" in _ini(isolated_app_location).read_text(encoding="utf-8")
