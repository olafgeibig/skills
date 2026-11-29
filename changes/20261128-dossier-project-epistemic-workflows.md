---
change_id: 20261128-dossier-project-epistemic-workflows
date: 2026-11-28
branch: edit/dossier-project-epistemic-workflows
status: draft
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-002 Epistemic Dossier Project.md"
affected_skills:
  - dossier-project (1.0.0 -> 2.0.0)
---

# Change: Upgrade `dossier-project` to `v2.0.0` (Epistemic Workflows, N:M Dossiers & TurboVault-Native Lint)

## Goal Statement

Upgrade `dossier-project` from interim checkpoint `v1.0.0` (commit `924d0cc`) to breaking release `v2.0.0` per `EKB-002 SPEC Epistemic Dossier Project`, aligning terminology, unified body `## Citations` / `## Quellen` provenance, topic-first `kb/fact` compilation, calibrated review gates, `grill-me` onboarding, mid-case `Promote to KB` + close-time `State-Delta-Compile`, two-tier epistemic verification (`delegate_task`), and 100% TurboVault-native lint & retrieval with `product-project` (`v0.3.1`), while retiring `scripts/check.py`, `scripts/search.py`, and `dossier_id:` (enabling N:M Case↔Dossier membership via `topics:` + `## Cases`/`## Fälle`) and preserving `dossiers/`, `correspondence.md` (`scripts/eml_to_md.py`), `masterdata` routing, and `blocked`/`closed` case lifecycles.

## Summary

Updated `/Users/olaf/work/agent-skills/personal/skills/skills/dossier-project` on branch `edit/dossier-project-epistemic-workflows`:

- **`SKILL.md`:** Rewrote and bumped `version: "2.0.0"` (~176 lines), standardized **Project Knowledge** / **Dossiers** / **Case Knowledge** framing, aligned 10 Hard Rules with `product-project v0.3.1`, retired `dossier_id:` and frontmatter `sources:`, added strict YAML `: `-quoting & English schema-value rules, and routed to 7 progressive-disclosure `references/`.
- **`references/` (7 target files; 6 legacy files deleted):**
  - `init-project.md` — merged `migrate-existing-project.md`, added read-only `0.x`/`1.0.0` → `2.0.0` migration assessment, and added §4 Project Knowledge Onboarding (`grill-me`).
  - `ingest-and-compile.md` (replaces `triage.md`) — 10-row triage table, immutable `raw/` with zero processing flags + `status: incomplete` guard, default direct `raw → kb` path, proactive pre-close superseding search on `knowledge/distilled/`, topic-first 4-way Delta-Compile, calibrated review gate, `> [!warning] Disputed` callout, horizontal `## Related` pass, and Tier-2 pre-review grounding checks.
  - `masterdata.md` — preserved `contact | asset | schedule` and authority → asset → service routing; updated validation from `check.py` to TurboVault flat SQL + `query_tasks`.
  - `case-and-dossier-workflow.md` (replaces `close-case.md`) — N:M `dossiers/` (`status: archived` stays in `dossiers/` while closed cases link it), 6-section case anatomy, `artifacts/` with clean H1 + bottom `## Citations`/`## Quellen`, mid-case `Promote to KB`, and close-time `State-Delta-Compile` with 3 closing modes (`resolved | abandoned | superseded`).
  - `correspondence.md` — preserved `.eml` workflow (`scripts/eml_to_md.py`) and authority-channel rules; aligned provenance on `## Citations`/`## Quellen` and `status: incomplete` for missing enclosures.
  - `archive-and-revise.md` (replaces `archive.md`) — added transition phase (`superseded` + callout), closed-case & archived-dossier retention rules, KB-cited `activities/raw/` protection, and SQL + search archive isolation.
  - `verify-and-lint.md` (replaces `validate.md` & `search.md`) — Part 1 Two-Tier Epistemic Verification (`mode: grounding` primary + dossier Primary-Evidence Rule, `mode: constraints` on demand, tri-state, Exhaustion Rule ban, $N=3$, isolated verifier, Tier-1 fallback, 3-level gates), Part 2 12-check flat-SQL TurboVault-native deterministic lint (incl. strict-YAML `type IS NULL` guard, `KB Log` exemption, `topics:`-based N:M symmetry, single-call `query_tasks` sweep) + Semantic Pass, and Part 3 TurboVault-Native Retrieval Playbook.
  - Deleted `triage.md`, `close-case.md`, `archive.md`, `validate.md`, `search.md`, and `migrate-existing-project.md`.
- **`assets/` (11 consolidated templates; 4 old templates deleted):** Added `template-distilled.md` (consolidating `extract`, `research`, `analysis`, `activity`) and `template-utility.md`; updated all remaining templates (`project-AGENTS.md`, `template-moc.md`, `template-task-hub.md`, `template-document.md`, `template-fact.md`, `template-masterdata.md`, `template-dossier.md`, `template-case.md`, `template-artifact.md`) with strict YAML `: `-quoting, zero `dossier_id:`/`sources:`, and unified `## Quellen` / `## Citations`. Deleted `template-extract.md`, `template-research.md`, `template-analysis.md`, `template-activity.md`.
- **`scripts/`:** Deleted `scripts/check.py`, `scripts/search.py`, and monolithic `scripts/selftest.py`; retained standalone `scripts/eml_to_md.py` and added focused `scripts/test_eml_to_md.py`.

## Conceptual Deltas

- **N:M Dossiers without `dossier_id:`:** Retired `dossier_id:` across all layers so `case_id:` is the sole identifier system; cases belong to ≥1 dossier via `topics:` mirrored symmetrically in each linked dossier's `## Cases` / `## Fälle` (verified via `topics:` ↔ `get_links` without body-mention false positives).
- **Unified epistemic core aligned with `product-project`:** Adopted **Project Knowledge** vs. **Case Knowledge**, bilingual EN/DE headings (English YAML schema), unified body `## Citations` / `## Quellen` (including trailing citations on `artifacts/`), full lifecycles (`incomplete`, `current`, `superseded`, `stale`, `disputed`), calibrated review gates, topic-first direct `raw → kb` compilation with horizontal `## Related` links, `grill-me` onboarding, mid-case `Promote to KB`, and grounding-first two-tier verification.
- **100% TurboVault-native lint & retrieval (retaining only `eml_to_md.py`):** Retired `check.py` and `search.py` in favor of 12 flat single-table SQL + `get_links` + `query_tasks` + `graph_report` checks (explicitly catching strict-YAML `type IS NULL` frontmatter drops and avoiding GlueSQL nested-subquery timeouts), plus a Semantic Pass and Retrieval Playbook.
