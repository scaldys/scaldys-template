.. _markdown_formatting_guide:

*****************************
Markdown Formatting and Tools
*****************************

This page explains how Markdown formatting works in ``scaldys-template``:
why ``mdformat`` is used, which files it formats, and how the same check runs
locally (through ``scaldys-project``) and in CI.

.. contents:: On this page
   :local:
   :depth: 2


Why mdformat for Markdown?
==========================

Python tools such as Ruff and Pyright handle Python source files, but leave
Markdown untouched.  Markdown files in a project — such as ``README.md`` —
benefit from automated, deterministic formatting:

* **Pure-Python toolchain** — ``mdformat`` is written in Python and runs
  via ``uv run mdformat`` without requiring Node.js, npm, or wrapper frameworks
  like ``pre-commit``.
* **CommonMark compliance** — ``mdformat`` enforces standard CommonMark formatting,
  producing clean, predictable Markdown syntax across all platforms.
* **Consistent diffs** — list numbering, code block fences, indentation, and blank
  lines are formatted deterministically.
* **Unified developer experience** — ``scaldys-project`` checks and formats
  Markdown with the same ``ci`` and ``format`` commands as Python code.


Target Files
============

The files to format are set by ``markdown_targets`` in the ``[format]`` section
of ``scaldys-project.toml``.  The template formats the root ``README.md`` only:

.. code-block:: toml

    [format]
    markdown_targets = ["README.md"]

* **File paths** (e.g. ``"README.md"``) are formatted as they are.
* **Directory paths** (e.g. ``"docs/site"``) are scanned recursively for
  ``*.md`` files.
* **An empty list** (``markdown_targets = []``) skips Markdown formatting.
* **Without the key**, ``scaldys-project`` formats ``README.md`` and the
  ``*.md`` files of MkDocs documentation under ``docs/``.

Left untouched in the template:

* **Other Markdown files** — release notes, internal notes and license files
  (``licenses/*.md``).
* **Sphinx documentation** — the documentation in ``docs/`` uses
  reStructuredText (``*.rst``) and is checked by ``sphinx-lint``
  (``scaldys-project ci doclint``).

See the `scaldys-project configuration reference
<https://scaldys.github.io/scaldys-project/users/topics/configuration.html>`_
for every key of ``[format]``.


Command Summary
===============

.. list-table::
   :header-rows: 1
   :widths: 35 30 10 25

   * - Command
     - Runs
     - Rewrites?
     - Exits non-zero on
   * - ``scaldys-project ci markdown``
     - ``uv run mdformat --check <targets>``
     - No
     - Formatting differences
   * - ``scaldys-project format markdown``
     - ``uv run mdformat <targets>``
     - Yes
     - Execution error
   * - ``scaldys-project ci all``
     - All CI checks, Markdown included
     - No
     - Any failed check
   * - ``scaldys-project format all``
     - The Python and Markdown formatters
     - Yes
     - Any failed step

``scaldys-project`` shows the full ``mdformat`` command before running it.


CI Drift Detection
==================

``scaldys-project ci markdown`` also compares ``markdown_targets`` with the
arguments of ``mdformat`` in ``.github/workflows/ci.yml``.  When they differ
it logs a warning, so that a target added to ``scaldys-project.toml`` is not
forgotten in CI (and the other way around).  The GitLab pipeline
(``.gitlab/ci/code_quality.yml``) is not compared: keep it in step by hand.


Local Workflow
==============

1. Run ``scaldys-project ci all`` to check everything, as CI does.
2. If the Markdown check fails, run ``scaldys-project format markdown`` to fix
   the target files in place (or ``scaldys-project format all`` for Python too).
3. Stage and commit the formatted files.


CI Pipelines
============

CI runs ``mdformat`` directly, on the same targets.  In GitHub Actions
(``.github/workflows/ci.yml``), in the ``code_quality`` job::

    - name: Markdown format check
      run: uv run mdformat --check README.md

and in GitLab CI (``.gitlab/ci/code_quality.yml``)::

    - uv run mdformat --check README.md

Because ``mdformat`` runs with ``--check``, it reports unformatted files and
fails the job without changing anything on the runner.
