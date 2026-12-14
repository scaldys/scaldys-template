"""Tests for the CLI root module (`scaldys_template.cli.cli`)."""

from __future__ import annotations

import subprocess
import sys

import pytest

pytestmark = pytest.mark.unit


def test_importing_the_cli_does_not_import_numpy():
    """Start-up stays fast: heavy libraries load only inside the commands that use them."""
    code = "import sys, scaldys_template.cli.cli; print('numpy' in sys.modules)"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == "False"
