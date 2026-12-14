# 0004. Pass the shutdown event as a parameter

- Status: Accepted
- Date: 2026-12-14

## Context

On SIGINT or SIGTERM, long-running work (the async pipeline of `process`) should stop
between batches instead of in the middle of an item. The signal handlers live in
`__main__.py`. The pipeline read the flag by importing it from `scaldys_template.__main__`.
When the application ran as `python -m scaldys_template` (as the GUI's detached process
does), `__main__` was already loaded under the name `__main__`, so the import loaded a second
copy of the module with its own flag: the handlers set one flag, the pipeline watched the
other, and shutdown did nothing. The import also broke the layering (ADR 0002).

## Decision

The flag is one `threading.Event`, `shutdown_requested`, in `common/shutdown.py`; the signal
handlers set it. Long-running functions take a stop event as a parameter
(`process_items(..., stop_event: threading.Event | None = None)`), and the command passes
`shutdown_requested` to them. Domain code never imports the flag.

## Alternatives considered

- **Domain code imports the flag from `common/shutdown.py`** – fixes the duplicate-module bug,
  but hides the dependency in a global and makes tests share state.
- **Cancel the asyncio task on the signal** – stops in the middle of an item, and does not
  help synchronous work.

## Consequences

- The event reaches the pipeline however the application is started; tests pass their own
  event.
- Not yet achieved: the signal handlers also raise `KeyboardInterrupt` at once, which
  interrupts the running batch before the between-batch check runs. Stopping between batches
  on a real signal needs the handler to only set the event on the first signal (open in
  `docs/design/architecture.md`, Risks).
- `shutdown_requested` is the one deliberate global; its module docstring says so.
- Every new long-running function should accept a stop event the same way.
