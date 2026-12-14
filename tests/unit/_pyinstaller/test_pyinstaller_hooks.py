"""The PyInstaller hooks are in the package (``pyinstaller40`` entry point)."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from scaldys_template._pyinstaller import get_hook_dirs

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[3]
HOOKS = ROOT / "src" / "scaldys_template" / "_pyinstaller" / "hooks"


def test_get_hook_dirs_returns_the_hooks_folder() -> None:
    assert [Path(d) for d in get_hook_dirs()] == [HOOKS]
    assert (HOOKS / "hook-scaldys_template.py").is_file()


def test_hooks_folder_is_not_a_package() -> None:
    # A package would make collect_submodules turn every hook into a hidden import.
    assert not (HOOKS / "__init__.py").exists()


def test_pyproject_declares_the_hook_dir_and_ships_the_hooks() -> None:
    with (ROOT / "pyproject.toml").open("rb") as f:
        pyproject = tomllib.load(f)
    hook_dirs = pyproject["project"]["entry-points"]["pyinstaller40"]["hook-dirs"]
    assert hook_dirs == "scaldys_template._pyinstaller:get_hook_dirs"
    package_data = pyproject["tool"]["setuptools"]["package-data"]["scaldys_template"]
    assert "_pyinstaller/hooks/*.py" in package_data


def test_no_hook_is_left_in_packaging() -> None:
    assert list((ROOT / "packaging" / "hooks").glob("*.py")) == []
