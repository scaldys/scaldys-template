# cython: language_level=3

"""
Process-wide shutdown request.

The signal handlers installed by ``scaldys_template.__main__`` set
:data:`shutdown_requested` when the process receives SIGINT or SIGTERM. A command
that runs a long loop passes the event to the code doing the work (for example
``process_items(..., stop_event=shutdown_requested)``), which checks it between
units of work and stops cleanly.

This is the project's one deliberate piece of global state: a signal is delivered
to the whole process, so the flag that records it is process-wide too. Core code
never imports it; it receives the event as a parameter, which keeps it testable.
"""

from __future__ import annotations

import threading

__all__ = ["shutdown_requested"]

shutdown_requested = threading.Event()
"""Set once SIGINT or SIGTERM was received; never cleared."""
