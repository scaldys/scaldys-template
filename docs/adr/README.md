# Architecture Decision Records

One record per significant decision, numbered in order. An accepted ADR is never rewritten: a
new ADR supersedes it. How to write one: [0001](0001-record-architecture-decisions.md). The
overall design is [`docs/design/architecture.md`](../design/architecture.md).

ADRs 0002 to 0008 were written in the reference application of `scaldys-project` and come with
every project that `scaldys-project init` creates from it; their Context describes the
reference application's history.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-layer-the-package-cli-tk-core-common.md) | Layer the package: cli → tk → core → common | Accepted |
| [0003](0003-start-every-run-through-one-entry-point.md) | Start every run through one entry point | Accepted |
| [0004](0004-pass-the-shutdown-event-as-a-parameter.md) | Pass the shutdown event as a parameter | Accepted |
| [0005](0005-load-the-settings-once-per-run.md) | Load the settings once per run | Accepted |
| [0006](0006-keep-the-package-root-free-of-cli-imports.md) | Keep the package root free of CLI imports | Accepted |
| [0007](0007-run-the-gui-in-a-detached-process.md) | Run the GUI in a detached process | Proposed |
| [0008](0008-store-settings-in-an-ini-file-validated-by-pydantic.md) | Store settings in an INI file validated by pydantic | Proposed |
| [0009](0009-stop-on-the-first-signal-abort-on-the-second.md) | Stop on the first signal, abort on the second | Accepted |
