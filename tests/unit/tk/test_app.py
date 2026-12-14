"""Tests for the Tkinter application window (`scaldys_template.tk.app`): state and toolbar."""

import json
from collections.abc import Generator
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Skip these tests if ttkbootstrap or tkinter is not available (e.g. headless CI without Xvfb)
pytest.importorskip("ttkbootstrap")
pytest.importorskip("tkinter")

import tkinter

try:
    root = tkinter.Tk()
    root.destroy()
except (tkinter.TclError, RuntimeError):
    pytest.skip("Tkinter display not available", allow_module_level=True)

from scaldys_template.common.app_location import AppLocation
from scaldys_template.tk.app import Application
from scaldys_template.tk.styles import Styles

pytestmark = pytest.mark.unit


@pytest.mark.svg
class TestApplicationState:
    @pytest.fixture
    def app(
        self, isolated_app_location: dict[int, Path], monkeypatch: pytest.MonkeyPatch
    ) -> Generator[Application]:
        # We also want to avoid any potential issues with DPI awareness in test environment
        with patch("scaldys_template.tk.app.set_dpi_awareness"):
            app = Application()
            yield app
            app.destroy()

    def test_sidebar_and_view_switching(self, app: Application) -> None:
        """
        Verify the sidebar state, button selection logic, and view switching.

        Consolidated into a single test to avoid global state issues with multiple
        Tkinter/ttkbootstrap windows in the same process.
        """
        # 1. Initial State
        assert app.sidebar._has_labels is True, "Sidebar should start with labels shown"
        assert app.sidebar._active_button == app.sidebar._analyzer_btn, (
            "Analyzer should be selected by default"
        )
        assert app.sidebar._analyzer_btn.cget("style") == Styles.BARS_BUTTON_SELECTED_LEFT_TEXT, (
            "Analyzer button should have selected style"
        )
        assert "Analyzer" in app.sidebar._analyzer_btn.cget("text"), (
            "Analyzer button should have text"
        )

        # 2. Switch to UI Examples
        app.show_ui_examples_frame()
        assert app.sidebar._active_button == app.sidebar._ui_examples_btn, (
            "UI Examples should be selected"
        )
        assert app.sidebar._ui_examples_btn.cget("style") == Styles.BARS_BUTTON_SELECTED_LEFT_TEXT
        assert app.sidebar._analyzer_btn.cget("style") == Styles.BARS_BUTTON_LEFT_TEXT, (
            "Analyzer button should be unselected"
        )
        assert app.toolbar.winfo_manager() == "", "Toolbar should be hidden in UI Examples"

        # 3. Switch to Navigation
        app.show_navigation_frame()
        assert app.sidebar._active_button == app.sidebar._navigation_btn, (
            "Navigation should be selected"
        )
        assert app.sidebar._navigation_btn.cget("style") == Styles.BARS_BUTTON_SELECTED_LEFT_TEXT
        assert app.sidebar._ui_examples_btn.cget("style") == Styles.BARS_BUTTON_LEFT_TEXT
        assert app.toolbar.winfo_manager() == "", "Toolbar should be hidden in Navigation"

        # 4. Toggle Labels (Hide)
        app.sidebar._toggle_labels()
        assert app.sidebar._has_labels is False
        assert app.sidebar._navigation_btn.cget("text") == "", (
            "Button text should be empty when hidden"
        )
        assert app.sidebar._navigation_btn.cget("style") == Styles.BARS_BUTTON_SELECTED_LEFT_TEXT, (
            "Style should be preserved when labels are hidden"
        )

        # 5. Toggle Labels (Show)
        app.sidebar._toggle_labels()
        assert app.sidebar._has_labels is True
        assert "Navigation" in app.sidebar._navigation_btn.cget("text"), (
            "Button text should be restored"
        )
        assert app.sidebar._navigation_btn.cget("style") == Styles.BARS_BUTTON_SELECTED_LEFT_TEXT


@pytest.mark.svg
class TestToolBar:
    @pytest.fixture
    def app(
        self, isolated_app_location: dict[int, Path], monkeypatch: pytest.MonkeyPatch
    ) -> Generator[Application]:
        with patch("scaldys_template.tk.app.set_dpi_awareness"):
            app = Application()
            yield app
            app.destroy()

    def test_toolbar_functionality(self, app: Application) -> None:
        """Verify the toolbar buttons, visibility when switching frames, and wiring."""
        # --- 1. Context Switching ---

        # Initial State (Analyzer)
        assert app.toolbar.winfo_manager() == "pack", "Toolbar should be packed by default"
        assert app.toolbar._open_btn.winfo_manager() == "pack"
        assert app.toolbar._save_btn.winfo_manager() == "pack"
        assert app.toolbar._run_btn.winfo_manager() == "pack"
        assert app.toolbar._defaults_btn.winfo_manager() == "pack"
        assert app.toolbar._sep.winfo_manager() == "pack"
        assert app.toolbar._apply_btn.winfo_manager() == "", (
            "Apply button should be hidden in analyzer"
        )
        assert app.toolbar._apply_sep.winfo_manager() == "", (
            "Apply separator should be hidden in analyzer"
        )

        assert str(app.toolbar._open_btn.cget("state")) == "normal"
        assert str(app.toolbar._run_btn.cget("state")) == "normal"

        # Switch to Editor
        app.show_editor_frame()
        assert app.toolbar.winfo_manager() == "pack", "Toolbar should still be packed in editor"
        assert app.toolbar._open_btn.winfo_manager() == "pack"
        assert app.toolbar._save_btn.winfo_manager() == "pack"

        # Analyzer group should be hidden (not packed)
        assert app.toolbar._run_btn.winfo_manager() == "", "Run button should be hidden in editor"
        assert app.toolbar._defaults_btn.winfo_manager() == "", (
            "Defaults button should be hidden in editor"
        )
        assert app.toolbar._sep.winfo_manager() == "", "Separator should be hidden in editor"

        # Apply group should be shown
        assert app.toolbar._apply_btn.winfo_manager() == "pack", (
            "Apply button should be shown in editor"
        )
        assert app.toolbar._apply_sep.winfo_manager() == "pack", (
            "Apply separator should be shown in editor"
        )

        assert str(app.toolbar._open_btn.cget("state")) == "normal"

        # Switch to UI Examples
        app.show_ui_examples_frame()
        assert app.toolbar.winfo_manager() == "", "Toolbar should be hidden in UI Examples"

        # Switch back to Analyzer
        app.show_analyzer_frame()
        assert app.toolbar.winfo_manager() == "pack", "Toolbar should be re-packed in analyzer"
        assert app.toolbar._run_btn.winfo_manager() == "pack", (
            "Run button should be re-packed in analyzer"
        )
        assert str(app.toolbar._run_btn.cget("state")) == "normal"

        # --- 2. Button Wiring ---

        # Mock the target methods
        app.app_open_file = MagicMock()
        app.app_save_file = MagicMock()
        app.analyzer_frame._on_run = MagicMock()
        app.analyzer_frame._on_reset = MagicMock()
        app.editor_frame._handle_apply = MagicMock()

        # Trigger button commands
        app.toolbar._open_btn.invoke()
        app.app_open_file.assert_called_once()

        app.toolbar._save_btn.invoke()
        app.app_save_file.assert_called_once()

        app.toolbar._run_btn.invoke()
        app.analyzer_frame._on_run.assert_called_once()

        app.toolbar._defaults_btn.invoke()
        app.analyzer_frame._on_reset.assert_called_once()

        app.toolbar._apply_btn.invoke()
        app.editor_frame._handle_apply.assert_called_once()


@pytest.mark.svg
class TestDataDirectory:
    @pytest.fixture
    def app(self, isolated_app_location: dict[int, Path]) -> Generator[Application]:
        with patch("scaldys_template.tk.app.set_dpi_awareness"):
            app = Application()
            yield app
            app.destroy()

    def test_data_directory_comes_from_app_location(
        self, app: Application, isolated_app_location: dict[int, Path]
    ) -> None:
        """The GUI uses the same data directory as the rest of the application."""
        assert app.user_data_dir == isolated_app_location[AppLocation.AppDataDir]

    def test_recent_files_are_stored_in_the_data_directory(
        self, app: Application, isolated_app_location: dict[int, Path]
    ) -> None:
        params_file = isolated_app_location[AppLocation.AppDataDir] / "params.json"

        app.add_recent_file(params_file)

        stored = isolated_app_location[AppLocation.AppDataDir] / "recent_files.json"
        assert json.loads(stored.read_text(encoding="utf-8")) == [str(params_file)]
