.. _settings_guide:

********
Settings
********

``AppSettings`` provides a simple, validated, persistent settings store backed
by a standard INI file.  This page explains how it works and how to extend it.

.. contents:: On this page
   :local:
   :depth: 2


Design
======

The settings stack has two layers:

* **``_SettingsModel``** — a Pydantic ``BaseModel`` that validates raw strings
  from the INI file and provides type-safe access.  ``extra="ignore"`` means
  unknown keys in the file are silently discarded (forward compatibility when
  reading a file written by a newer version of the app).

* **``AppSettings``** — owns the INI file path, reads/writes the file via
  ``configparser``, and exposes a clean property API.

The INI file is stored at::

    <AppDataDir>/<package_name>_settings.ini

On a Windows installation this resolves to something like::

    C:\Users\<user>\AppData\Local\Scaldys\Scaldys-Template\scaldys_template_settings.ini


Lifecycle
=========

Loading only reads.  On construction ``AppSettings`` reads the file (UTF-8)
into ``configparser`` and passes the ``DEFAULT`` section as a ``dict`` to
``_SettingsModel(**raw)``:

* If the file does not exist, the defaults apply.  Nothing is created: a run
  that only reads the settings leaves no file behind.
* If the file cannot be opened or parsed (not INI, not UTF-8), or Pydantic raises a
  ``ValidationError`` (for example a hand-edited, invalid log level), a warning
  is logged and the defaults apply.  The file is left on disk unchanged so the
  user can inspect it.

``save()`` is the only method that writes.  It creates the settings directory
if needed and writes the file in UTF-8; it raises ``OSError`` if it cannot.


Loaded once per run
===================

The settings file is read once per CLI run, by the app callback in ``cli.py``.
``get_app_settings(ctx)`` loads the settings and stores them as the root Typer
context's object, which every subcommand's context inherits.  Commands take a
``ctx: typer.Context`` parameter (Typer does not show it as an option) and ask
for the same instance:

.. code-block:: python

    from scaldys_template.cli.settings import get_app_settings

    @app.command()
    def log(ctx: typer.Context, level: ARG_TYPE_LOG_LEVEL) -> None:
        settings = get_app_settings(ctx)
        settings.log_level = level
        settings.save()

Do not create ``AppSettings()`` in a command: that reads the file a second
time, and a change made through one instance is not seen by the other.  When a
command runs without the app callback (a sub-application invoked on its own in
a test), ``get_app_settings`` loads the settings itself, once.  The root
context object is reserved for the settings: ``get_app_settings`` raises
``TypeError`` if it holds anything else.


Interaction with ``--log``
==========================

The app callback in ``cli.py`` resolves the effective log level:

.. code-block:: python

    settings = get_app_settings(ctx)
    if log_level is None:
        log_level = settings.log_level
    setup_logging(log_level, verbose)

The CLI flag (``--log``) always takes priority over the persisted value.  If
neither is set, ``setup_logging()`` defaults to ``"info"``.

The ``settings log`` command persists the user's preferred default::

    scaldys-template settings log debug

After this, every subsequent run behaves as if ``--log debug`` was passed,
without the user having to type it.


Adding a new setting
====================

Follow these four steps:

1. **Add the field to ``_SettingsModel``**:

   .. code-block:: python

       class _SettingsModel(BaseModel):
           log_level: _LogLevel = ""
           theme: Literal["light", "dark", ""] = ""   # new field

2. **Add a property to ``AppSettings``**:

   .. code-block:: python

       @property
       def theme(self) -> str | None:
           value = self._model.theme
           return value if value else None

       @theme.setter
       def theme(self, value: str | None) -> None:
           self._model = _SettingsModel(
               log_level=cast(_LogLevel, self._model.log_level),
               theme=cast(..., value or ""),
           )

3. **Include it in ``save()``**:

   .. code-block:: python

       config["DEFAULT"] = {
           "log_level": self._model.log_level,
           "theme": self._model.theme,         # new key
       }

4. **Expose it in ``cmd_settings.py``**:

   Add a sub-command next to ``settings log`` so users can change the value via
   the CLI; it gets the settings with ``get_app_settings(ctx)``.


File format
===========

The INI file uses ``configparser``'s DEFAULT section.  A typical file after a
``settings log debug`` call looks like::

    [DEFAULT]
    log_level = debug

Empty string values (the "not configured" sentinel) are written as blank::

    [DEFAULT]
    log_level =

``configparser`` reads blank values as empty strings, which the Pydantic
``Literal["off", "debug", ..., ""]`` validator accepts, and the property
getter converts to ``None`` so callers can use a simple ``if`` check.
