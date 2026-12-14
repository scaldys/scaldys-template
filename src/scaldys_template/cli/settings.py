"""
Persistent application settings, stored in an INI file in the configuration directory.

``AppSettings`` loads the file, validates it with a pydantic model and falls back to the
defaults when the file is missing or invalid. The CLI loads it once per run, in the root
callback, and shares it through the Typer context: commands call ``get_app_settings(ctx)``.
"""

import configparser
import logging
from pathlib import Path
from typing import Any, Literal, cast

import typer
from pydantic import BaseModel, ValidationError

from scaldys_template.__about__ import PACKAGE_NAME
from scaldys_template.common.app_location import AppLocation

__all__ = ["AppSettings", "get_app_settings"]


logger = logging.getLogger(__name__)

# Valid log-level strings accepted by the CLI; empty string means "not configured"
_LogLevel = Literal["off", "debug", "info", "warning", "error", "critical", ""]


class _SettingsModel(BaseModel):
    log_level: _LogLevel = ""

    model_config = {"extra": "ignore"}


class AppSettings:
    """
    Persistent application settings, backed by an INI file in the configuration directory.

    Creating an instance only reads: a missing file gives the defaults. A file that cannot
    be opened or parsed (not INI, not UTF-8), or that holds invalid values, is logged and
    replaced by the defaults; the file is left unchanged. Nothing is written until
    :meth:`save`.
    """

    SETTINGS_FILE_NAME = f"{PACKAGE_NAME}_settings.ini"

    def __init__(self) -> None:
        self._settings_file_path: Path = (
            AppLocation.get_directory(AppLocation.AppDataDir) / self.SETTINGS_FILE_NAME
        )
        self._model: _SettingsModel = self._load()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def log_level(self) -> str | None:
        """Persistent log level (``"DEBUG"`` … ``"CRITICAL"``), or ``None`` when not set."""
        value = self._model.log_level
        return value if value else None

    @log_level.setter
    def log_level(self, value: str | None) -> None:
        self._model = _SettingsModel(log_level=cast(_LogLevel, value or ""))

    def save(self) -> None:
        """
        Write the settings to the INI file (UTF-8), creating its directory if needed.

        Raises
        ------
        OSError
            If the directory or the file cannot be written.
        """
        logger.debug("Saving application settings to %s", self._settings_file_path)
        config = configparser.ConfigParser()
        config["DEFAULT"] = {
            "log_level": self._model.log_level,
        }
        self._settings_file_path.parent.mkdir(parents=True, exist_ok=True)
        with self._settings_file_path.open("w", encoding="utf-8") as configfile:
            config.write(configfile)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _load(self) -> _SettingsModel:
        """Read the INI file; return the defaults when it is missing or invalid."""
        if not self._settings_file_path.exists():
            logger.info("No settings file at %s; using defaults", self._settings_file_path)
            return _SettingsModel()

        logger.info("Loading application settings from %s", self._settings_file_path)
        config = configparser.ConfigParser()
        try:
            # read_file, not read: read() silently skips a file it cannot open.
            with self._settings_file_path.open(encoding="utf-8") as settings_file:
                config.read_file(settings_file)
        except (OSError, configparser.Error, UnicodeDecodeError) as exc:
            logger.warning(
                "Unreadable settings file %s: %s. Using defaults.", self._settings_file_path, exc
            )
            return _SettingsModel()
        raw: dict[str, Any] = dict(config["DEFAULT"])

        try:
            return _SettingsModel(**raw)
        except ValidationError as exc:
            logger.warning(
                "Invalid settings in %s: %s. Using defaults.", self._settings_file_path, exc
            )
            return _SettingsModel()


def get_app_settings(ctx: typer.Context) -> AppSettings:
    """
    Return the settings of this CLI run, loading them only if no one has yet.

    The root callback loads the settings and stores them as the context object, which
    every subcommand's context inherits. A command invoked without the root callback
    (for example a sub-application in a test) loads them here, once.

    Parameters
    ----------
    ctx : typer.Context
        Context of the running command.

    Returns
    -------
    AppSettings
        The single settings instance of this run.

    Raises
    ------
    TypeError
        If the root context object is set to something else: the CLI reserves it for the
        settings.
    """
    root = ctx.find_root()
    if root.obj is None:
        root.obj = AppSettings()
    if not isinstance(root.obj, AppSettings):
        raise TypeError(
            f"The root context object is reserved for AppSettings, got {type(root.obj).__name__}"
        )
    return root.obj
