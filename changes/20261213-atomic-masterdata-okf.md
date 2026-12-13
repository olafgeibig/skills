---
change_id: 20261213-atomic-masterdata-okf
date: 2026-12-13
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-025
affected_skills:
  - project-wiki (3.4.0 -> 3.5.0)
---

# 2026-12-13 — Atomic masterdata format with tag grouping and OKF `review_state` (EKBT-025)

## Goal Statement

Align `knowledge/masterdata/` with the atomic `knowledge/claims/` pattern by defaulting to one entity per file (`knowledge/masterdata/<Entity>.md`) with a compact-register carve-out for small `system`/`glossary` lookup tables, replacing mega-file grouping with `tags:` + `class:` + Base views, and adopting OKF `status`/`review_state`/`reviewed_on:` without `evidence_quality:` or `grounded`.

## Summary

- **`project-wiki` (`3.4.0 -> 3.5.0`):**
  - Updated `SKILL.md` (Folder Matrix and Hard Rule 6) and `references/masterdata.md` to specify atomic 1-entity-per-file masterdata (`knowledge/masterdata/<Entity>.md`, stable file-level `[[Wikilinks]]`, zero `#Heading` anchor coupling), a compact-register carve-out for small `system`/`glossary` tables (up to ~15 rows), tag-based domain grouping per `AGENTS.md`, and OKF lifecycle/review fields (`status: draft | stable | deprecated`, `review_state: unverified | reviewed | stale`, `reviewed_on:`, optional `verified[]` with `human:<id>`, zero `evidence_quality:`, zero `grounded`).
  - Rewrote `assets/template-masterdata.md` as an atomic 1-entity-per-file OKF template distinguishing user-entered (`stable`/`reviewed`) vs. agent-proposed (`draft`/`unverified`) values.
  - Updated `assets/template-knowledge.base` so `Review Queue` includes `type == "masterdata"` (`review_state` in `unverified`, `stale`) and `Masterdata` displays `file.name`, `class`, `tags`, `review_state`, `updated`.
  - Updated Core Wiki Lint (`references/verify-and-lint.md` Checks 2, 6, 8, and 9) to validate masterdata OKF coupling, forbid `evidence_quality:` / `grounded` on masterdata, and keep Check 9 aligned with `template-knowledge.base` `Review Queue`.
- **Vault alignment (`epistemic-kb-projects`):**
  - Aligned `knowledge/masterdata/Target Skills and Tools.md` as a compact `class: system` register with OKF `status: stable`, `review_state: reviewed`, `reviewed_on: 2026-12-13`, `updated: 2026-12-13`, and updated target skill versions.

## Conceptual Deltas

- **Atomic default + compact-register carve-out:** Entities (`contact`, `asset`, `system`, `schedule`, `glossary`) default to one file per entity so citations remain stable file-level `[[Wikilinks]]`; small overview tables (`system`, `glossary` ≤ ~15 rows) avoid artificial stub fragmentation.
- **OKF review state without `evidence_quality:`:** Master data are user-owned lookup data rather than source-grounded claims, so they use `unverified | reviewed | stale` (never `grounded`, zero `evidence_quality:`) while still surfacing agent-proposed or stale entries in `Knowledge <X>.base` `Review Queue`.

## Verification

- Validated YAML syntax of all 7 `.base` templates (including updated `template-knowledge.base`) via Ruby `YAML.safe_load`.
- `project-wiki` `python3 -B scripts/test_eml_to_md.py`: 4 tests passed (`OK`).
- `product-project` `python3 -B scripts/test_render_tasks_digest.py`: 25 tests passed (`OK`).
- `dossier-project` `python3 -B scripts/test_render_tasks_digest.py`: 4 tests passed (`OK`).
- Package audit (`audit-skill-library.py skills --json`): 0 errors, 0 warnings on target skills.
- Declaration audit (`audit-skill-declarations.py --json`): 0 collisions.
