.. _project_layout:

**************
Project Layout
**************

This page describes every directory and file in the template and explains
what it is for.

.. contents:: On this page
   :local:
   :depth: 2


Repository root
===============

.. code-block:: text

    scaldys-template/
    ├── .github/workflows/      # CI/CD GitHub Actions workflows (ci.yml, docs.yml, release.yml)
    ├── .gitlab/ci/             # CI/CD GitLab workflow definitions (code_quality.yml, test.yml, release.yml, pages.yml)
    ├── .junie/                 # Junie AI assistant memory (not tracked in output)
    ├── docs/
    │   ├── developer_guide/    # This documentation (Sphinx)
    │   └── user_guide/         # User-facing documentation (Sphinx)
    ├── examples/               # Usage examples (Markdown)
    ├── licenses/               # Third-party dependency licence files
    ├── packaging/              # Packaging scripts and Windows installer files
    │   ├── build_it.bat        # Convenience Windows build script
    │   └── windows/            # Inno Setup scripts for the Windows installer
    ├── src/                    # All Python source code
    ├── tests/                  # Pytest test suite
    ├── .gitignore
    ├── .gitlab-ci.yml          # CI/CD GitLab configuration (includes .gitlab/ci/*.yml)
    ├── .python-version         # Python version constraint (>=3.13,<3.14)
    ├── scaldys-project.toml    # scaldys-project pipeline configuration
    ├── pyproject.toml          # Project metadata, dependencies, tool config
    └── README.md               # Project overview and quick-start


Source tree (``src/``)
======================

.. code-block:: text

    src/
    ├── scaldys_template.py          # Convenience alias: `python src/scaldys_template.py`
    └── scaldys_template/
        ├── __about__.py        # APP_NAME, PACKAGE_NAME, ORGANIZATION_NAME, VERSION
        ├── __init__.py         # Re-exports: from scaldys_template.cli import *; from scaldys_template.common import *
        ├── __main__.py         # Application lifecycle entry point
        ├── py.typed            # PEP 561 marker — package ships inline types
        ├── _pyinstaller/       # PyInstaller hooks, shipped in the wheel (see below)
        │   ├── __init__.py     # get_hook_dirs(): entry point pyinstaller40 hook-dirs
        │   └── hooks/          # A folder, not a package
        │       ├── hook-scaldys_template.py
        │       ├── hook-tksvg.py
        │       └── hook-ttkbootstrap.py
        ├── cli/
        │   ├── __init__.py
        │   ├── cli.py          # Typer app, HeaderGroup, app callback (setup_logging)
        │   ├── settings.py     # AppSettings — INI persistence + Pydantic validation
        │   └── commands/
        │       ├── __init__.py
        │       ├── arg_types.py        # Shared Annotated type aliases
        │       ├── cmd_export.py       # export command
        │       ├── cmd_process.py      # process command (async pipeline demo)
        │       └── cmd_settings.py     # settings sub-app
        ├── common/
        │   ├── __init__.py
        │   ├── app_location.py # AppLocation, is_frozen(), get_os_app_data_path()
        │   ├── logging.py      # setup_logging(), JsonFormatter, NonErrorFilter
        │   └── shutdown.py     # shutdown_requested — set by the signal handlers
        └── core/
            ├── __init__.py
            ├── async_processor.py  # process_items() — async pipeline template
            ├── database.py         # DatabaseConnection, ConnectionPool, transaction()
            └── export.py           # export_data() — data serialisation stub

``src/scaldys_template.py`` is a one-liner (``from scaldys_template.cli.cli import app``) that
makes ``python src/scaldys_template.py`` work without installing the package.  It is
not part of the installed distribution.


Packaging tree (``packaging/``)
===============================

.. code-block:: text

    packaging/
    ├── build_it.bat                 # Convenience build script
    └── windows/                     # Inno Setup & Windows installer assets
        ├── scaldys-template.ico
        ├── scaldys-template.iss
        ├── scaldys-template_commandline.bat
        ├── scaldys-template_powershell.ps1
        └── setup_pyruntime.ps1

``packaging/`` holds only what the build of this repository uses.  The
PyInstaller hooks are part of the package, in ``src/scaldys_template/_pyinstaller/hooks/``,
and travel in its wheel:

* ``hook-scaldys_template.py`` collects the submodules, the metadata and the
  package data of ``scaldys_template`` into the frozen executable;
* ``hook-tksvg.py`` and ``hook-ttkbootstrap.py`` are hooks for libraries that
  do not ship their own.

PyInstaller finds the folder through the ``pyinstaller40`` entry point
``hook-dirs`` in ``pyproject.toml`` (``scaldys_template._pyinstaller:get_hook_dirs``),
wherever the package is installed: the build needs no ``--additional-hooks-dir``,
and an application that freezes the package as a library needs no copy of its
hooks.  ``hooks/`` has no ``__init__.py`` and is declared as package data
(``"_pyinstaller/hooks/*.py"``), so ``collect_submodules`` never turns a hook into a
hidden import.  A hook only takes effect once the package is installed with its
entry point: run ``uv sync`` after changing ``pyproject.toml``.
``tests/unit/_pyinstaller/`` and ``tests/integration/test_pyinstaller_build_hooks.py``
check the layout.


Test tree (``tests/``)
======================

.. code-block:: text

    tests/
    ├── conftest.py             # Top-level fixtures: tmp_app_location patch
    ├── unit/
    │   ├── conftest.py         # reset_scaldys_template_logger fixture
    │   ├── common/             # Tests for common/
    │   ├── cli/                # Tests for cli/
    │   └── core/               # Tests for core/
    └── integration/            # Full-CLI tests via typer.testing.CliRunner

The top-level ``conftest.py`` patches ``AppLocation`` to redirect all
filesystem operations into a pytest ``tmp_path`` directory, so tests never
touch the developer's real user data directory.  See
:ref:`architecture` for details.


Documentation tree (``docs/``)
================================

Both documentation trees follow the same Sphinx layout:

.. code-block:: text

    docs/<tree>/
    ├── Makefile / make.bat     # Convenience wrappers for sphinx-build
    └── source/
        ├── conf.py             # Sphinx configuration
        ├── index.rst           # Master file / table of contents
        ├── authors.rst
        ├── changelog.rst
        ├── license.rst
        ├── help.rst
        ├── <section>/          # Section-specific pages
        │   └── topics/         # In-depth guide pages
        ├── _static/            # Static assets (CSS, images)
        └── _templates/         # Jinja2 template overrides

Build output is written to ``docs/<tree>/build/html/`` (excluded from git by
``.gitignore``).


Build output locations
======================

When ``scaldys-project`` runs the Windows distribution pipeline, it writes:

.. code-block:: text

    build/
    ├── compiled/       # Staged source tree (Cython pre-compilation)
    └── <docs-name>/    # Sphinx HTML output per documentation unit

    dist/
        scaldys_template-x.y.z-cp313-cp313-win_amd64.whl   # Binary distribution wheel

    artifacts/
    ├── windows-x86_64/
    │   ├── portable/   # Staged distribution tree (pyinstaller/pyruntime modes)
    │   ├── installer/  # Windows installer (pyinstaller/pyruntime modes)
    │   └── pyruntime/  # Pre-built Python environment (pyruntime offline mode)
    └── documentation/  # Standalone documentation copy (if public_doc_dirs is set)

All build directories are excluded from git and cleaned by
``scaldys-project clean all``.


Configuration files
===================

``pyproject.toml``
    Single source of truth for:

    * Project metadata (name, version, authors, description, classifiers).
    * Runtime dependencies.
    * Dev dependencies (``[dependency-groups] dev``).
    * Tool configuration: ``[tool.ruff]``, ``[tool.pyright]``,
      ``[tool.pytest.ini_options]``, ``[tool.uv.sources]``.
    * Build system (setuptools).
    * Entry point: ``scaldys-template = "scaldys_template.__main__:main"``.

``scaldys-project.toml``
    Configuration for the ``scaldys-project`` pipeline:

    * ``[cython]`` — list of modules to compile and the source root.
    * ``[windows]`` — path to the Inno Setup script directory.

``.python-version``
    Pins the Python version for ``uv``; currently ``>=3.13,<3.14``.
