# 0008. Store settings in an INI file validated by pydantic

- Status: Proposed
- Date: 2026-12-14

## Context

The application persists a few user preferences between runs (today the default log level).
Users may edit the file by hand. Invalid content must not stop the application from starting,
and the values must be validated the same way whether they come from the file or from a
command.

## Decision

Store the settings in an INI file (`<package>_settings.ini`, `DEFAULT` section) in the data
directory given by `AppLocation`, written with `configparser` in UTF-8. Validate the values
with a pydantic model (`_SettingsModel`) wrapped by `AppSettings`, which owns the file. A
missing file gives the defaults; a file that cannot be opened or parsed, or holds invalid
values, gives the defaults with a warning and is left unchanged. Only `save()` writes.

This decision is recorded retroactively: the format was chosen before ADRs were kept.

## Alternatives considered

- **TOML** – typed values and comments, but writing it needs an extra dependency
  (`tomllib` only reads).
- **JSON** – no comments, less friendly to edit by hand.
- **Environment variables only** – nothing to persist a preference set with `settings log`.

## Consequences

- Standard library only for the file; pydantic gives one place for validation rules.
- All values are strings in the file; the model converts and validates them.
- Nested or list-valued settings would fit poorly; a move to TOML would supersede this ADR.
