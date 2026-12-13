---
change_id: 20261213-unified-case-template-and-digest
date: 2026-12-13
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-007
affected_skills:
  - product-project (2.9.0 -> 2.10.0)
  - dossier-project (4.7.0 -> 4.8.0)
---

# 2026-12-13 — Unified Base-Driven Case Template and `digest` Activity Type

## Goal Statement

Unify `assets/template-case.md` across `product-project` and `dossier-project` into a slim, drift-free Case hub without hand-maintained `## Status` or `## Log` sections, and add `digest` as the fifth activity type for consolidating small activities and growing communication threads.

## Summary

- **Unified `assets/template-case.md` (`product-project`, `dossier-project`):**
  - Body starts with H1, `Domain:` / `Dossier:` backlink, and the Goal Statement (matching `description:`).
  - Core prose sections: `## Context` (scope, boundary, role in Domain/Dossier), `## Foundations` (`knowledge/` and `sources/` links including communication threads), and numbered `## Acceptance Criteria`.
  - **`## Timeline`:** Single embedded `.base` block over `cases/` (`type != "case"`, matching `file.hasLink(this.file)` or `case_id == this.case_id`) showing Artifacts & Activities sorted by `updated` DESC — replacing hand-maintained `## Log`.
  - **`## Blocked By`:** Dedicated embedded `.base` block over `backlog/tasks/` surfacing blocked or dependency-gated tasks (`dependencies` + `file.links` Case/Links column).
  - **`## Tasks`:** Single embedded 2-tab `.base` block over `backlog/tasks/` (matching `file.hasLink(this.file)` or `title.startsWith(this.case_id)`) with `In Progress` (`In Progress`/`Review`) and `To Do` (priority-ranked via `formula.prio_rank` + `ordinal`) — replacing hand-maintained `## Status` / `## Stand` and manual task lists without `Done` noise.
  - **`## Completed Tasks`:** Dedicated bottom `.base` block showing only `status == "Done"` sorted by `updated_date` DESC.
  - Optional 2-line `## Outcome` added only on `closed | rejected`.
- **5th activity type `digest` (`analysis | research | extract | digest | note`):** Added across `SKILL.md`, `assets/template-activity.md`, workflow references, and `P2`/`W2` lint checks so ongoing email threads or small activity series consolidate in one file whose `updated:` date surfaces at the top of `## Timeline`.

## Verification

- Prototype visually verified in Obsidian on `dev-project` `cases/DEV-001 Project Initialization and Platform Discovery.md`.
- Hermes `lint_skill` on `product-project` and `dossier-project`: `[]`.
- `product-project/scripts/test_render_tasks_digest.py`: 25/25 OK; `dossier-project/scripts/test_render_tasks_digest.py`: 4/4 OK.
- `audit-skill-library.py skills --json`: 0 errors, 0 target warnings.
