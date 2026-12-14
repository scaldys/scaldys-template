# 0003. Start every run through one entry point

- Status: Accepted
- Date: 2026-12-14

## Context

The application starts in three ways: the installed `scaldys-template` command,
`python -m scaldys_template`, and the executable built by PyInstaller. Some set-up must happen
before the command line is parsed, in a fixed order: `multiprocessing.freeze_support()` first
(frozen executables), a logging fallback so start-up errors are visible, the crash hook, the
signal handlers, environment validation. A launcher script (`src/scaldys_template.py`) and a
`__main__` block in `cli/cli.py` started the Typer application directly and skipped all of it.

## Decision

`scaldys_template/__main__.py` is the only entry point: the console script, `python -m` and
`scaldys-project`'s executable build all call `__main__.main()`. It runs the start-up
sequence in a fixed order, then hands over to the Typer application. It contains no domain
logic. The launcher script and the `__main__` block in `cli/cli.py` were removed.

## Alternatives considered

- **Set-up in the Typer root callback** – runs after the command line is parsed, too late for
  `freeze_support()` and for errors during parsing.
- **Keep the launcher for running from the source tree** – `python -m scaldys_template` does
  the same without skipping the set-up.

## Consequences

- Every run has the same crash handling, signal handling and logging fallback.
- New start-up concerns go into `__main__.py`, at a deliberate place in the sequence (the
  order is documented there and in the developer guide).
- The GUI's detached process starts through the same entry point (ADR 0007).
