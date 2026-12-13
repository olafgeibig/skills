---
change_id: 20261213-standalone-tags-domains
date: 2026-12-13
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-026
affected_skills:
  - hermes-projects (2.2.2 -> 2.3.0)
  - project-wiki (3.3.0 -> 3.4.0)
  - dossier-project (4.6.0 -> 4.7.0)
  - product-project (2.8.0 -> 2.9.0)
---

# 2026-12-13 — Retire standalone project tags/topics, align `product-project` container, and add product `domains/` (EKBT-026)

## Goal Statement

Retire shared-vault metadata relics (`tags: [project/<x>]` and universal `topics: ["[[+<X>]]"]`) in standalone and embedded project vaults, align `product-project` to `Containertyp: standalone | embedded` + mandatory Git + `wiki_root: .` (matching `dossier-project` v4.3.1), replace ambiguous `topics:` links with explicit `dossiers:` in `dossier-project`, and introduce `domains/` (`type: domain`, `domains:`, `domains: enabled`, `1 Domain = 1 Milestone`) in `product-project`.

## Summary

- **`hermes-projects` (`2.2.2 -> 2.3.0`):**
  - Updated `SKILL.md` and `references/project-forms-and-types.md` so `product-project` declares `Containertyp: standalone | embedded` with mandatory Git (matching `dossier-project`), relegating shared-vault `projects/<x>/` to legacy only.
- **`project-wiki` (`3.3.0 -> 3.4.0`):**
  - Updated `SKILL.md` and templates (`template-raw.md`, `template-fact.md`, `template-claim.md`, `template-masterdata.md`, `template-moc.md`) to retire mandatory `tags: [project/<x>]` and universal `topics: ["[[<entry_hub>]]"]` in standalone/embedded vaults, deferring semantic tag schemas to `Project AGENTS.md` (legacy shared vaults retain `project/<x>` and `topics:`).
  - Updated Core Wiki Lint (`references/verify-and-lint.md` Check 5 and Check 12) so `.base`-navigated folders (`sources/`, `knowledge/masterdata/`) are not flagged as orphans merely for lacking `topics: ["[[<entry_hub>]]"]`.
- **`dossier-project` (`4.6.0 -> 4.7.0`):**
  - Replaced `topics:` with explicit `dossiers:` on Cases and Artifacts across `SKILL.md`, `assets/` templates (`template-case.md`, `template-artifact.md`, `template-dossier.md`, `template-activity.md`, `template-utility.md`, `project-AGENTS.md`), `references/case-and-dossier-workflow.md`, `references/init-project.md`, and `references/verify-and-lint.md` (`W4`), and removed mandatory `project/<x>` tag boilerplate.
- **`product-project` (`2.8.0 -> 2.9.0`):**
  - Aligned `SKILL.md`, `assets/project-AGENTS.md`, `references/init-project.md`, `references/backlog.md`, and `references/verify-and-lint.md` to `Containertyp: standalone | embedded` + mandatory Git + `wiki_root: .` (`<wiki_root_prefix>` throughout; `projects/<x>/` legacy only).
  - Replaced opt-in `dossiers/` with `domains/` (`type: domain`, `domains:` property on Cases and Artifacts, `domains: enabled` in `AGENTS.md`, `1 Domain = 1 Milestone`), replacing `assets/template-dossier.md` with `assets/template-domain.md` and updating all Case/Artifact templates and `P1`–`P12` lint checks.

## Conceptual Deltas

- **Container symmetry:** Both `dossier-project` and `product-project` now share the `standalone | embedded` + Git + `wiki_root: .` contract; shared-vault `projects/<x>/` is legacy only.
- **Explicit semantic links:** `dossier-project` uses `dossiers:` and `product-project` uses `domains:` instead of overloading `topics:`; `.base`-navigated folders (`sources/`, `knowledge/masterdata/`) no longer need synthetic MoC backlinks to avoid orphan warnings.

## Verification

- `grep -rn 'projects/<x>\|template-dossier\|dossiers: enabled' skills/product-project/` returns only explicit legacy shared-vault statements.
- `project-wiki` `python3 -B scripts/test_eml_to_md.py`: 4 tests passed (`OK`).
- `product-project` `python3 -B scripts/test_render_tasks_digest.py`: 25 tests passed (`OK`).
- `dossier-project` `python3 -B scripts/test_render_tasks_digest.py`: 4 tests passed (`OK`).
- Package audit (`audit-skill-library.py skills --json`): 0 errors, 0 warnings on target skills.
- Declaration audit (`audit-skill-declarations.py --json`): 0 collisions.
