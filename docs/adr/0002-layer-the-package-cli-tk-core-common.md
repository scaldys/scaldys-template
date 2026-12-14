# 0002. Layer the package: cli → tk → core → common

- Status: Accepted
- Date: 2026-12-14

## Context

The application has two user interfaces, a CLI and a GUI, over the same domain logic (the
Signal Analyzer engine, the async pipeline, the export). When domain code imports an
interface, it cannot be reused by the other one, tests need a GUI or a CLI runner, and
importing a domain module loads interface libraries. Before this was written down, a domain
module imported the CLI entry point to read the shutdown flag (fixed by ADR 0004).

## Decision

Organise `src/scaldys_template/` in four layers, each importing only the layers below it:

- `cli/` (Typer commands, settings) may import `tk/`, `core/` and `common/`;
- `tk/` (GUI) may import `core/` and `common/`;
- `core/` (domain logic) may import `common/` only, never `cli/`, `tk/` or `__main__`;
- `common/` (paths, logging, shutdown flag) imports no other package of the project.

`__about__.py` (names, version) may be imported from every layer. The rules are listed in the
project-specific section of `AGENTS.md`.

## Alternatives considered

- **Feature packages** (`analyzer/` with its model, engine, GUI and command together) – keeps
  a feature in one place, but mixes interface and domain code in one package and makes the
  "domain never imports an interface" rule harder to see and to check.
- **No explicit layering** – the state before; it allowed the domain-to-CLI import above.

## Consequences

- The CLI and the GUI share the domain code; it is unit-tested without either interface.
- A new module goes into the lowest layer it can live in.
- The rules are checked by review and by import tests, not by a tool; import-linter could
  enforce them later.
