"""Tests for the package root (``scaldys_template/__init__.py``)."""

from __future__ import annotations

import subprocess
import sys

import pytest

import scaldys_template

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("module", ["scaldys_template", "scaldys_template.core.signal_model"])
def test_importing_the_package_does_not_load_the_cli(module: str) -> None:
    """The package root imports no CLI code, so core and GUI imports stay light."""
    code = (
        f"import sys, {module}; "
        "print(sorted(m for m in ('scaldys_template.cli', 'typer', 'rich') if m in sys.modules))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, timeout=60
    )
    assert result.stdout.strip() == "[]"


def test_public_api() -> None:
    assert sorted(scaldys_template.__all__) == ["AppLocation", "setup_logging"]
    for name in scaldys_template.__all__:
        assert hasattr(scaldys_template, name)
