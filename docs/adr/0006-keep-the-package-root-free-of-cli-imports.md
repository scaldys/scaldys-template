# 0006. Keep the package root free of CLI imports

- Status: Accepted
- Date: 2026-12-14

## Context

Python runs a package's `__init__.py` before any of its submodules. The package root
star-imported `scaldys_template.cli`, so importing `scaldys_template.core.signal_model` or the
GUI loaded the CLI, Typer and Rich first: slower imports, and an indirect dependency of the
domain on the CLI, against ADR 0002. The CLI names it re-exported (`export`, `process`, two
argument types) were used nowhere.

## Decision

`scaldys_template/__init__.py` imports only `common/` and `__about__.py`, never `cli/`, `tk/`
or `core/`. It exports `AppLocation` and `setup_logging`, listed in `__all__`. Commands are
imported from `scaldys_template.cli.commands`. A test imports the package in a fresh
interpreter and checks that the CLI, Typer and Rich are not loaded.

## Alternatives considered

- **An empty package root** – also correct; `AppLocation` and `setup_logging` were kept
  because they are the shared infrastructure other code may want from the root.
- **A flat `api.py` with an empty `__init__.py`** – meant for libraries that others extend;
  this is an application without a public library API.

## Consequences

- Importing a domain or GUI module costs only what it uses.
- Adding an import to the package root needs care: it runs on every submodule import.
