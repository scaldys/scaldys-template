"""
PyInstaller hooks of scaldys_template, shipped in its wheel.

PyInstaller finds them through the ``pyinstaller40`` entry point ``hook-dirs`` of the
distribution (``pyproject.toml``), wherever the package is installed: the build of the
application needs no ``--additional-hooks-dir``, and an application that freezes this
package as a library needs no hook of its own for it.

The hooks are in ``hooks/``, a folder that is not a Python package (no
``__init__.py``, package data of the wheel): ``collect_submodules("scaldys_template")``
does not list them, so they never become hidden imports of a frozen application. The
hooks of third-party packages the application needs (``tksvg``, ``ttkbootstrap``) are
there too.
"""

from __future__ import annotations

from pathlib import Path


def get_hook_dirs() -> list[str]:
    """
    Return the directories of the PyInstaller hooks of scaldys_template.

    Returns
    -------
    list of str
        The folder ``hooks`` next to this module, which holds
        ``hook-scaldys_template.py``.
    """
    return [str(Path(__file__).resolve().parent / "hooks")]
