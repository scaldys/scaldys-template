"""Unit tests for ``scaldys_template.common.shutdown`` (the SIGINT/SIGTERM handling)."""

from __future__ import annotations

import signal

import pytest

from scaldys_template.common.shutdown import (
    cooperative_shutdown,
    handle_signal,
    shutdown_requested,
)

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def _clear(clear_shutdown_flag: None) -> None:
    """Every test here sets the process-wide flag; clear it around each one."""


class TestHandleSignal:
    def test_outside_cooperative_work_interrupts_at_once(self) -> None:
        with pytest.raises(KeyboardInterrupt):
            handle_signal(signal.SIGINT, None)

        assert shutdown_requested.is_set()

    def test_first_signal_during_cooperative_work_only_requests_a_stop(self) -> None:
        with cooperative_shutdown() as stop_event:
            handle_signal(signal.SIGINT, None)

            assert stop_event.is_set()

    def test_second_signal_during_cooperative_work_interrupts(self) -> None:
        with cooperative_shutdown():
            handle_signal(signal.SIGINT, None)

            with pytest.raises(KeyboardInterrupt):
                handle_signal(signal.SIGINT, None)

    def test_after_cooperative_work_signals_interrupt_again(self) -> None:
        with cooperative_shutdown():
            pass

        with pytest.raises(KeyboardInterrupt):
            handle_signal(signal.SIGINT, None)

    def test_first_signal_writes_a_notice_to_stderr(self, capfd) -> None:
        with cooperative_shutdown():
            handle_signal(signal.SIGINT, None)

        assert "Press Ctrl+C again to abort" in capfd.readouterr().err

    def test_sigterm_notice_does_not_mention_ctrl_c(self, capfd) -> None:
        with cooperative_shutdown():
            handle_signal(signal.SIGTERM, None)

        err = capfd.readouterr().err
        assert "Stop requested" in err
        assert "Ctrl+C" not in err

    def test_cooperative_block_yields_the_process_wide_event(self) -> None:
        with cooperative_shutdown() as stop_event:
            assert stop_event is shutdown_requested
