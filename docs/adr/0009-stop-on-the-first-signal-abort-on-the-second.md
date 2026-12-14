# 0009. Stop on the first signal, abort on the second

- Status: Accepted
- Date: 2026-12-14

## Context

ADR 0004 passes the shutdown event to long-running work, which checks it between units of
work (batches of the async pipeline). Its consequences note that this did not work on a real
signal: the handler set the event and then raised `KeyboardInterrupt` at once. In the
pipeline, `asyncio.run()` then cancelled the running batch and `process_items()` returned an
empty list, so a Ctrl+C discarded even the items already finished, and the between-batch check
never ran. Most commands, though, have no point at which to stop; for them an immediate
interrupt is the right response.

## Decision

The handler is `common.shutdown.handle_signal`, installed by `__main__.py` for SIGINT and
SIGTERM. It always sets `shutdown_requested`. A command that can stop cleanly runs its work in
`with cooperative_shutdown() as stop_event:` and passes `stop_event` on. Inside such a block
the first signal only sets the event and writes a notice to stderr ("Press Ctrl+C again to
abort"; written with `os.write`, because logging from a signal handler can deadlock); the
second signal raises `KeyboardInterrupt`. Outside a block, every signal raises
`KeyboardInterrupt` at once, as before. The blocks are for CLI commands; the GUI process does
not install the handler.

## Alternatives considered

- **Never raise on the first signal** – correct for cooperative work, but every other command
  would ignore the first Ctrl+C.
- **Let each command install its own handler** – handlers can only be installed from the main
  thread, would be repeated in every command, and must be restored afterwards.
- **Keep partial results on `KeyboardInterrupt`** – collecting finished items from cancelled
  tasks still stops in the middle of an item, which ADR 0004 set out to avoid.

## Consequences

- `process` finishes the running batch on the first Ctrl+C. A second Ctrl+C aborts the running
  batch; `process_items()` then returns no results, and the command keeps the items its
  progress callback already reported. Either way it prints "Stopped on request after N of M
  items" and exits with code 130.
- Commands without `cooperative_shutdown()` behave as before.
- The count of running cooperative blocks is process-wide state next to `shutdown_requested`
  in `common/shutdown.py`; tests that set the event clear it again.
- Covered by unit tests of the handler and by integration tests that run `process` through the
  CLI and raise a real SIGINT at a fixed item.
