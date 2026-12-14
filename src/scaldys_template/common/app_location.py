"""
Platform-specific application directories (configuration, data, logs, cache).

Resolves the directories with ``platformdirs`` for an installed application, and next to
the executable for a frozen one.
"""

import logging
import os
import platform
import sys
from pathlib import Path

import platformdirs

from scaldys_template.__about__ import APP_NAME, ORGANIZATION_NAME, PACKAGE_NAME

__all__ = ["AppLocation"]


logger = logging.getLogger(__name__)

APP_PATH = Path(__file__).parent.parent
FROZEN_APP_PATH = Path(sys.argv[0]).parent


class AppLocation:
    """
    AppLocation is a static class which retrieves a directory based on the directory type.
    """

    AppDir = 1
    AppDataDir = 2
    LogDir = 3

    @staticmethod
    def get_directory(dir_type: int = AppDir) -> Path:
        """
        Return the directory path for the specified application directory type.

        Parameters
        ----------
        dir_type : int, default 'AppDir'
            The directory type you want.

        Returns
        -------
        Path
            The requested path.

        Raises
        ------
        ValueError
            If unknown application directory type.
        """
        app_path = FROZEN_APP_PATH if is_frozen() else APP_PATH
        if is_running_from_source(app_path):
            app_data_path = app_path.parent.parent.joinpath("app_data")
        else:
            app_data_path = get_os_app_data_path()

        if dir_type == AppLocation.AppDir:
            path = app_path
        elif dir_type == AppLocation.AppDataDir:
            path = app_data_path
        elif dir_type == AppLocation.LogDir:
            path = app_data_path.joinpath("logs")
        else:
            raise ValueError(f"Unknown directory type: {dir_type}")

        logger.debug("Path: %s", path)
        logger.debug("Frozen App Path: %s", FROZEN_APP_PATH)
        logger.debug("App Path: %s", APP_PATH)
        logger.debug("App DataPath: %s", app_data_path)

        return path.resolve()


def is_frozen() -> bool:
    """
    Test whether the application is frozen or not.

    Returns
    -------
    bool
        True if frozen, False otherwise.

    """
    return getattr(sys, "frozen", False)


def get_os_app_data_path() -> Path:
    """
    Return an application specific path for the operating system.

    Returns
    -------
    Path
        The requested path.
    """
    dirs = platformdirs.AppDirs(APP_NAME, multipath=True)

    if platform.system() == "Windows":
        app_data_dir = os.getenv("LOCALAPPDATA")
        if app_data_dir is None:
            raise RuntimeError("LOCALAPPDATA environment variable is not set")
        app_data_path = Path(app_data_dir, ORGANIZATION_NAME, APP_NAME)
    elif platform.system() == "Darwin":
        app_data_path = Path(dirs.user_data_dir)
    else:
        app_data_dir = os.getenv("HOME")
        if app_data_dir is None:
            raise RuntimeError("HOME environment variable is not set")
        app_data_path = Path(app_data_dir, f".{APP_NAME}")

    return app_data_path


def is_running_from_source(app_path: Path) -> bool:
    """
    Test whether the program running from the source tree, based on the path of the script file.

    Parameters
    ----------
    app_path: Path
        The path

    Returns
    -------
    bool
        True if the program is running from the source tree, False otherwise.
    """
    parts = app_path.resolve().parts
    return "src" in parts and PACKAGE_NAME in parts
