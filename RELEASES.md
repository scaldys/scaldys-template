# Release Notes

This document contains high-level highlights of each release, focused on new
features and improvements for end users. For a technical list of all changes,
please see the [CHANGELOG](./CHANGELOG).

---

## [0.50.1] - 2026-12-22

This maintenance release updates the dependencies after a security advisory and
reduces the CI minutes a project uses.

- **Security**: `docutils` is updated to 0.23.2, following the advisory on TeX
  injection in its LaTeX writer through image URIs. The other dependencies are
  updated too.
- **Tooling Update**: Requires `scaldys-project` 0.60.1 or later.
- **Leaner CI**: On GitHub, a push to a branch runs one Linux job. Full CI runs
  on release candidates (`v<x.y.z>-rc<n>`) and releases, and a GitHub Release is
  created only after it has passed.
- **AI Agent Instructions**: Updated to scaldys-ai v0.1.7.
- **Documentation**: The publishing guide explains how to let release tags
  deploy to GitHub Pages; the README explains how to upgrade the dependencies.

---

## [0.50.0] - 2026-12-15

This release brings the template in line with **scaldys-project 0.60.0** and the
**scaldys-ai** guidance for AI coding agents, and fixes several bugs in the
reference application that every new project inherits.

- **Tooling Update**: Requires `scaldys-project` 0.60.0 or later.
- **AI Agent Instructions**: `AGENTS.md`, `CLAUDE.md` and Claude Code settings
  from scaldys-ai v0.1.5, with a project-specific section on the architecture
  and its dependency rules.
- **Stricter Checks**: pyright in strict mode for the CLI, core and shared
  code; ruff checks NumPy docstrings; CI runs every check on every branch,
  builds both guides with warnings as errors, and audits the dependencies for
  known vulnerabilities (`uv audit`).
- **Ctrl+C During `process`**: The first Ctrl+C now finishes the running batch
  and keeps its results; a second one aborts. Before, every result was lost.
- **Windows Output**: Commands no longer crash with `UnicodeEncodeError` when
  their output is redirected to a file or pipe.
- **Settings and Paths**: Settings are read once per run and written only by
  `settings log`, in UTF-8; the GUI now uses the same data directory as the
  CLI.
- **Plain Output**: `process` shows no progress bar when its output is not a
  terminal or `NO_COLOR` is set.
- **Packaging**: The PyInstaller hooks ship inside the package, so PyInstaller
  finds them wherever it is installed.
- **Documentation**: A design document and Architecture Decision Records
  (`docs/design/`, `docs/adr/`) explain how the application is built and why.

---

## [0.40.0] - 2026-12-06

This release brings the template in line with **scaldys-project 0.50.0**, which
now requires an explicit deployment mode. Projects created from the template
build out of the box with the latest tooling.

- **Tooling Update**: Requires `scaldys-project` 0.50.0 or later.
- **Deployment Mode**: `deployment_mode` is now set once in the `[app]` section
  of `scaldys-project.toml` and applies to every platform. Configurations that
  set it only under `[windows]` must be updated.
- **Cleaner Configuration**: `scaldys-project.toml` follows the layout written by
  `scaldys-project config new`, with every other option listed, commented out
  with its default, and a link to the configuration reference.
- **Windows Installer**: The Inno Setup script uses the new artifacts layout
  (`artifacts/windows-x86_64/portable` and `.../installer`).
- **Documentation**: The README and developer guide describe the current
  `scaldys-project` commands, such as `ci markdown`, `format all` and
  `clean all`, which replaces the removed `build clean`.

---

## [0.12.0] - 2026-08-04

This release focuses on **CI/CD automation**, **GUI stability**, and
**troubleshooting tools**. It introduces GitLab CI/CD support alongside the
existing GitHub Actions workflows.

- **GitLab CI/CD Integration**: Full pipeline configuration for quality gates,
  testing, and automated releases on GitLab.
- **GUI Troubleshooting**: Added a global `--verbose` flag to preserve console
  output when launching the GUI, making it easier to diagnose startup issues.
- **Improved Error Handling**: Enhanced the GUI command with explicit exception
  handling and critical error logging.
- **Packaging Reliability**: New PyInstaller hooks and improved asset collection
  to ensure FontAwesome icons and themes are correctly bundled in frozen
  executables.
- **Maintenance**: Updated dependencies and standardized the codebase using
  `ruff`.

---

## [0.11.0] - 2026-06-20

This release introduces a major focus on the **graphical user interface** based
on TkInter, transitioning from a pure CLI tool to a hybrid application. Note
that while the CLI remains cross-platform, the GUI components are currently only
tested on **Windows**.

- **Signal Analyzer GUI**: Full feature implementation including core model,
  engine, and persistence logic. GUI components (frames, plots, table) moved
  into a dedicated `gui/signal_analyzer/` directory.
- **JSON Editor view**: A new sidebar frame that displays the current
  `SignalParameters` as formatted JSON in an editable text widget. Bidirectional
  sync keeps both views consistent: widget edits in the Analyzer update the
  editor in real time, and "Apply" (from the toolbar) updates the Analyzer
  widgets.
- **Enhanced File menu**: The File menu now contains _Open…_, _Save_, _Save
  As…_, and a _Recent Files_ cascade (up to 10 entries). All file operations are
  centralised in the main application.
- **ToolBar component**: Provides quick access to File operations (Open, Save)
  and Analyzer controls (Run, Defaults). The toolbar automatically adjusts its
  visibility and content based on the active frame.
- **About dialog**: New dialog exposing application metadata (version, author,
  licence). The `Help` menu has been updated to surface the dialog.
- **Python 3.13 Support**: Full support for the latest Python release in all CI
  workflows and environments.
- **UI Examples Showcase**: A dedicated frame demonstrating the various
  ttkbootstrap` widgets and styles used in the application.
- **Visual Improvements**: Updated FontAwesome icons (v7.2.0) and adjusted
  widget styles for better visual consistency across the application.

---

## [0.10.0] - 2026-05-20

This is the first public release of the Scaldys Template, establishing a robust
foundation for modern Python development with a focus on CLI applications and
Windows deployment.

- **CLI Foundation**: A production-ready CLI structure built with `Typer`,
  featuring global logging configuration and persisted settings management.
- **Core Scaffolds**: Reference implementations for asynchronous processing
  pipelines and database abstraction layers.
- **Application Lifecycle**: A managed entry point (`__main__.py`) that handles
  crash hooks, signal interrupts, and environment validation.
- **Windows Build System**: Integrated support for creating portable executables
  (PyInstaller) and professional installers (Inno Setup).
- **Quality Gates**: Pre-configured workflows for `pytest`, `ruff`
  (linting/formatting), and `pyright` (type checking) to ensure high code
  quality from the start.

---
