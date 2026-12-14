"""Tests for the package root (``scaldys_template/__init__.py``)."""

from __future__ import annotations

import subprocess
import sys

import pytest

import scaldys_template

pytestmark = pytest.mark.unit


def _modules_loaded_by(module: str) -> list[str]:
    """Import *module* in a fresh interpreter; return the project modules and CLI libraries."""
    code = (
        f"import sys, {module}; "
        "print('\\n'.join(sorted(m for m in sys.modules "
        "if m.startswith('scaldys_template') or m in ('typer', 'rich'))))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, timeout=60
    )
    return result.stdout.split()


def test_package_root_imports_only_common_and_about() -> None:
    """The dependency rule of the package root: ``common/`` and ``__about__`` only."""
    allowed = ("scaldys_template.common", "scaldys_template.__about__")
    loaded = _modules_loaded_by("scaldys_template")

    outside = [
        m
        for m in loaded
        if m != "scaldys_template" and not any(m == a or m.startswith(a + ".") for a in allowed)
    ]
    assert outside == []


def test_importing_core_does_not_load_the_cli() -> None:
    """Every submodule import runs the package root first; core imports stay light."""
    loaded = _modules_loaded_by("scaldys_template.core.signal_model")

    cli = "scaldys_template.cli"
    assert [
        m for m in loaded if m == cli or m.startswith(cli + ".") or m in ("typer", "rich")
    ] == []


def test_public_api() -> None:
    assert sorted(scaldys_template.__all__) == ["AppLocation", "setup_logging"]
    for name in scaldys_template.__all__:
        assert hasattr(scaldys_template, name)
