"""
Shared infrastructure, independent of the CLI and the domain: paths, logging, shutdown.

Import from the modules (``common.app_location``, ``common.logging``, ``common.shutdown``);
this file re-exports nothing. The package root exports ``AppLocation`` and ``setup_logging``.
"""
