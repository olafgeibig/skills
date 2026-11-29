---
change_id: 20261126-dossier-project-knowledge-case-cohesion
date: 2026-11-26
branch: edit/dossier-project-knowledge-case-cohesion
status: draft
affected_skills:
  - dossier-project (0.7.0 -> 1.0.0)
---

# Change: Knowledge Base, Case Separation & Cross-File Cohesion (`dossier-project`)

## Goal Statement

Major structural refactor of `dossier-project` to improve data cohesion and navigability across the file layout and relationships:

- Introduce a proper **Knowledge Base** layer so durable project knowledge (including master data) is cleanly separated from temporary case-file knowledge.
- Introduce a **stable ID** scheme linking related files across folders and layers.
- Rework the directory layout, note relationships, templates, references, and validation scripts accordingly.

*(Scope and detailed design to be elaborated in `projects/hermes-agent/drafts/draft-dossier-project-knowledge-case-cohesion.md` and updated here as decisions settle.)*

## Summary

- **Status:** Skill `dossier-project` `1.0.0` implemented and verified on `edit/dossier-project-knowledge-case-cohesion` (`selftest.py` green, `lint_skill` `[]`, `audit-skill-library.py` 0 errors / 0 warnings, 172 lines). Next: inventory and migrate `projects/erbe-dieter` as live burn-in before final review.
- **Implemented in `skills/dossier-project/` (`0.7.0 -> 1.0.0`):**
  - `SKILL.md`: rebuilt from 241 → 172 lines around the two-layer model (`knowledge/` timeless vs. `cases/`/`activities/`/`artifacts/` case-bound), flat Jira-style `case_id`, streamlined dossier anatomy, 6-section case anatomy (`open | active | blocked | closed`), human review gate, export-ready artifacts, archive isolation, and `check.py` / SQL verification.
  - `assets/`: updated `project-AGENTS.md` (`case_prefix:`), `template-dossier.md`, `template-case.md`, `template-document.md`, `template-extract.md`, `template-research.md`, `template-analysis.md`, `template-masterdata.md`, `template-artifact.md`; added `template-moc.md`, `template-fact.md`, `template-activity.md`; deleted obsolete `template-event.md`.
  - `references/`: updated `triage.md`, `masterdata.md`, `correspondence.md`, `close-case.md`, `validate.md`, `init-project.md`, `migrate-existing-project.md`, `search.md`; added `archive.md`.
  - `scripts/`: rewrote `check.py` for v1.0.0 shape, `case_id`/prefix, masterdata `class:`, review/superseded gates, checkbox bans, export-ready `artifacts/`, Case `## Log` & Dossier `## Fälle` completeness, and `archive/` isolation (retired `--rebuild`); updated `search.py` (default `archive/` exclusion + `--include-archive`, v1.0 types/statuses); rebuilt `selftest.py`.

## Conceptual Deltas (Input for Concept Documentation Update)

- **Two-layer layout:** `knowledge/` (`raw/`, `distilled/`, `kb/` + `KB Log <X>.md`, `masterdata/`) separates timeless knowledge from case-bound work (`cases/`, `activities/raw/`, `activities/`, `artifacts/`) plus hard-isolated `archive/`.
- **Originals stay where they arrived:** baseline documents without a case go to `knowledge/raw/`; case arrivals stay in `activities/raw/` (no `<CASE-ID>` filename prefix) and are cited in the `Quellen:` footer from `knowledge/distilled/` or `knowledge/kb/`.
- **Flat scalar IDs (`dossier_id` & `case_id`):** `case_prefix` (2–6 uppercase chars, e.g. `ERBDI`) declared in `AGENTS.md`; dossiers carry `dossier_id: "<PREFIX>-D<NN>"` (readable filename without ID prefix); cases carry `case_id: "<PREFIX>-<NNN>"` and scalar `dossier_id:` (filename `<CASE-ID> <Title>.md`); `activities/` carry `<CASE-ID> YYYY-MM-DD <Title>.md` (`type: extract | research | analysis | note`, analogous to `knowledge/distilled/` + `note`, no `status:`); `artifacts/` carry `<CASE-ID> <Title>.md` (`status: draft | final`).
- **Hub anatomy:** Cases use `Stand`, `Kontext & Grundlagen`, hand-maintained `Log`, `Ergebnisse`, numbered `Ziel & Abschlusskriterien` (no checkboxes), and reverse-chronological `Aufgaben` (`status: open | active | blocked | closed`). Dossiers drop `## Stand` and `## Aufgaben` in favor of a short H1 intro, hand-maintained `## Fälle` (`### Aktiv` / `### Abgeschlossen`), `## Grundlagenwissen`, and key-only `## Dokumente`.
- **Lean frontmatter, review gate & no `superseded`:** `fact` and `knowledge/distilled/` record sources once in the trailing `Quellen:` footer (no `sources:` frontmatter array; only export-ready `artifacts/` keep optional frontmatter `sources:`). `fact` status simplifies to `draft | reviewed | disputed` (`reviewed` requires `reviewed_on`); `superseded`/`superseded_by` are dropped — obsolete items move directly to `archive/` (tag `archived`, zero active inbound links). `check.py --rebuild` is retired in favor of read-only `--report` / `--audit` plus TurboVault SQL.
