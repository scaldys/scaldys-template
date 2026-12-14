# Architecture

- Status: Partially implemented (R3 and R7 have known gaps, see Risks)
- Last reviewed: 2026-12-14

This document states what the application must provide and why it is built the way it is.
The developer guide's architecture page walks through the code layer by layer
(`docs/developer_guide/source/developers/architecture.rst`); the decisions are recorded as
ADRs in [`docs/adr/`](../adr/README.md).

## Context and goals

Scaldys-Template is a desktop application with a command-line interface (Typer) and a
graphical interface (Tkinter with ttkbootstrap), built and released with `scaldys-project`.
Its structure comes from the reference application of `scaldys-project`, which
`scaldys-project init` copies into each new project with the names replaced; this document and
the ADRs come with it, and describe that structure.

Goals:

- A working application from the first commit: every layer has a small, running example
  (Signal Analyzer, async pipeline, database scaffold, export) that shows the intended
  pattern and is covered by tests.
- The same behaviour however the application is started: installed command, `python -m`,
  or the frozen executable built by PyInstaller.
- Fast start-up for the CLI, and a GUI that stays responsive while it computes.
- For the reference application of `scaldys-project` only (a project created from it may
  drop this goal): exercise every `scaldys-project` feature (Cython compilation, PyInstaller
  and Inno Setup builds, both Sphinx guides), so that a change there is tested here.

Non-goals: a plugin system, a server or web interface, multi-user data.

## Requirements

- **R1 — One entry point.** Every way of starting the application runs
  `scaldys_template/__main__.py`; `scaldys-project` builds the executable from it.
- **R2 — Start-up before the CLI.** Crash handling and signal handling are in place, and the
  environment is validated, before any command line is parsed.
- **R3 — Clean shutdown.** SIGINT or SIGTERM lets long-running work stop at a safe point
  (between batches), not in the middle of an item. Not met yet: see Risks.
- **R4 — Layered packages.** Domain logic does not depend on a user interface, so the CLI and
  the GUI can share it and it can be tested on its own (dependency rules below).
- **R5 — Settings.** User settings persist between runs in a file in the application data
  directory; they are loaded once per run, and loading never writes.
- **R6 — Logging.** Logging is configured once per run, from `--log`/`--verbose` or the saved
  level, with human-readable console output and JSON lines in a rotating log file.
- **R7 — Paths.** The application, data and log directories come from one place
  (`AppLocation`), and resolve correctly for an installed application, a frozen one and a run
  from the source tree (`app_data/` in the repository). One exception remains: see Risks.
- **R8 — Responsive GUI.** The `gui` command returns the terminal at once; long computations
  run off the Tk main thread.
- **R9 — Light imports.** Importing the CLI does not load heavy libraries (numpy,
  matplotlib), and importing a domain or GUI module does not load the CLI framework.

## Design

### Packages and dependency rules

```mermaid
flowchart TD
    main["__main__.py<br/>start-up sequence"] --> cli
    cli["cli/<br/>Typer app, commands, settings"] --> tk
    cli --> core
    cli --> common
    tk["tk/<br/>GUI"] --> core
    tk --> common
    core["core/<br/>domain logic"] --> common
    common["common/<br/>paths, logging, shutdown flag"]
    root["__init__.py<br/>package root"] --> common
```

- `cli/` may import every package below it; `tk/` imports `core/` and `common/`; `core/`
  imports `common/` only; `common/` imports no other package of the project.
- `__about__.py` (names, version) may be imported from everywhere.
- The package root imports only `common/` and `__about__.py`, because it runs on every
  submodule import ([ADR 0006](../adr/0006-keep-the-package-root-free-of-cli-imports.md)).
- CLI commands import the modules that need heavy libraries inside the command functions
  (R9); a test checks that importing the CLI does not load numpy. Domain and GUI modules
  import numpy and matplotlib at module level.

### Start-up and shutdown

`__main__.main()` runs a fixed sequence, then hands over to Typer
([ADR 0003](../adr/0003-start-every-run-through-one-entry-point.md)):

1. `multiprocessing.freeze_support()`, first, for the frozen executable.
1. A CRITICAL-only stderr logging fallback, so errors during start-up are visible.
1. The crash hook (`sys.excepthook`): log and exit with code 1.
1. Signal handlers for SIGINT and SIGTERM.
1. Environment validation.
1. The Typer application; its root callback configures logging (R6) and loads the settings
   (R5).

The signal handlers set `common.shutdown.shutdown_requested`, a `threading.Event`. Commands
pass it to long-running work as a parameter (`process_items(..., stop_event=...)`); the
domain code never reads it from a global
([ADR 0004](../adr/0004-pass-the-shutdown-event-as-a-parameter.md)). The handlers then raise
`KeyboardInterrupt` at once, so today a real signal interrupts the running batch (see Risks).

### Settings

`AppSettings` (`cli/settings.py`) keeps a pydantic model in an INI file in the data
directory ([ADR 0008](../adr/0008-store-settings-in-an-ini-file-validated-by-pydantic.md)).
Loading only reads: a missing, unreadable or invalid file gives the defaults (with a warning
for the last two). `save()` is the only writer. The root callback loads the settings once and
stores them as the root Typer context object; commands use `get_app_settings(ctx)`
([ADR 0005](../adr/0005-load-the-settings-once-per-run.md)).

### GUI process and threads

The `gui` command starts a second, detached process through the same entry point
(`python -m scaldys_template gui`, or the executable with `gui`), marked by an environment
variable, and returns at once
([ADR 0007](../adr/0007-run-the-gui-in-a-detached-process.md)). In the GUI, the Signal
Analyzer computes in a worker thread and passes results to the Tk main thread through a
`queue.Queue`, which the main thread polls with `after()` (R8).

### Domain examples

- Signal Analyzer: `SignalParameters` (pydantic, validated once for GUI and CLI), a pure
  engine (`signal_engine`), JSON parameter files (`parameter_store`); the GUI and the
  `analyze` command share them.
- Async pipeline (`async_processor`): a synchronous `process_items()` that runs
  `asyncio.run()` over batches with a per-item timeout and checks the stop event between
  batches. On `KeyboardInterrupt` it returns no results.
- Database scaffold (`database`): connection, pool and transaction stubs to replace with a
  real driver.

## Key decisions

- [0001](../adr/0001-record-architecture-decisions.md) Record architecture decisions.
- [0002](../adr/0002-layer-the-package-cli-tk-core-common.md) Layer the package:
  `cli` → `tk` → `core` → `common`.
- [0003](../adr/0003-start-every-run-through-one-entry-point.md) Start every run through one
  entry point.
- [0004](../adr/0004-pass-the-shutdown-event-as-a-parameter.md) Pass the shutdown event as a
  parameter.
- [0005](../adr/0005-load-the-settings-once-per-run.md) Load the settings once per run.
- [0006](../adr/0006-keep-the-package-root-free-of-cli-imports.md) Keep the package root free
  of CLI imports.
- [0007](../adr/0007-run-the-gui-in-a-detached-process.md) Run the GUI in a detached process.
- [0008](../adr/0008-store-settings-in-an-ini-file-validated-by-pydantic.md) Store settings
  in an INI file validated by pydantic.

## Risks and open questions

- **R3 is not met.** The signal handlers set the stop event and then raise
  `KeyboardInterrupt` immediately. `asyncio.run()` cancels the running batch, and
  `process_items()` returns an empty list, so completed items are discarded too; the
  between-batch check runs only when the event is set without a signal (tests). A fix: the
  first signal only sets the event, a second one interrupts.
- **R7 has one exception.** `tk/app.py` computes `platformdirs.user_data_dir(APP_NAME)`
  itself, for an attribute (`Application.user_data_dir`) that nothing in the application uses.
- The dependency rules are enforced by review and by two import tests (the CLI does not load
  numpy; the package root does not load the CLI), not by a tool such as import-linter.
- `tk/` is type-checked in basic mode only: most of its strict-mode errors come from
  ttkbootstrap, which ships no types.
- The Rich progress display of `process` is not yet disabled when the output is not a
  terminal or `NO_COLOR` is set.
- `analyze` prints characters (such as `→`) that a Windows console with the cp1252 code page
  cannot encode when the output is redirected.
