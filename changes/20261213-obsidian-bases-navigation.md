---
change_id: 20261213-obsidian-bases-navigation
date: 2026-12-13
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-013
affected_skills:
  - project-wiki (3.2.0 -> 3.3.0)
  - product-project (2.7.0 -> 2.8.0)
  - dossier-project (4.5.0 -> 4.6.0)
---

# 2026-12-13 — Obsidian Bases navigation and opt-in Tasks digest (EKBT-013)

## Goal Statement

Replace the generated `Tasks <X>.md` digest as the default task surface with a live Obsidian Base (`Tasks <X>.base`) over `backlog/tasks/*.md` YAML frontmatter, and ship standard folder navigation Bases (`Cases <X>.base`, `Sources <X>.base`, plus per-Case `this.file` embedded tables) linked from a `## Views` section in `+<X>.md`.

## Summary

- **`project-wiki` (`3.2.0 -> 3.3.0`):**
  - Added `assets/template-sources.base` with six views: `All Sources`, `Documents`, `Communication`, `Online`, `Braindumps`, and `Incomplete`.
  - Updated `assets/template-moc.md` with a `## Views` section linking `.base` views while keeping `dossiers/`/`domains/` directly in the MoC.
  - Updated `SKILL.md` (Binding Contract, Folder Matrix, Templates) to include `Sources <X>.base`.
- **`product-project` (`2.7.0 -> 2.8.0`):**
  - Added `assets/template-tasks.base` (`Open`, `Human / My Tasks`, `Review`, `Done`) and `assets/template-cases.base` (`Active Cases`, `All Cases`, `Artifacts`, `Activities`).
  - Added per-Case embedded ```` ```base ```` block (`file.hasLink(this.file)`) to `assets/template-case.md`.
  - Deprecated `Tasks <X>.md` and `scripts/render_tasks_digest.py` to opt-in only (for non-Obsidian Git-only viewers) across `SKILL.md`, `references/backlog.md`, `references/init-project.md`, and `references/verify-and-lint.md`, documenting the `milestone: m-N` opaque ID display trade-off.
- **`dossier-project` (`4.5.0 -> 4.6.0`):**
  - Added `assets/template-tasks.base` (`Priority / Due Soon`, `All Open`, `Done`) and `assets/template-cases.base` (`Active Cases`, `All Cases`, `Artifacts`, `Activities`).
  - Added per-Case embedded ```` ```base ```` block (`file.hasLink(this.file)`) to `assets/template-case.md`.
  - Deprecated `Tasks <X>.md` / `Aufgaben <X>.md` and `scripts/render_tasks_digest.py` to opt-in only across `SKILL.md`, `references/backlog.md`, `references/init-project.md`, and `references/verify-and-lint.md`, documenting the `milestone: m-N` opaque ID display trade-off.

## Conceptual Deltas

- **Live Bases over generated digests:** `Tasks <X>.base` queries `backlog/tasks/*.md` frontmatter (`id`, `title`, `status`, `priority`, `type`, `labels`, `assignee`, `due_date`, `milestone`, `ordinal`, `updated_date`) directly in Obsidian and TurboVault (`query_base`), eliminating digest staleness.
- **`milestone: m-N` trade-off:** Because `Backlog.md` stores opaque `m-N` milestone IDs in task frontmatter, `Tasks <X>.base` filters and sorts primarily by `status`, `priority`, `assignee`, `due_date`, `labels`, and `title`, showing `milestone` as a secondary column.

## Verification

- Verified `backlog/tasks/*.md` frontmatter indexing via TurboVault `query_frontmatter_sql` on `epistemic-kb-projects` (`id`, `title`, `status`, `priority`, `type`, `labels`, `assignee`, `milestone`, `ordinal`, plus `--due-date` -> `due_date`).
- Validated YAML syntax of all 7 `.base` templates via Ruby `YAML.safe_load`.
- `project-wiki` `python3 -B scripts/test_eml_to_md.py`: 4 tests passed (`OK`).
- `product-project` `python3 -B scripts/test_render_tasks_digest.py`: 25 tests passed (`OK`).
- `dossier-project` `python3 -B scripts/test_render_tasks_digest.py`: 4 tests passed (`OK`).
- Package audit (`audit-skill-library.py skills --json`): 0 errors, 0 warnings on target skills.
- Declaration audit (`audit-skill-declarations.py --json`): 0 collisions.
