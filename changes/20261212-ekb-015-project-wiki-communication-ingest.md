---
change_id: 20261212-ekb-015-project-wiki-communication-ingest
date: 2026-12-12
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-028
affected_skills:
  - project-wiki (3.1.0 -> 3.2.0)
  - product-project (2.6.0 -> 2.7.0)
  - dossier-project (4.4.0 -> 4.5.0)
---

# 2026-12-12 — Move generic `.eml` thread ingest and host-neutral `sources/communication/` immutability into `project-wiki` (EKBT-028)

## Goal Statement

Make the `sources/communication/` immutability exception and generic `.eml` email-thread ingest host-neutral under `project-wiki`, eliminating host-skill leakage (`dossier-project` vs. `product-project`) from `project-wiki` while allowing any host project type to ingest and regenerate growing email threads cleanly.

## Summary

- **`project-wiki` (`3.1.0 -> 3.2.0`):**
  - Moved `scripts/eml_to_md.py` and `scripts/test_eml_to_md.py` from `dossier-project/scripts/` to `project-wiki/scripts/` and updated docstrings to `project-wiki`.
  - Created `references/communication-ingest.md` owning the generic, host-neutral `.eml` / mailbox thread-ingest contract (one note per thread, `YYYYMMDD <Title>.md` from first message `source_date:`, forwarded messages via `--no-header`, Hard Rule 5 growing-thread regeneration, `eml_to_md.py` usage, immutable original `.eml` archive, SHA-256 attachment matching, `messages:` dedup, mailbox-without-export, and pitfalls).
  - Updated `assets/template-turbovault.yaml`, `SKILL.md` (Standalone Git-vault defaults, Hard Rule 5, Workflows, Scripts, Verification), and `references/ingest-and-compile.md` so `sources/communication` stays out of `immutable:` uniformly across all host project types without `dossier-project`/`product-project` leakage.
- **`dossier-project` (`4.4.0 -> 4.5.0`):**
  - Removed `scripts/eml_to_md.py` and `scripts/test_eml_to_md.py` (now owned by `project-wiki`).
  - Slimmed `references/correspondence.md` to dossier-specific workflow concerns (selective mail intake vs. Case `## Log`, mandatory Case link-on-ingest `W4`, `cases/activities/` thread distillation, agent-authored drafts in `cases/artifacts/`, dispatch, and authority/register channels), delegating generic `.eml` conversion and thread mechanics to `project-wiki/references/communication-ingest.md` and `project-wiki/scripts/eml_to_md.py`.
  - Updated `SKILL.md`, `references/case-and-dossier-workflow.md`, and `references/init-project.md` to align with `project-wiki` ownership.
- **`product-project` (`2.6.0 -> 2.7.0`):**
  - Updated `SKILL.md` and `references/case-and-product-workflow.md` (§4) so `.eml` thread ingest is delegated to `project-wiki` (available in `product-project` too), while formal letter drafting, authority channels, and counterparty reviews stay in `dossier-project`.

## Conceptual Deltas

- **Host-neutral `sources/communication/` immutability:** Growing communication threads are a property of `sources/communication/`, not of `dossier-project`. Keeping `sources/communication` outside `.turbovault.yaml` `immutable:` universally removes host-type branching and prevents host leakage into `project-wiki`.
- **Clean companion boundary:** `project-wiki` owns all raw source conversion and schema mechanics (including `eml_to_md.py` and thread regeneration); host skills own Case link-on-ingest, selective intake against Case logs, thread distillation into `cases/activities/`, and outgoing deliverable drafting.

## Verification

- `project-wiki` `python3 -B scripts/test_eml_to_md.py`: 4 tests passed (`OK`).
- `product-project` `python3 -B scripts/test_render_tasks_digest.py`: 25 tests passed (`OK`).
- `dossier-project` `python3 -B scripts/test_render_tasks_digest.py`: 4 tests passed (`OK`).
- Package audit (`audit-skill-library.py skills --json`): 0 errors and 0 warnings across `project-wiki`, `product-project`, and `dossier-project` (8 pre-existing warnings in unrelated skills).
- Declaration audit (`audit-skill-declarations.py --strict`): 0 collisions, 0 local overrides, 0 overlaps for `project-wiki`, `product-project`, and `dossier-project` (full `--strict` run flags pre-existing unrelated profile override/overlaps).
- Hermes authoring linter (`lint_skill`): `[]` (0 findings) on `project-wiki`, `product-project`, and `dossier-project`.
- Optional portability check (`skills-ref`): not run (`uvx` not installed on this host).
- Independent `agy` (`Gemini 4 Neon (Medium)`) review (`3fbf7ba7-3997-4f21-9d93-fe275f972884`): verdict `ready to publish`; anonymized pre-existing comment email address (`F-01`) in `project-wiki/scripts/eml_to_md.py:44`, re-verified `test_eml_to_md.py` (`4/4 OK`), approved as `reviewed` by the user.
