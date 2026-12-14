---
change_id: 20261214-ekbt-031-slim-agents-md-and-defaults
date: 2026-12-14
branch: edit/ekbt-031-032-agents-md-and-defaults
status: reviewed
ticket: EKBT-031
affected_skills:
  - hermes-projects (2.3.0 -> 2.4.0)
  - project-wiki (3.5.0 -> 3.6.0)
  - product-project (2.10.0 -> 2.11.0)
  - skill-governance (3.1.0 -> 3.2.0)
---

# 2026-12-14 — Slim `product-project` `AGENTS.md` Template, `INDEX.md`, Positive-List Wiki Scope, and `1 Case = 1 Milestone` (EKBT-031)

## Goal Statement

Eliminate boilerplate and duplicated skill rules from `product-project` `AGENTS.md`, default standalone vaults to `INDEX.md` and positive-list `project-wiki` scoping (retiring `exclude_subpaths`), align `product-project` to `1 Case = 1 Milestone` (Domains via Backlog labels), retire mandatory standing collection Cases for `chore`/`bug`, rename Layer-3 Delta Sinks to `Custom Sinks`, and codify version-transition tracking in `skill-governance` change records.

## Summary

- **`hermes-projects` (`2.3.0 -> 2.4.0`):** Made `## Important Resources` optional, made `Projektverzeichnis: .` implicit for `Containertyp: standalone`, and supported bulleted `- \`Key\`: \`value\`` setup syntax in `SKILL.md` and `assets/project-AGENTS.md.example`.
- **`project-wiki` (`3.5.0 -> 3.6.0`):** Switched Core Wiki Lint (`SKILL.md`, `references/verify-and-lint.md` Checks 1, 2, 11) to positive-list scoping (`sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md`, `Bookmarks %.md`), retiring `exclude_subpaths`; defaulted `entry_hub` to uppercase `INDEX.md` (`vault-ops` convention) and `wiki_root` to implicit `.` for `standalone`; renamed `Layer-3 Project Delta Sinks` to `Custom Sinks`.
- **`product-project` (`2.10.0 -> 2.11.0`):** Rewrote `assets/project-AGENTS.md` (~30 lines, `Setup` + versioned `Mandatory Skills` with `v{{x.y.z}}` placeholders + `Optional Skills` vs. `Rules`), switched to `1 Case = 1 Milestone` (Domains via Backlog labels in `SKILL.md`, `references/backlog.md`, `references/verify-and-lint.md` P9), retired mandatory standing collection Cases for `chore`/`bug` (existing ones close as `status: closed`), and parameterized P4 on `<entry_hub>.md`.
- **`skill-governance` (`3.1.0 -> 3.2.0`):** Documented mandatory `affected_skills` version transitions (`<skill> (<old> -> <new>)`) and optional `ticket: <ID>` in `references/wf-develop-skill.md`.

## Conceptual Deltas

- **Positive-list wiki scope:** `project-wiki` only lints its own paths (`sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md`, `Bookmarks %.md`), removing the need for `exclude_subpaths` across all host skills.
- **Uppercase `INDEX.md` default:** Standalone/embedded vaults default to `INDEX.md` (`vault-ops` convention, intentionally not OKF §8 lowercase `index.md` to avoid catalog-check friction with Bases/Domains).
- **Custom Sinks:** Layer-3 project-local sinks (e.g. bank statements → JSON/CSV) are renamed from `Delta Sinks` to `Custom Sinks` in `project-wiki` and host skills.
- **Milestone symmetry & retiring standing collection Cases:** `product-project` now uses `1 Case = 1 Milestone` (matching `dossier-project`), with optional Domain filtering via Backlog labels, and `chore`/`bug` tickets live directly in `backlog/` without standing collection Cases.
