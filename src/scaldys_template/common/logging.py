"""
Logging set-up: a queue-based configuration with JSON log files and console output.

``setup_logging()`` configures the package logger ``scaldys_template``; every module
logs to ``logging.getLogger(__name__)``, a child of it.
"""

import atexit
import contextlib
import datetime as dt
import json
import logging
import pathlib
from logging.config import dictConfig
from logging.handlers import QueueHandler, RotatingFileHandler
from typing import override

from scaldys_template.__about__ import PACKAGE_NAME
from scaldys_template.common.app_location import AppLocation

__all__ = ["setup_logging"]


LOG_FILE_NAME = f"{PACKAGE_NAME}.log"

# Largely inspired from :
# https://github.com/mCodingLLC/VideosSampleCode/tree/master/videos/135_modern_logging
# logging configuration not read from a configuration file, but directly embedded here.


def setup_logging(level: str | None = "info", verbose: bool = False) -> None:
    """
    Configure and initialize logging for the application.

    This function sets up the logging system with both file and console handlers.
    Log files are stored in JSON Lines format in the application's log directory.
    The logging level can be configured, and console output can be controlled
    via the verbose parameter.

    Parameters
    ----------
    level : str or None, default="info"
        The logging level to set. Valid values are: "off", "debug", "info", "warning", "error", "critical".
        If "off" is specified, logging is disabled. If None is provided, it defaults to "info".
    verbose : bool, default=False
        If True, log messages are output to console according to the specified level.
        If False, console output is limited to CRITICAL level messages and above.

    Raises
    ------
    ValueError
        If an invalid log level is provided.
    Exception
        If there are issues creating log directories or configuring handlers.

    """

    if not level:
        level = "info"

    if level.lower() not in ["off", "debug", "info", "warning", "error", "critical"]:
        raise ValueError(f"Invalid log level ({level}).")

    log_path = AppLocation.get_directory(AppLocation.LogDir)
    if not log_path.exists():
        log_path.mkdir(parents=True)

    log_file_path = log_path.joinpath(LOG_FILE_NAME + ".jsonl")

    _configure_logging(log_file_path)

    queue_handler = logging.getHandlerByName("queue_handler")
    if queue_handler is not None:
        if not isinstance(queue_handler, QueueHandler):
            raise TypeError(
                f"'queue_handler' is a {type(queue_handler).__name__}, not a QueueHandler"
            )
        queue_listener = queue_handler.listener
        # dictConfig creates the listener when the handler is configured with a "listener"
        if queue_listener is None:
            raise RuntimeError("'queue_handler' has no listener")
        queue_listener.start()
        atexit.register(queue_listener.stop)

    logger = logging.getLogger(PACKAGE_NAME)
    # getattr() transforms log_level string to the corresponding integer value
    if level == "off":
        # turn off the logging messages to standard output by specifying a log level above critical
        numeric_level = logging.INFO if verbose else logging.CRITICAL + 1
    else:
        numeric_level = getattr(logging, level.upper())

    logger.setLevel(numeric_level)

    # if verbose, use the log level given by the function parameter,
    if not verbose:
        stdout_handler = logging.getHandlerByName("stdout")
        if stdout_handler is not None:
            stdout_handler.setLevel(logging.CRITICAL + 1)


def _configure_logging(log_file_path: pathlib.Path) -> None:
    # Only the json formatter and the queue_handler are used, leave the others as example
    # QueueHandler: only the file_json handler is used.
    # For user info/progress on the command line, use the verbose flag when invoking this CLI app.
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {
                "is_error": {
                    "()": "logging.Filter",
                    "name": "",
                },
                "non_error": {
                    "()": f"{PACKAGE_NAME}.common.logging.NonErrorFilter",
                },
            },
            "formatters": {
                "verbose": {
                    "format": "%(asctime)s %(message)s",
                    "datefmt": "%Y-%m-%dT%H:%M:%S%z",
                },
                "console": {
                    "format": "%(asctime)s [%(levelname)-s|L%(lineno)-d|%(module)-s] %(message)s",
                    "datefmt": "%Y-%m-%dT%H:%M:%S%z",
                },
                "json": {
                    "()": f"{PACKAGE_NAME}.common.logging.JsonFormatter",
                    "fmt_keys": {
                        "level": "levelname",
                        "message": "message",
                        "timestamp": "timestamp",
                        "logger": "name",
                        "module": "module",
                        "function": "funcName",
                        "line": "lineno",
                        "thread_name": "threadName",
                    },
                },
            },
            "handlers": {
                "stderr": {
                    "class": "logging.StreamHandler",
                    "level": "ERROR",
                    "formatter": "console",
                    "stream": "ext://sys.stderr",
                },
                "stdout": {
                    "class": "logging.StreamHandler",
                    "level": "DEBUG",
                    "formatter": "verbose",
                    "stream": "ext://sys.stdout",
                    "filters": ["non_error"],
                },
                "file_json": {
                    "class": f"{PACKAGE_NAME}.common.logging.WindowsSafeRotatingFileHandler",
                    "level": "DEBUG",
                    "formatter": "json",
                    "filename": log_file_path,
                    "maxBytes": 10000,
                    "backupCount": 3,
                },
                "queue_handler": {
                    "class": "logging.handlers.QueueHandler",
                    "handlers": ["file_json"],
                    "respect_handler_level": True,
                },
            },
            "loggers": {
                "root": {"level": "WARNING", "handlers": ["stderr"], "propagate": True},
                f"{PACKAGE_NAME}": {
                    "level": "DEBUG",
                    "handlers": ["queue_handler", "stdout", "stderr"],
                    "propagate": False,
                },
            },
        }
    )


# Custom Logger producing logs in JSON format

LOG_RECORD_BUILTIN_ATTRS = {
    "args",
    "asctime",
    "created",
    "exc_info",
    "exc_text",
    "filename",
    "funcName",
    "levelname",
    "levelno",
    "lineno",
    "module",
    "msecs",
    "message",
    "msg",
    "name",
    "pathname",
    "process",
    "processName",
    "relativeCreated",
    "stack_info",
    "thread",
    "threadName",
    "taskName",
}


class JsonFormatter(logging.Formatter):
    """
    Format each log record as one JSON object (one line of a ``.jsonl`` file).

    Parameters
    ----------
    fmt_keys : dict[str, str] or None
        Maps output keys to ``LogRecord`` attributes (for example
        ``{"level": "levelname"}``). Message and timestamp are always included, and so are
        the record's ``extra`` fields.
    """

    def __init__(
        self,
        *,
        fmt_keys: dict[str, str] | None = None,
    ) -> None:
        super().__init__()
        self.fmt_keys = fmt_keys if fmt_keys is not None else {}

    @override
    def format(self, record: logging.LogRecord) -> str:
        """
        Return the record as a JSON string.

        Parameters
        ----------
        record : logging.LogRecord
            The record to format.

        Returns
        -------
        str
            One JSON object; values that JSON cannot represent are converted with ``str``.
        """
        message = self._prepare_log_dict(record)
        return json.dumps(message, default=str)

    def _prepare_log_dict(self, record: logging.LogRecord) -> dict[str, str | None]:
        always_fields = {
            "message": record.getMessage(),
            "timestamp": dt.datetime.fromtimestamp(record.created, tz=dt.UTC).isoformat(),
        }
        if record.exc_info is not None:
            always_fields["exc_info"] = self.formatException(record.exc_info)

        if record.stack_info is not None:
            always_fields["stack_info"] = self.formatStack(record.stack_info)

        message = {
            key: msg_val
            if (msg_val := always_fields.pop(val, None)) is not None
            else getattr(record, val)
            for key, val in self.fmt_keys.items()
        }
        message.update(always_fields)

        for key, val in record.__dict__.items():
            if key not in LOG_RECORD_BUILTIN_ATTRS:
                message[key] = val

        return message


class WindowsSafeRotatingFileHandler(RotatingFileHandler):
    """RotatingFileHandler that silently skips rollover on Windows file-lock errors.

    On Windows, renaming an open log file fails with PermissionError when
    another process holds the file. Skipping the rollover is preferable to
    crashing the logging thread.
    """

    @override
    def doRollover(self) -> None:
        """Roll the log file over, unless another process holds it open (Windows)."""
        with contextlib.suppress(PermissionError):
            super().doRollover()


class NonErrorFilter(logging.Filter):
    """
    A logging filter that passes only DEBUG and INFO records, suppressing WARNING and above.
    """

    @override
    def filter(self, record: logging.LogRecord) -> bool | logging.LogRecord:
        """
        Return whether *record* is DEBUG or INFO.

        Parameters
        ----------
        record : logging.LogRecord
            The record to check.

        Returns
        -------
        bool
            ``True`` for DEBUG and INFO records, ``False`` for WARNING and above.
        """
        return record.levelno <= logging.INFO
