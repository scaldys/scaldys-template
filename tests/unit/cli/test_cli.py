"""Tests for the CLI root module (`scaldys_template.cli.cli`)."""

from __future__ import annotations

import subprocess
import sys

import pytest
from typer.testing import CliRunner

from scaldys_template.cli.cli import app
from scaldys_template.cli.settings import AppSettings

pytestmark = pytest.mark.unit

runner = CliRunner()


def test_importing_the_cli_does_not_import_numpy():
    """Start-up stays fast: heavy libraries load only inside the commands that use them."""
    code = "import sys, scaldys_template.cli.cli; print('numpy' in sys.modules)"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == "False"


class TestAppCallback:
    """The app callback loads the settings once and configures logging."""

    def test_log_flag_still_reads_settings_once(self, isolated_app_location, settings_loads):
        result = runner.invoke(app, ["--log", "debug", "settings"])

        assert result.exit_code == 0, result.output
        assert len(settings_loads) == 1

    def test_version_reads_no_settings(self, isolated_app_location, settings_loads):
        result = runner.invoke(app, ["--version"])

        assert result.exit_code == 0, result.output
        assert settings_loads == []

    def test_saved_level_used_without_log_flag(self, isolated_app_location, mocker):
        settings = AppSettings()
        settings.log_level = "error"
        settings.save()
        setup = mocker.patch("scaldys_template.cli.cli.setup_logging")

        result = runner.invoke(app, ["settings"])

        assert result.exit_code == 0, result.output
        setup.assert_called_once_with("error", False)

    def test_log_flag_overrides_saved_level(self, isolated_app_location, mocker):
        setup = mocker.patch("scaldys_template.cli.cli.setup_logging")

        result = runner.invoke(app, ["--log", "warning", "settings"])

        assert result.exit_code == 0, result.output
        setup.assert_called_once_with("warning", False)
