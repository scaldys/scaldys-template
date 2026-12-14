# 0005. Load the settings once per run

- Status: Accepted
- Date: 2026-12-14

## Context

The settings file was read up to three times in one CLI run: by the Typer root callback (for
the saved log level), then again by the `settings` and `settings log` commands, each creating
its own `AppSettings`. Besides the repeated reads, a change made through one instance was not
seen by the others. The shared Python guidance asks for one settings object, loaded once at
start-up and passed down explicitly.

## Decision

The root callback loads the settings once, through `get_app_settings(ctx)`, which stores the
`AppSettings` instance as the root Typer context object. Commands take a `ctx: typer.Context`
parameter and call `get_app_settings(ctx)` to get the same instance. The root context object
is reserved for the settings: `get_app_settings` raises `TypeError` if it holds anything
else. Loading only reads; `save()` is the only method that writes.

## Alternatives considered

- **A module-level singleton** – one instance, but global state loaded at first use, shared
  between tests, and invisible in command signatures.
- **Pass the settings as a command parameter** – Typer parameters are command-line options;
  it has no injection mechanism for other objects than the context.

## Consequences

- One read per run; every command sees the same values.
- A command invoked without the root callback (a sub-application in a test) loads the
  settings itself, once.
- Another object that commands need to share must be attached to the settings or get a
  container of its own; the root context object is taken.
