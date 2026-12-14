"""
Root-level pytest configuration and shared fixtures.

Fixtures defined here are available to *all* tests (unit, integration, e2e).
Keep this file lean: only put fixtures here that are genuinely needed across
multiple test directories.  Directory-specific fixtures belong in the
corresponding subdirectory's conftest.py.

Fixture scopes used in this project
-------------------------------------
function (default) — new instance per test; safest, use unless cost is high.
module              — one instance shared within a single test file.
session             — one instance for the entire test run; use for expensive
                      setup (e.g. a real DB connection, a compiled binary).

Pytest marks
------------
The marks are declared in ``[tool.pytest.ini_options]`` of ``pyproject.toml``.
Every test module sets ``pytestmark = pytest.mark.unit`` (or ``integration``).
Run selectively with:
    pytest -m unit            # fast unit tests only
    pytest -m integration     # integration tests only
    pytest -m "not slow"      # everything except slow tests
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from scaldys_template.common.app_location import AppLocation
from scaldys_template.common.shutdown import shutdown_requested

_SVG_SUPPORT_CACHE: bool | None = None


def has_svg_support() -> bool:
    """Check if the environment supports SVG images (tksvg or Tk 8.7+)."""
    global _SVG_SUPPORT_CACHE
    if _SVG_SUPPORT_CACHE is not None:
        return _SVG_SUPPORT_CACHE

    try:
        # Optional and Windows-only: not installed on Linux/macOS.
        import tksvg  # pyright: ignore[reportMissingImports]

        if tksvg is not None:
            _SVG_SUPPORT_CACHE = True
            return True
    except ImportError:
        pass

    # No tksvg. Check for native Tk 8.7+ SVG support
    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()
        # Try to create a small dummy SVG image
        dummy_svg = (
            '<svg width="1" height="1" xmlns="http://www.w3.org/2000/svg">'
            '<rect width="1" height="1" fill="black"/></svg>'
        )
        tkinter.PhotoImage(master=root, data=dummy_svg, format="svg")
        root.destroy()
        _SVG_SUPPORT_CACHE = True
        return True
    except (tkinter.TclError, RuntimeError, ImportError):
        _SVG_SUPPORT_CACHE = False
        return False


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Skip tests marked with 'svg' if SVG support is missing."""
    if any(mark.name == "svg" for mark in item.iter_markers()) and not has_svg_support():
        pytest.skip("SVG support (tksvg or Tk 8.7+) is not available")


# ---------------------------------------------------------------------------
# Shutdown flag
# ---------------------------------------------------------------------------


@pytest.fixture
def clear_shutdown_flag() -> Iterator[None]:
    """Clear the process-wide shutdown flag before and after a test that sets it."""
    shutdown_requested.clear()
    yield
    shutdown_requested.clear()


# ---------------------------------------------------------------------------
# Keystone fixture: isolated_app_location
# ---------------------------------------------------------------------------


@pytest.fixture
def isolated_app_location(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[int, Path]:
    r"""
    Redirect all AppLocation paths to temporary directories for one test.

    WHY this fixture exists
    -----------------------
    `AppLocation.get_directory` returns OS-specific paths (e.g.
    %LOCALAPPDATA%\\Scaldys\\Scaldys on Windows).  Without redirection,
    tests that instantiate AppSettings, call setup_logging, or run CLI commands
    would write real files to the developer's or CI machine's app-data folder.
    This fixture ensures every test is hermetic: all file I/O goes to a
    per-test tmp directory that pytest cleans up automatically.

    Usage
    -----
        def test_something(isolated_app_location):
            # AppLocation now returns tmp paths for this test only.
            settings = AppSettings()   # reads/writes to tmp dir
            setup_logging("info")      # log file goes to tmp dir

    Returns
    -------
    dict mapping AppLocation constants → Path
        {AppLocation.AppDir: <tmp>/app,
         AppLocation.AppDataDir: <tmp>/app_data,
         AppLocation.LogDir: <tmp>/logs}
    """
    dirs: dict[int, Path] = {
        AppLocation.AppDir: tmp_path / "app",
        AppLocation.AppDataDir: tmp_path / "app_data",
        AppLocation.LogDir: tmp_path / "logs",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    def _mock_get_directory(dir_type: int) -> Path:
        if dir_type not in dirs:
            raise ValueError(f"Unknown directory type: {dir_type}")
        return dirs[dir_type]

    monkeypatch.setattr(AppLocation, "get_directory", staticmethod(_mock_get_directory))
    return dirs
