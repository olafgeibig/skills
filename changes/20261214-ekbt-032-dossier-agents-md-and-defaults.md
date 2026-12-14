---
change_id: 20261214-ekbt-032-dossier-agents-md-and-defaults
date: 2026-12-14
branch: edit/ekbt-031-032-agents-md-and-defaults
status: reviewed
ticket: EKBT-032
affected_skills:
  - dossier-project (4.8.0 -> 4.9.0)
---

# 2026-12-14 — Slim `dossier-project` `AGENTS.md` Template, `INDEX.md`, Legacy Guard Refinement, and Unified `type: chore` (EKBT-032)

## Goal Statement

Align `dossier-project` with `EKBT-031`'s slim `AGENTS.md` template, `INDEX.md` entry hub, `project-wiki` positive-list scope, `Custom Sinks` terminology, and unified `--type chore` housekeeping escape hatch, while keeping the Legacy `v3.0.x` Guard unambiguous.

## Summary

- **`dossier-project` (`4.8.0 -> 4.9.0`):**
  - Rewrote `assets/project-AGENTS.md` (~30 lines, `Setup` + versioned `Verbindliche Skills` with `v{{x.y.z}}` placeholders + `Optionale Skills` vs. `Regeln` with cross-cutting `Tags`, 1 Backlog-Label per Dossier, `Originalablage / Kanäle`, and optional `Custom Sinks`).
  - Added `backlog-use` to `related_skills` in `SKILL.md`.
  - Unified technical vault/migration housekeeping on `--type chore` without Case/Milestone (`SKILL.md` Hard Rule 8, `references/backlog.md`), retiring `-l maintenance` while keeping normal Case tasks untyped.
  - Updated the Legacy `v3.0.x` Guard in `SKILL.md` to trigger on `dossier-project v3.0.x` + missing `project-wiki` (not missing `backlog: enabled`).
  - Parameterized `W4` in `references/verify-and-lint.md` on `<entry_hub>.md` (default `INDEX.md`).

## Conceptual Deltas

- **Unified housekeeping across project types:** Both `product-project` and `dossier-project` now use `--type chore` without Case/Milestone for technical vault/migration housekeeping, removing `-l maintenance` divergence.
