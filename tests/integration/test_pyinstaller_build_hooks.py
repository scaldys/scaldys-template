"""PyInstaller finds the hooks of the package, and its wheel carries them."""

from __future__ import annotations

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HOOKS = ROOT / "src" / "scaldys_template" / "_pyinstaller" / "hooks"


@pytest.mark.integration
def test_pyinstaller_finds_the_hooks() -> None:
    pytest.importorskip("PyInstaller")
    # Wrapped by PyInstaller's isolated.decorate, which pyright cannot see through.
    from PyInstaller.building.build_main import (
        discover_hook_directories,  # pyright: ignore[reportAttributeAccessIssue]
    )

    found = {Path(d) for d, _priority in discover_hook_directories()}
    assert HOOKS in found


@pytest.mark.integration
@pytest.mark.slow
def test_wheel_carries_the_hooks(tmp_path: Path) -> None:
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    build = subprocess.run(
        [uv, "build", "--wheel", "--offline", "-q", "-o", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if build.returncode != 0:
        pytest.skip(f"the wheel cannot be built offline: {build.stderr.strip()[-200:]}")
    (wheel,) = tmp_path.glob("*.whl")
    names = set(zipfile.ZipFile(wheel).namelist())
    for hook in ("hook-scaldys_template.py", "hook-tksvg.py", "hook-ttkbootstrap.py"):
        assert f"scaldys_template/_pyinstaller/hooks/{hook}" in names
