# cython: language_level=3

"""
Process-wide shutdown request and the SIGINT/SIGTERM handler.

``scaldys_template.__main__`` installs :func:`handle_signal` for SIGINT and SIGTERM. What a
signal does depends on whether cooperative work is running:

- Inside a :func:`cooperative_shutdown` block, the first signal only sets
  :data:`shutdown_requested` and writes a notice to stderr; the work checks the event between
  units (for example batches) and stops cleanly. A second signal interrupts at once with
  ``KeyboardInterrupt``.
- Elsewhere, a signal sets :data:`shutdown_requested` and interrupts at once, so commands
  without a stop point still end on the first Ctrl+C.

The blocks are for CLI commands: the GUI process does not install this handler, and the event
is never cleared, so a stop request ends every later block too.

A command wraps its long-running work in ``with cooperative_shutdown() as stop_event:`` and
passes ``stop_event`` to it as a parameter. Core code never imports this module; it receives
the event, which keeps it testable.

This is the project's one deliberate piece of global state: a signal is delivered to the
whole process, so the flag that records it, and the count of running cooperative blocks, are
process-wide too.
"""

from __future__ import annotations

import contextlib
import os
import signal
import threading
import types
from collections.abc import Generator
from contextlib import contextmanager

__all__ = ["cooperative_shutdown", "handle_signal", "shutdown_requested"]

shutdown_requested = threading.Event()
"""Set once SIGINT or SIGTERM was received; never cleared by the application."""

_lock = threading.Lock()
_cooperative_blocks = 0


@contextmanager
def cooperative_shutdown() -> Generator[threading.Event]:
    """
    Run a block in which the first SIGINT/SIGTERM only requests a stop.

    Yields
    ------
    threading.Event
        :data:`shutdown_requested`; pass it to the work as its stop event.
    """
    global _cooperative_blocks
    with _lock:
        _cooperative_blocks += 1
    try:
        yield shutdown_requested
    finally:
        with _lock:
            _cooperative_blocks -= 1


def handle_signal(signum: int, frame: types.FrameType | None) -> None:
    """
    Handle SIGINT and SIGTERM: request a stop, or interrupt.

    Parameters
    ----------
    signum : int
        The signal number.
    frame : types.FrameType or None
        The interrupted stack frame (unused).

    Raises
    ------
    KeyboardInterrupt
        Outside a :func:`cooperative_shutdown` block, or on a second signal inside one.
    """
    first_request = not shutdown_requested.is_set()
    shutdown_requested.set()
    # Read without _lock on purpose: the signal may arrive while the main thread holds it in
    # cooperative_shutdown(), and reading an int is atomic.
    if first_request and _cooperative_blocks > 0:
        _write_stderr(
            "\nStop requested: finishing the current step."
            + (" Press Ctrl+C again to abort." if signum == signal.SIGINT else "")
            + "\n"
        )
        return
    raise KeyboardInterrupt


def _write_stderr(text: str) -> None:
    """Write *text* to stderr without taking Python-level locks (safe in a signal handler).

    Logging or ``print`` could deadlock: the handler runs in the main thread, possibly while
    that thread holds a logging or stream lock.
    """
    with contextlib.suppress(OSError):
        os.write(2, text.encode("utf-8", errors="replace"))
