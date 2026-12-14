# cython: language_level=3

"""
Typer application: global options, logging set-up and command registration.

The ``main`` callback runs before every command: it handles ``--version``, loads the
settings and configures logging from ``--log`` / ``--verbose``.
"""

from typing import TYPE_CHECKING

import typer
from art import text2art
from rich.console import Console
from typer.core import TyperGroup

from scaldys_template.__about__ import APP_NAME, VERSION
from scaldys_template.cli.commands import (
    cmd_analyze,
    cmd_export,
    cmd_gui,
    cmd_process,
    cmd_settings,
)
from scaldys_template.cli.commands.arg_types import ARG_TYPE_LOG_LEVEL, ARG_TYPE_VERBOSE
from scaldys_template.cli.settings import get_app_settings
from scaldys_template.common.logging import setup_logging

if TYPE_CHECKING:
    # Typer vendors its own click (typer._click); TyperGroup.format_help is typed with it.
    from typer._click.core import Context
    from typer._click.formatting import HelpFormatter

console = Console()


def version_callback(value: bool) -> None:
    """
    Print the application name and version, then exit, when ``--version`` is given.

    Parameters
    ----------
    value : bool
        Whether ``--version`` was passed.

    Raises
    ------
    typer.Exit
        After printing the version.
    """
    if value:
        console.print(f"[bold]{APP_NAME}[/bold] version [cyan]{VERSION}[/cyan]")
        raise typer.Exit()


class HeaderGroup(TyperGroup):
    """Typer command group that prints the application name as ASCII art above the help."""

    def format_help(self, ctx: "Context", formatter: "HelpFormatter") -> None:
        """
        Print the ASCII-art header, then the standard help.

        Parameters
        ----------
        ctx : Context
            Context of the command whose help is shown.
        formatter : HelpFormatter
            Click help formatter, passed on to the standard help.
        """
        # With rich_markup_mode="rich", Typer bypasses the formatter and renders
        # options/commands via Rich directly, so formatter.write() ends up after the
        # panels. Instead, print the art straight to the console before the parent
        # renders its Rich content.
        console.print(text2art(APP_NAME))
        super().format_help(ctx, formatter)


def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        None,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show the version and exit.",
    ),
    log_level: ARG_TYPE_LOG_LEVEL = None,
    verbose: ARG_TYPE_VERBOSE = False,
) -> None:
    """
    Run Scaldys-Template commands.

    Global options (--log, --verbose) must appear before the subcommand name:

        scaldys-template --log debug export config.yml
        scaldys-template --verbose process --num-tasks 10
    """
    # --version is eager and handled by version_callback above; no further
    # action is needed when it fires.
    if ctx.invoked_subcommand is None:
        return

    # Load the settings once for the whole run; commands get them with
    # get_app_settings(ctx). The CLI flag takes priority over the persisted level.
    settings = get_app_settings(ctx)
    if log_level is None:
        log_level = settings.log_level

    # Single, authoritative call to setup_logging for the entire process.
    # Individual commands must NOT call setup_logging — logging is now owned
    # here at the application level.
    setup_logging(log_level, verbose)


app = typer.Typer(
    help=f"A CLI to run {APP_NAME} in a terminal window.",
    cls=HeaderGroup,
    callback=main,
    no_args_is_help=True,
    add_completion=False,
    rich_markup_mode="rich",
    context_settings={
        "max_content_width": 180,
    },
)

app.command()(cmd_gui.gui)
app.command()(cmd_analyze.analyze)
app.command()(cmd_export.export)
app.command()(cmd_process.process)
app.add_typer(cmd_settings.app, name="settings")
