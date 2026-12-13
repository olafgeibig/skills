---
change_id: 20261213-review-fixes-and-inbox-handover
date: 2026-12-13
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-029
affected_skills:
  - project-wiki (3.5.0 -> 3.5.0, review fixes & inbox handover doc)
  - product-project (2.9.0 -> 2.9.0, review fixes)
  - dossier-project (4.7.0 -> 4.7.0, review fixes)
  - smart-document-converter (1.1.1 -> 1.2.0)
  - turbovault-use (0.24.0 -> 0.24.1)
---

# 2026-12-13 — EKB-015 Review Fixes (F-01..F-07), Inbox Handover & `detask` Tests

## Goal Statement

Address all verified skill-repository findings from the `Gemini 4 Neon (Medium)` `agy` review of `edit/ekb-015-masterdata-product-refinements` (`F-01`, `F-02`, `F-03`, `F-04`, `F-06`, `F-07`) and provide complete change-record traceability for commit `d40024f` (`project-wiki` inbox handover / `scan_issues:`, `smart-document-converter` `1.2.0` `detask` default, `turbovault-use` `0.24.1` per-client `XDG_CACHE_HOME` isolation).

## Summary

- **`F-01` (`project-wiki/references/ingest-and-compile.md:29`):** Replaced contradicting `no status:` rule on `knowledge/masterdata/` with the `EKBT-025` OKF `status:`/`review_state:`/`reviewed_on:` contract (zero `evidence_quality:`).
- **`F-02` (`project-wiki/references/masterdata.md`):** Replaced legacy `#Heading` and `dozen ## groups` pitfalls with atomic file-level `[[<Entity>]]` links and the ~15-row compact-register limit.
- **`F-03` (`project-wiki/SKILL.md`):** Moved `### The inbox handover` detail into `references/ingest-and-compile.md` §2 and tightened redundant prose under Hard Rules / Universal Frontmatter so Hermes `lint_skill` reports `[]` (under the 24,000-char soft budget).
- **`F-04` (`d40024f` traceability, `turbovault-use`, `smart-document-converter`):**
  - Documented `d40024f` changes (`project-wiki` inbox handover + `scan_issues:`, `smart-document-converter` `1.1.1 -> 1.2.0` default `detask=True` + `--keep-task-checkboxes`, `turbovault-use` per-client `XDG_CACHE_HOME` isolation + 4.2.1 startup logs).
  - Bumped `turbovault-use` `0.24.0 -> 0.24.1` and added `ticket: EKBT-029` to `changes/20261208-turbovault-git-vaults.md`.
  - Added 3 unit tests in `skills/smart-document-converter/tests/test_smart_convert.py` covering `detask=True`, `--keep-task-checkboxes`, and `prepare_markdown` toggle/logging.
- **`F-06` (cross-skill terminology seams):** Replaced remaining `(Epic)` → `(Domain)` in `product-project/references/backlog.md:96`, `Dossier milestones` → `Domain milestones` in `dossier-project/references/backlog.md:3`, added `domains/` to Layer 2 in `project-wiki/references/ingest-and-compile.md:21` and `project-wiki/SKILL.md`, and updated `Reclassifying a Note` (`tags:` + legacy `topics:`).
- **`F-07` (instance leakage):** Replaced `@olaf` with `@<handle>` in `product-project/references/backlog.md`, removed `whv` (`~/vaults/whv`, `akademeia/projects/whv/`) instance paths from `dossier-project/SKILL.md` and `references/init-project.md`, replaced `human:olaf` in `project-wiki/SKILL.md`, and replaced `agy` / `~/.cache/agy-turbovault` with generic client placeholders in `turbovault-use/references/vault-configuration.md`.

## Verification

- Hermes `lint_skill` on all 6 touched skills (`project-wiki`, `product-project`, `dossier-project`, `hermes-projects`, `smart-document-converter`, `turbovault-use`): `[]` (0 findings).
- `python3 -B -m unittest discover -s skills/smart-document-converter/tests`: 92/92 OK.
- `python3 -B skills/project-wiki/scripts/test_eml_to_md.py`: 4/4 OK.
- `python3 -B skills/product-project/scripts/test_render_tasks_digest.py`: 25/25 OK.
- `python3 -B skills/dossier-project/scripts/test_render_tasks_digest.py`: 4/4 OK.
- `~/.hermes/hermes-agent/venv/bin/python -B skills/turbovault-use/scripts/test_turbovault_scripts.py`: 17/17 OK.
- `python3 -B skills/skill-governance/scripts/audit-skill-library.py skills --json`: 0 errors, 0 target warnings.
