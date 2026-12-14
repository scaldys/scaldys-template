"""
Redirected output in a legacy encoding, through the real entry point.

On Windows, Python encodes redirected stdout with the ANSI code page (cp1252), strictly, and
cp1252 has no ``→``. ``PYTHONIOENCODING=cp1252`` reproduces that on every platform.
``CliRunner`` replaces the streams, so the test starts ``scaldys_template.__main__`` in a
child process.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

# Runs in the child: point AppLocation at the test's directories (as the
# isolated_app_location fixture does in-process), so the run reads no settings of the
# developer and writes no log outside tmp_path; then start the real entry point.
_CHILD = """
import runpy, sys
from pathlib import Path
from scaldys_template.common.app_location import AppLocation

root = Path(sys.argv.pop(1))
dirs = {
    AppLocation.AppDir: root / "app",
    AppLocation.AppDataDir: root / "app_data",
    AppLocation.LogDir: root / "logs",
}
for d in dirs.values():
    d.mkdir(parents=True, exist_ok=True)
AppLocation.get_directory = staticmethod(dirs.__getitem__)
runpy.run_module("scaldys_template", run_name="__main__", alter_sys=True)
"""


def test_analyze_output_redirected_in_cp1252(tmp_path: Path) -> None:
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "NO_COLOR": "1"}
    for name in ("PYTHONUTF8", "FORCE_COLOR", "TTY_COMPATIBLE"):
        env.pop(name, None)
    out = tmp_path / "out"

    result = subprocess.run(
        [sys.executable, "-c", _CHILD, str(tmp_path / "location"), "analyze"]
        + ["--output", str(out), "--no-plots"],
        capture_output=True,
        env=env,
        timeout=120,
        check=False,
    )

    assert result.returncode == 0, result.stderr.decode("cp1252", errors="replace")
    stdout = result.stdout.decode("cp1252")
    # A character cp1252 lacks (→) is replaced; one it has (—) is kept.
    assert "Time domain  ? " in stdout
    assert "No parameters file specified — using built-in defaults." in stdout
    assert (out / "metrics.csv").exists()
    assert list((tmp_path / "location" / "logs").iterdir()), "the log went elsewhere"
