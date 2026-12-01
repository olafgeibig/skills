---
change_id: 20261130-ekb-005-three-pillar-layout
date: 2026-11-30
branch: edit/ekb-005-three-pillar-layout
status: reviewed
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-005 Three-Pillar Project Layout, Status Discipline, and Knowledge Base Views.md"
affected_skills:
  - dossier-project (2.2.0 -> 3.0.0)
  - product-project (0.5.0 -> 1.0.0)
---

# Change: EKB-005 Three-Pillar Layout (`sources/` · `knowledge/` · `cases/`), Root `Knowledge .base` Views, Draft-Free Artifacts & Slim Case Hubs

## Goal Statement

Implement the approved `EKB-005` (`medium` flow: `Case → Concept → Spec`) structural and operational upgrade across `dossier-project` (`v2.2.0 → v3.0.0`) and `product-project` (`v0.5.0 → v1.0.0`), leaving status-transition overhaul deferred to the upcoming unified `backlog.md` concept.

## Summary

- **`dossier-project` (`2.2.0 → 3.0.0`):**
  - `SKILL.md` + all 8 `references/` + `assets/`: Reorganized into three pillars:
    1. `sources/` (`raw/{documents, articles, papers, communication}` + `derived/` replacing `knowledge/raw/`, `activities/raw/`, and `knowledge/distilled/`), with DMS vs. research separation, `case_id:` strictly required on `sources/raw/communication/` (forbidden on `documents/`/`articles/`/`papers/`/`derived/`), selective mail intake, and `communication/` excluded from unprocessed-`raw/` KB lint.
    2. `knowledge/` (`facts/` replacing `kb/` + `masterdata/`), restoring `knowledge/` as the high-trust curated store.
    3. `cases/` (`<CASE-ID> <Title>.md` slim MoC/aggregation hubs + `cases/activities/` + `cases/artifacts/`).
  - Replaced mandatory `KB Log <X>.md` with root `Knowledge <X>.base` (`assets/template-knowledge.base`: `Review Queue`, `Facts`, `Masterdata`, live-verified against TurboVault `4.1.0` `query_base` using scalar `filters:` strings), keeping `KB Log <X>.md` strictly optional via `AGENTS.md` (existing logs moved to `knowledge/facts/KB Log <X>.md` with history untouched unless archived by user choice).
  - Banned `Draft`/`Entwurf`/`WIP`/`Final` tokens from `cases/artifacts/` filenames; tightened `Tasks`/`Aufgaben <X>.md` regex to `^projects\/<x>\/cases\/[^\/]+$` (`template-task-hub.md`, `init-project.md`, `verify-and-lint.md`); added `AND type = 'case'` on `cases/` hub queries and `AND type != 'case'` on Child→Case completeness; clarified `links`-table resolved-edges-only limit (`graph_report(kind="broken_links")` for Check 12); renamed `template-distilled.md` → `template-derived.md`; updated `references/init-project.md` with full `0.x`/`1.0.0`/`2.x → 3.0.0` migration procedure.
- **`product-project` (`0.5.0 → 1.0.0`):**
  - `SKILL.md` + all 6 `references/` + `assets/`: Applied the identical three-pillar layout (`cases/product/` nested alongside `cases/activities/` and `cases/artifacts/`), root `Knowledge <X>.base` (`scope`, `status`, `open_contradictions`, `as_of`, `updated`), optional `KB Log`, `Draft`/`Entwurf`/`WIP`/`Final`-free `cases/artifacts/` filenames, slim case hubs, strict `^projects\/<x>\/cases\/[^\/]+$` Tasks regex (`template-utility.md`, `init-project.md`, `verify-and-lint.md`), project-wide `query_tasks` sweep, `AND type = 'case'` / `AND type != 'case'` SQL scoping, `rejected`-case `sources/raw/communication/` isolation (`archive-and-revise.md`), `## Related` see-also review-gate parity (`SKILL.md`, `template-fact.md`, `ingest-and-compile.md`), `template-distilled.md` → `template-derived.md` (without `## Aufgaben`), and `0.x → 1.0.0` migration procedure in `references/init-project.md`.
- **Repo hygiene:** Added `.agy-review/` to `.gitignore`.

## Conceptual Deltas

- **Three-pillar trust & evidence separation:** Separates immutable inputs (`sources/raw/`) and derived syntheses (`sources/derived/`) from high-trust curated knowledge (`knowledge/{facts,masterdata}`) and encapsulated case work (`cases/{activities,artifacts,product}`), eliminating premature timeless-vs.-case intake splits.
- **DMS vs. research vs. communication routing under `sources/raw/`:** Keeps DMS-backed personal/business documents (`documents/`) separate from external literature (`articles/`, `papers/`) and case-bound threads/transcripts (`communication/` with required `case_id:`).
- **Live `.base` views over write-only logs:** Uses root `Knowledge <X>.base` (`query_base`) for review queues and inventories alongside TurboVault `audit_log` / Git history instead of mandatory `KB Log <X>.md` churn.
- **Slim case hubs & draft-free artifact filenames:** Case files act as concise MoC/aggregation hubs while lifecycle state stays purely in YAML `status:` (never in `cases/artifacts/` filenames).
