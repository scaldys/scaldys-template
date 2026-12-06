.. _topics:

***************
In-Depth Guides
***************

These guides go beyond the architecture overview to explain each subsystem in
detail.  Use them when you need to understand exactly what a component does,
tune its behaviour, extend it, or troubleshoot an issue.

.. toctree::
   :maxdepth: 2

   signal_analyzer
   project_layout
   markdown_formatting
   logging
   app_location
   settings
   async_processing
   customisation
   publishing


Guide summaries
===============

:ref:`signal_analyzer_dev_guide`
    Architecture and design of the Signal Analyzer example application: the
    Pydantic parameter model with cross-field validation, the pure-NumPy engine
    (``generate_signal`` / ``compute_fft`` / ``compute_metrics``), the
    thread-safe GUI run pattern (``threading.Thread`` + ``queue.Queue`` +
    ``after()``), the embedded matplotlib figures, and the headless CLI command.

:ref:`project_layout`
    The directory structure of the template, what each file is for, and where
    build output is written.

:ref:`markdown_formatting_guide`
    Why mdformat is used for Markdown, how ``[format] markdown_targets``
    scopes the files, the ``scaldys-project ci markdown`` and
    ``format markdown`` commands, and how the same check runs in CI.

:ref:`logging_guide`
    How the JSON Lines structured logging system works: the handler chain,
    the QueueHandler / QueueListener pair, the JsonFormatter, verbosity
    control, and how to extend it.

:ref:`app_location_guide`
    How ``AppLocation`` resolves data and log directories across Windows,
    macOS, Linux, source-tree runs, and PyInstaller frozen executables.

:ref:`settings_guide`
    The INI + Pydantic settings stack: file location, validation, adding new
    settings, and the interaction with the ``--log`` CLI flag.

:ref:`async_processing_guide`
    The async pipeline template in depth: batching, per-item timeouts,
    ``return_exceptions`` gather, cooperative shutdown, and the sync wrapper
    boundary.

:ref:`customisation_guide`
    Step-by-step guide to renaming the package, replacing stubs, adding
    commands, and wiring up the Windows distribution pipeline.

:ref:`publishing_guide`
    Why binary-wheel projects publish manually instead of via CI, how to
    obtain a PyPI API token, the ``scaldys-project build all`` →
    ``scaldys-project publish`` → tag workflow, and a TestPyPI dry-run
    checklist.
