# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-14

## Context

The reference application of `scaldys-project` is copied into new projects by
`scaldys-project init`, so its structure is inherited by every project created from it. The reasons behind that structure (why the
start-up sequence is fixed, why the domain never imports the CLI) were spread over the
developer guide, code comments and commit messages, or not written down at all. A developer
changing the structure, here or in a derived project, could not tell which choices were
deliberate.

## Decision

Record each significant architecture decision as an Architecture Decision Record in
`docs/adr/`, numbered `NNNN-short-imperative-title.md`, in Markdown, indexed in
`docs/adr/README.md`. An accepted ADR is never rewritten: a new ADR supersedes it. The overall
design, a living document, is `docs/design/architecture.md`.

The first ADRs (0002 to 0008) record decisions that were already built when this practice
started. They were written in the reference application of `scaldys-project`; in a project
created from it, their Context describes the reference application's history.

## Alternatives considered

- **Keep the reasons in the developer guide only** – the guide explains how the code works
  today; it is rewritten as the code changes, so the context of a decision is lost.
- **Commit messages** – they hold the reason for a change, but are hard to find and do not
  say which choices still apply.

## Consequences

- A change to architecture, module boundaries, persistence or public interfaces updates
  `docs/design/architecture.md` in the same change, and adds an ADR for each significant
  decision (`AGENTS.md`, Documentation).
- Projects created with `scaldys-project init` start with these ADRs; they can supersede
  them when they decide differently.
