"""Main Signal Analyzer layout frame.

``AnalyzerFrame`` is the top-level content widget for the signal analyzer.
It wires together the three sub-frames into a two-column layout:

    ┌─────────────────────┬──────────────────────────────────────────────┐
    │  SignalParameters   │  PlotFrame (tabs: Time / Spectrum / Phase)   │
    │  Frame              │                                              │
    │                     ├──────────────────────────────────────────────┤
    │  [Run] [Reset]      │  ResultsTableFrame (Time / Freq tabs)        │
    └─────────────────────┴──────────────────────────────────────────────┘

Run is executed in a background ``threading.Thread`` so the UI remains
responsive.  A ``queue.Queue`` is used to pass results back to the main
thread; ``tk.after()`` polls the queue at 100 ms intervals.
"""

from __future__ import annotations

import logging
import queue
import threading
import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox
from typing import Any, Literal

import ttkbootstrap as tb
from ttkbootstrap.constants import BOTH, LEFT, YES, X  # BOTH, BOTTOM, LEFT, RIGHT, TOP, X, YES

from scaldys_template.core.signal_engine import (
    FFTResult,
    SignalData,
    SignalMetrics,
    compute_fft,
    compute_metrics,
    generate_signal,
)
from scaldys_template.core.signal_model import SignalParameters
from scaldys_template.tk.ui.analyzer.plot_frame import PlotFrame
from scaldys_template.tk.ui.analyzer.results_table_frame import ResultsTableFrame
from scaldys_template.tk.ui.analyzer.signal_parameters_frame import SignalParametersFrame

__all__ = ["AnalyzerFrame"]

logger = logging.getLogger(__name__)

# Result queue item types
_ResultOk = tuple[Literal["ok"], SignalData, FFTResult, SignalMetrics, SignalParameters]
_ResultErr = tuple[Literal["error"], str]


class AnalyzerFrame(tb.Frame):
    """Top-level signal analyzer content frame.

    Parameters
    ----------
    master:
        Parent widget (typically the ``Application`` window content area).
    on_params_changed:
        Optional callback invoked whenever the active ``SignalParameters``
        change — either because the user edited a widget or clicked "Reset to
        defaults".  The argument is the new (valid) parameter set.
    **kwargs:
        Passed to ``tb.Frame``.
    """

    def __init__(
        self,
        master: tk.Misc,
        on_params_changed: Callable[[SignalParameters], None] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(master, **kwargs)
        self._on_params_changed = on_params_changed
        self._result_queue: queue.Queue[_ResultOk | _ResultErr] = queue.Queue()
        self._is_running = False
        self._last_params: SignalParameters | None = None
        self._build()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self) -> None:
        # ── Left column: parameters + action buttons ──────────────────
        left = tb.Frame(self, padding=(6, 6, 3, 6))
        left.pack(side=LEFT, fill="y")

        self._params_frame = SignalParametersFrame(left, on_change=self._handle_params_changed)
        self._params_frame.pack(fill=X)
        # Populate defaults
        self._params_frame.set_parameters(SignalParameters())

        self._build_action_buttons(left)

        # Vertical separator
        tb.Separator(self, orient="vertical").pack(side=LEFT, fill="y", padx=2)

        # ── Right column: plots (top) + table (bottom) ─────────────────
        right = tb.Frame(self, padding=(3, 6, 6, 6))
        right.pack(side=LEFT, fill=BOTH, expand=YES)

        # PanedWindow so the user can resize vertically
        paned = tk.PanedWindow(right, orient="vertical", sashrelief="raised", sashwidth=5)
        paned.pack(fill=BOTH, expand=YES)

        self._plot_frame = PlotFrame(paned)
        self._table_frame = ResultsTableFrame(paned)

        paned.add(self._plot_frame, stretch="always")
        paned.add(self._table_frame, stretch="always")

        # Give ~60 % of vertical space to plots on first render
        self._init_paned_sash(paned)

    def _init_paned_sash(self, paned: tk.PanedWindow) -> None:
        """Wait for the paned window to be mapped and sized before placing the sash.

        This prevents the sash from being stuck at (0, 0) if called before the
        window manager has finished the initial layout.
        """
        height = paned.winfo_height()
        if height <= 1:
            # Not yet mapped or sized, try again shortly.
            self.after(50, lambda: self._init_paned_sash(paned))
        else:
            # Set sash to 60% of height.
            paned.sash_place(0, 0, int(height * 0.6) or 360)

    def _build_action_buttons(self, parent: tb.Frame) -> None:
        btn_frame = tb.Frame(parent, padding=(0, 8, 0, 0))
        btn_frame.pack(fill=X)

        self._run_btn = tb.Button(
            btn_frame,
            text="▶  Run",
            bootstyle="success",
            command=self._on_run,
        )
        self._run_btn.pack(fill=X, pady=(0, 4))

        self._progress = tb.Progressbar(
            btn_frame, mode="indeterminate", bootstyle="success-striped"
        )
        self._progress.pack(fill=X, pady=(0, 6))

        tb.Separator(btn_frame).pack(fill=X, pady=6)

        reset_btn = tb.Button(
            btn_frame,
            text="Reset to defaults",
            bootstyle="warning-outline",
            command=self._on_reset,
        )
        reset_btn.pack(fill=X)

    # ------------------------------------------------------------------
    # Action handlers
    # ------------------------------------------------------------------

    def _on_run(self) -> None:
        if self._is_running:
            return

        params = self._params_frame.get_parameters()
        if params is None:
            return  # validation failed — error already shown in params frame

        self._last_params = params
        self._is_running = True
        self._run_btn.configure(state="disabled")
        self._progress.start(10)
        logger.info("Analysis started", extra={"signal_type": params.signal_type})

        def _worker() -> None:
            try:
                sd = generate_signal(params)
                fft = compute_fft(sd, params)
                mtr = compute_metrics(sd, fft)
                self._result_queue.put(("ok", sd, fft, mtr, params))
            except Exception as exc:  # noqa: BLE001 — worker thread: report any failure to the UI
                self._result_queue.put(("error", str(exc)))

        threading.Thread(target=_worker, daemon=True, name="signal-engine").start()
        self.after(100, self._poll_result)

    def _poll_result(self) -> None:
        try:
            item = self._result_queue.get_nowait()
        except queue.Empty:
            self.after(100, self._poll_result)
            return

        self._progress.stop()
        self._is_running = False
        self._run_btn.configure(state="normal")

        if item[0] == "ok":
            _, sd, fft, mtr, params = item
            self._table_frame.update_results(sd, fft, mtr)
            self._plot_frame.update_plots(sd, fft, params)
            logger.info("Analysis complete")
        else:
            msg = item[1]
            logger.error("Analysis failed: %s", msg)
            messagebox.showerror("Analysis Error", msg)

    def _on_reset(self) -> None:
        params = SignalParameters()
        self._params_frame.set_parameters(params)
        self._table_frame.clear()
        self._plot_frame.clear()
        if self._on_params_changed:
            self._on_params_changed(params)

    def get_parameters(self) -> SignalParameters | None:
        """Return the current parameters from the UI, or ``None`` if validation fails."""
        return self._params_frame.get_parameters()

    def set_parameters(self, params: SignalParameters) -> None:
        """
        Update the UI with new signal parameters.

        Parameters
        ----------
        params : SignalParameters
            The parameters to show.
        """
        self._params_frame.set_parameters(params)

    def _handle_params_changed(self, params: SignalParameters | None) -> None:
        """Receive change notifications from ``SignalParametersFrame`` and forward upward."""
        if params is not None and self._on_params_changed:
            self._on_params_changed(params)
