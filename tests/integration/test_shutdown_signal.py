"""
Ctrl+C during ``process``, end to end through the CLI.

The application's signal handler is installed as ``__main__`` installs it. The stubbed item
operation raises SIGINT in the main thread at a fixed point (Python runs the handler at the
next bytecode), so the tests do not depend on timing.
"""

from __future__ import annotations

import gc
import signal
from collections.abc import Iterator

import pytest
from typer.testing import CliRunner

from scaldys_template.cli.cli import app
from scaldys_template.common.shutdown import handle_signal
from scaldys_template.core import async_processor
from scaldys_template.core.async_processor import ProcessingResult

pytestmark = pytest.mark.integration

runner = CliRunner()


@pytest.fixture
def sigint_handler(clear_shutdown_flag: None) -> Iterator[None]:
    """Install the application's SIGINT handler for one test."""
    previous = signal.signal(signal.SIGINT, handle_signal)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, previous)


def _items_raising_sigint_at(monkeypatch: pytest.MonkeyPatch, item_ids: set[int]) -> None:
    """Replace the simulated I/O: every item succeeds at once; SIGINT on *item_ids*."""

    async def _item(item_id: int, timeout_per_item: float) -> ProcessingResult:
        if item_id in item_ids:
            signal.raise_signal(signal.SIGINT)
        return ProcessingResult(item_id=item_id, value=float(item_id), elapsed_ms=1.0)

    monkeypatch.setattr(async_processor, "_process_item", _item)


def test_first_ctrl_c_stops_after_the_running_batch(
    isolated_app_location, sigint_handler, monkeypatch
) -> None:
    _items_raising_sigint_at(monkeypatch, {1})

    result = runner.invoke(app, ["process", "--num-tasks", "60"])

    assert result.exit_code == 130, result.output
    assert "Stopped on request after 20 of 60 items" in result.output
    assert "20/60" in result.output


# Aborting mid-batch leaves item coroutines that never started; Python warns when it collects
# them. Collect them inside this test, so the warning is filtered here and does not surface in
# a later test.
@pytest.mark.filterwarnings("ignore:coroutine .* was never awaited:RuntimeWarning")
def test_second_ctrl_c_aborts(isolated_app_location, sigint_handler, monkeypatch) -> None:
    _items_raising_sigint_at(monkeypatch, {1, 2})

    result = runner.invoke(app, ["process", "--num-tasks", "60"])
    gc.collect()

    assert result.exit_code == 130, result.output
    assert "Stopped on request after 0 of 60 items" in result.output
