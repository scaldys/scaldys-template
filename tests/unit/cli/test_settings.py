"""
Unit tests for scaldys.cli.settings (AppSettings).

Patterns demonstrated
----------------------
- All tests use isolated_app_location so no real OS paths are touched.
- caplog fixture to assert that warning messages are emitted on bad settings.
- Testing save + reload round-trip to verify persistence.
- pytest.raises with pydantic ValidationError.
"""

from __future__ import annotations

import configparser
import logging

import pytest
import typer
from pydantic import ValidationError

from scaldys_template.cli.cli import app
from scaldys_template.cli.settings import AppSettings, get_app_settings

pytestmark = pytest.mark.unit

# ---------------------------------------------------------------------------
# Default state
# ---------------------------------------------------------------------------


class TestAppSettingsDefaults:
    def test_log_level_is_none_when_unset(self, isolated_app_location):
        settings = AppSettings()
        assert settings.log_level is None

    def test_loading_writes_nothing(self, isolated_app_location):
        """Loading only reads: without a settings file, none is created."""
        data_dir = isolated_app_location[2]  # AppLocation.AppDataDir == 2
        AppSettings()
        assert list(data_dir.iterdir()) == []

    def test_loading_without_data_dir_creates_nothing(self, isolated_app_location):
        data_dir = isolated_app_location[2]
        data_dir.rmdir()

        settings = AppSettings()

        assert settings.log_level is None
        assert not data_dir.exists()


# ---------------------------------------------------------------------------
# Getter / setter
# ---------------------------------------------------------------------------


class TestAppSettingsLogLevel:
    @pytest.mark.parametrize("level", ["off", "debug", "info", "warning", "error", "critical"])
    def test_set_valid_log_level(self, isolated_app_location, level: str):
        settings = AppSettings()
        settings.log_level = level
        assert settings.log_level == level

    def test_set_none_clears_log_level(self, isolated_app_location):
        settings = AppSettings()
        settings.log_level = "debug"
        settings.log_level = None
        assert settings.log_level is None

    def test_set_invalid_log_level_raises_validation_error(self, isolated_app_location):
        settings = AppSettings()
        with pytest.raises(ValidationError):
            settings.log_level = "verbose"  # not a valid level

    def test_set_empty_string_clears_log_level(self, isolated_app_location):
        settings = AppSettings()
        settings.log_level = "debug"
        settings.log_level = ""
        assert settings.log_level is None


# ---------------------------------------------------------------------------
# Persistence (save / reload)
# ---------------------------------------------------------------------------


class TestAppSettingsPersistence:
    def test_save_and_reload_preserves_log_level(self, isolated_app_location):
        """A level that was set and saved is read back by a new AppSettings."""
        s1 = AppSettings()
        s1.log_level = "warning"
        s1.save()

        s2 = AppSettings()
        assert s2.log_level == "warning"

    def test_save_writes_ini_file(self, isolated_app_location):
        data_dir = isolated_app_location[2]
        settings = AppSettings()
        settings.log_level = "error"
        settings.save()

        # Verify the raw INI content contains the level we set.
        ini_path = data_dir / AppSettings.SETTINGS_FILE_NAME
        config = configparser.ConfigParser()
        config.read(str(ini_path))
        assert config["DEFAULT"].get("log_level") == "error"


# ---------------------------------------------------------------------------
# Resilience: corrupted or invalid settings file
# ---------------------------------------------------------------------------


class TestAppSettingsResilience:
    def test_corrupted_settings_falls_back_to_defaults(
        self, isolated_app_location, caplog: pytest.LogCaptureFixture
    ):
        """An invalid log_level in the INI file logs a warning and falls back to None."""
        data_dir = isolated_app_location[2]
        ini_path = data_dir / AppSettings.SETTINGS_FILE_NAME

        # Write a settings file with an invalid log_level value.
        ini_path.write_text("[DEFAULT]\nlog_level = totally_invalid\n", encoding="utf-8")

        import logging

        with caplog.at_level(logging.WARNING, logger="scaldys_template"):
            settings = AppSettings()

        assert settings.log_level is None
        assert any("Invalid settings" in r.message for r in caplog.records), (
            "Expected a warning about invalid settings"
        )

    @pytest.mark.parametrize(
        "content",
        [b"log_level = debug\n", b"[DEFAULT]\nlog_level = \xff\xfe\n"],
        ids=["no-section-header", "not-utf8"],
    )
    def test_unreadable_file_falls_back_to_defaults(self, isolated_app_location, caplog, content):
        ini_path = isolated_app_location[2] / AppSettings.SETTINGS_FILE_NAME
        ini_path.write_bytes(content)

        with caplog.at_level(logging.WARNING, logger="scaldys_template.cli.settings"):
            settings = AppSettings()

        assert settings.log_level is None
        assert any("Unreadable settings file" in r.message for r in caplog.records)
        assert ini_path.read_bytes() == content

    def test_file_that_cannot_be_opened_falls_back_to_defaults(self, isolated_app_location, caplog):
        # A directory where the file should be: it exists, but cannot be opened as a file.
        (isolated_app_location[2] / AppSettings.SETTINGS_FILE_NAME).mkdir()

        with caplog.at_level(logging.WARNING, logger="scaldys_template.cli.settings"):
            settings = AppSettings()

        assert settings.log_level is None
        assert any("Unreadable settings file" in r.message for r in caplog.records)

    def test_save_creates_missing_directory_and_file(self, isolated_app_location):
        data_dir = isolated_app_location[2]
        data_dir.rmdir()
        settings = AppSettings()
        settings.log_level = "debug"

        settings.save()

        ini_path = data_dir / AppSettings.SETTINGS_FILE_NAME
        assert ini_path.read_text(encoding="utf-8").splitlines()[:2] == [
            "[DEFAULT]",
            "log_level = debug",
        ]


# ---------------------------------------------------------------------------
# get_app_settings: one instance per CLI run
# ---------------------------------------------------------------------------


@pytest.fixture
def contexts() -> tuple[typer.Context, typer.Context]:
    """Return a root context and a child context, as Typer builds them for a subcommand."""
    command = typer.main.get_command(app)
    root = typer.Context(command)
    return root, typer.Context(command, parent=root)


class TestGetAppSettings:
    def test_loads_and_stores_on_root(self, isolated_app_location, contexts) -> None:
        root, child = contexts

        settings = get_app_settings(child)

        assert isinstance(settings, AppSettings)
        assert root.obj is settings

    def test_second_call_returns_same_instance(
        self, isolated_app_location, contexts, settings_loads
    ) -> None:
        root, child = contexts

        first = get_app_settings(root)
        second = get_app_settings(child)

        assert second is first
        assert len(settings_loads) == 1

    def test_reuses_preloaded_settings(
        self, isolated_app_location, contexts, settings_loads
    ) -> None:
        root, child = contexts
        root.obj = AppSettings()

        assert get_app_settings(child) is root.obj
        assert len(settings_loads) == 1

    def test_other_context_object_is_an_error(self, contexts) -> None:
        root, child = contexts
        root.obj = {"something": "else"}

        with pytest.raises(TypeError, match="AppSettings"):
            get_app_settings(child)
