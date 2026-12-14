# 0007. Run the GUI in a detached process

- Status: Proposed
- Date: 2026-12-14

## Context

Users start the GUI from a terminal with `scaldys-template gui`. Running the Tk main loop in
the CLI process would hold the terminal until the window closes, and a terminal closed by the
user would take the GUI with it. The GUI must also work from the frozen executable, where
there is no separate Python interpreter.

## Decision

The `gui` command starts a second process through the same entry point (ADR 0003):
`python -m scaldys_template gui` from an installation, or the executable with `gui` when
frozen. It marks the child with an environment variable (`_SCALDYS_GUI_WORKER=1`) and
returns at once. In the child, the same `gui` command sees the variable, builds the Tk
application and runs the main loop. Output is discarded unless `--verbose` is given. Inside
the GUI, long computations run in a worker thread and return results to the Tk main thread
through a `queue.Queue` polled with `after()`.

This decision is recorded retroactively: it was built before ADRs were kept.

## Alternatives considered

- **Main loop in the CLI process** – simplest, but blocks the terminal.
- **A separate GUI executable or entry point** – a second start-up path to keep in step with
  `__main__.py`, and a second build artefact.

## Consequences

- The terminal is free at once; the GUI survives the terminal.
- The child goes through the full start-up sequence (signal handlers, logging fallback). Its
  start-up errors are logged by the `gui` command itself, not by the crash hook, and
  exceptions in Tk callbacks go to Tk's `report_callback_exception`.
- The worker process ends with `os._exit` so that library threads cannot keep it alive. This
  skips `atexit`, so log records still queued for the log file may be lost; without
  `--verbose` the console output is discarded too, so a start-up failure can leave no trace.
