"""
Scaldys-Template: reference application for scaldys-project.

Exports the shared infrastructure of ``common``. The CLI is deliberately not imported
here: every import of a submodule (``core``, ``tk``) runs this file first, and must not
load the CLI and its libraries. Import commands and argument types from their modules, such
as ``scaldys_template.cli.commands.cmd_process``.
"""

from scaldys_template.common.app_location import AppLocation
from scaldys_template.common.logging import setup_logging

__all__ = ["AppLocation", "setup_logging"]
