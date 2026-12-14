"""Tests for the Windows GUI helpers (`scaldys_template.tk.utils`)."""

from unittest.mock import MagicMock, patch

import pytest

# Skip these tests if tkinter is not available (e.g. headless CI)
pytest.importorskip("tkinter")

from scaldys_template.tk import utils

pytestmark = pytest.mark.unit


def _mock_windll() -> MagicMock:
    windll = MagicMock()
    windll.user32.GetParent.return_value = 100
    return windll


class TestSetDpiAwareness:
    def test_graceful_when_the_windows_api_is_unavailable(self) -> None:
        windll = _mock_windll()
        windll.shcore.SetProcessDpiAwareness.side_effect = OSError
        with (
            patch.object(utils.sys, "platform", "win32"),
            patch("scaldys_template.tk.utils.ct.windll", windll, create=True),
        ):
            utils.set_dpi_awareness()

    def test_does_nothing_on_other_platforms(self) -> None:
        windll = _mock_windll()
        with (
            patch.object(utils.sys, "platform", "linux"),
            patch("scaldys_template.tk.utils.ct.windll", windll, create=True),
        ):
            utils.set_dpi_awareness()
        windll.shcore.SetProcessDpiAwareness.assert_not_called()


class TestDarkTitleBar:
    def test_calls_the_windows_api(self) -> None:
        window = MagicMock()
        window.winfo_id.return_value = 42
        windll = _mock_windll()
        with (
            patch.object(utils.sys, "platform", "win32"),
            patch("scaldys_template.tk.utils.ct.windll", windll, create=True),
        ):
            utils.dark_title_bar(window)

        window.update.assert_called_once()
        windll.user32.GetParent.assert_called_once_with(42)
        windll.dwmapi.DwmSetWindowAttribute.assert_called_once()

    def test_does_nothing_on_other_platforms(self) -> None:
        window = MagicMock()
        with patch.object(utils.sys, "platform", "linux"):
            utils.dark_title_bar(window)
        window.update.assert_not_called()
