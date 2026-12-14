"""Windows-specific GUI utilities.

All public functions return immediately on other platforms, so the module is safe to
import anywhere.  The ``sys.platform`` checks also let type checkers skip the
Windows-only ``ctypes.windll`` calls on other platforms.
"""

import ctypes as ct
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import tkinter as tk


def set_dpi_awareness() -> None:
    """Enable per-monitor DPI awareness on Windows 10+.

    Call once before creating any Tkinter windows.  Has no effect on
    other platforms.
    """
    if sys.platform != "win32":
        return
    try:
        ct.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass  # Windows before 8.1 has no shcore: keep the system DPI setting


def dark_title_bar(window: "tk.Tk | tk.Toplevel") -> None:
    """Apply a dark title bar on Windows 11+.

    The window must already be visible; call after ``window.update()``.
    Has no effect on other platforms.

    Parameters
    ----------
    window : tk.Tk or tk.Toplevel
        The window whose title bar becomes dark.

    References
    ----------
    https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwmwindowattribute
    """
    if sys.platform != "win32":
        return
    try:
        window.update()
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        set_window_attribute = ct.windll.dwmapi.DwmSetWindowAttribute
        hwnd = ct.windll.user32.GetParent(window.winfo_id())
        value = ct.c_int(2)
        set_window_attribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ct.byref(value), ct.sizeof(value))
    except (AttributeError, OSError):
        pass  # Windows before 11 has no dark title bar: keep the default one
