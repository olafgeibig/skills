---
change_id: 20261205-ekb-013-precise-citations
date: 2026-12-05
branch: edit/ekb-013-claim-layer
status: draft
baseline: project-wiki 3.0.0 (EKBT-010 + EKBT-011)
ticket: EKBT-012
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-013 Project-Wiki Claim Layer Empirical Knowledge and Precise Citations.md"
affected_skills:
  - project-wiki (3.0.0, primary)
  - product-project (2.5.0, encapsulation sync)
  - dossier-project (4.1.1, encapsulation sync)
---

# 2026-12-05 — project-wiki 3.0.0: Section-Anchored Citations & Spot-Check Briefings (EKBT-012)

## Goal Statement

Human approval (`grounded → reviewed`) previously required inspecting up to ~10 full raw source notes per Fact, lacked an explicit rule against circular secondary evidence and `sources/online/` line-range drift, and had no Check 13 rule separating multi-section heading anchors from short single-section raw notes or plain-heading `read_note(heading_equals=...)` matching. In addition, host workflow skills (`product-project`, `dossier-project`) duplicated `project-wiki` schemas, Base views, and epistemic state-transition details across their references instead of delegating strictly through `project-wiki`'s four Host-Routing Hooks. This change implements `EKBT-012` (`3rd` of `3` under reviewed `EKB-013 CON`) and enforces strict `project-wiki` ↔ host skill encapsulation.

## Summary

Implemented `EKBT-012` in `project-wiki` plus strict host encapsulation across `product-project` and `dossier-project`:

1. **`Hard Rule 3` Section-Anchored `## Citations` & Derived `evidence_quality` (`skills/project-wiki/SKILL.md`):**
   - Unified the body section heading to **`## Citations`** across both claims and facts (matching OKF / TurboVault `analyze_grounding` `# Citations`), using typed citation bullet prefixes (`**Empirical:**`, `**Primary Official:**`, `**Primary Report:**`, `**Community:**`, `**Project Context:**`, with optional clarifying parentheticals) and section-anchored default `[[<Raw Source or Activity>#<Heading>]] — "<1–2 line verbatim quote>"` (or `[Title](url)` externally). Kept `#Heading` anchors plain without inline Markdown backticks for TurboVault `read_note(heading_equals=...)` parity.
   - Added the **short single-section raw-source exception** (`sources/online/` or `sources/braindumps/` lacking `##` H2+ subsections may cite `[[Source]] — "<quote>"` directly without synthetic `#H1` anchors, preserving `immutable:` on `sources/`), and restricted `L<start>–L<end>` anchors strictly to `sha256:`-pinned immutable local files or pinned commits.
   - Derived orthogonal **`evidence_quality: high | medium | low`** directly from `## Citations` without a duplicate `source_count:` frontmatter counter: **`high`** (`>= 2` independent primary, official, or empirical sources, never circular copies), **`medium`** (`1` authoritative primary/official source OR an uncorroborated empirical measurement alone, including `1+1` composite claims), **`low`** (`1` informal/community/secondary report or circular copies). Codified the **weakest-link rule** across unequal input levels and strict orthogonality of `review_state: disputed` + `open_contradictions:` + `### CTR-xx`.
2. **Standardized Spot-Check Briefing, `"Weak Claims"` View & Granular Promotion (`skills/project-wiki/references/verify-and-lint.md` §4a & `template-knowledge.base`):**
   - Added `### 4a. Standardized Grounding Spot-Check Briefing (grounded → reviewed)` specifying an ephemeral risk-ordered compact chat table (`Claim | Quality | Verbatim Spot-Check | Action`, ordered `disputed` (`open_contradictions > 0` Blocker first, optional detail bullet below table) → `low` → `medium` → `high`, 1–2 line verbatim quotes) targeting 1–2 minute human sign-off alongside `Knowledge <X>.base` (`"Weak Claims"` view filtering `evidence_quality == "low"` or `review_state == "disputed"` or `open_contradictions > 0`).
   - Documented exact granular promotion mechanics upon explicit human approval (`review_state: grounded → reviewed`, `status: stable`, `reviewed_on: YYYY-MM-DD`, append Block-YAML `by: "human:<id>"` + `at: "YYYY-MM-DDTHH:MM:SSZ"` to `verified[]`, preserving independent parent Fact `review_state` under `Option A`, with strict prohibition on agent self-approval).
3. **Updated `Check 13` & `Check 6` (`skills/project-wiki/references/verify-and-lint.md`):**
   - Added plain-heading / zero-backtick enforcement and `read_note(heading_equals=...)` (`sections_matched == 1`) parity check.
   - Enforced `#Heading` coverage on multi-section (`##`+) raw/activity targets while exempting short single-section raw sources lacking `##` headings, and flagged standalone `L<start>–L<end>` anchors without a `sha256:`-pinned local target.
   - Updated Check 6 and Base templates for `evidence_quality IN ('high', 'medium', 'low')` and explicit retired-key hygiene (`source_count IS NOT NULL`).
4. **Strict Host ↔ `project-wiki` Encapsulation (`project-wiki`, `product-project`, `dossier-project`):**
   - Aligned `project-wiki` Hook #3 (`External supersession hook`) so host Check 2b (`P10` in `product-project`, `W5` in `dossier-project`) simply detects `superseded | rejected | deprecated` items inside `backlog/decisions/` and `cases/activities/` and hands those hit paths directly to `project-wiki` Check 7, without repeating `knowledge/claims/`, `review_state: stale`, or `status: stable` mechanics in the host skills.
   - Stripped duplicated `project-wiki` internal enums (`review_state`, `evidence_quality`, `raw_type`, `conversion_status`, `source_kind`), internal Base view lists (`Review Queue`, `Weak Claims`), Hard Rule 4's three criteria, and wiki migration schema enumerations from `skills/product-project/` (`SKILL.md`, `assets/project-AGENTS.md`, `references/{verify-and-lint.md,case-and-product-workflow.md,init-project.md,backlog.md}`) and `skills/dossier-project/` (`SKILL.md`, `assets/project-AGENTS.md`, `references/{verify-and-lint.md,case-and-dossier-workflow.md,init-project.md,backlog.md,correspondence.md}`), preserving host-owned workflow checks (`P4`/`W4` communication Case link-on-ingest, `cases/artifacts/` `## Citations` / `## Quellen`, Legacy `v3.0.x` Guard, and `.eml`-to-`template-raw.md` thread field mappings).

## Verification

- **`Check 13` live audit (`vault="dev-project"`):**
  - `links` query (`link_type = 'HeadingRef'`, excluding `archive/`): `51/51` `HeadingRef` edges `is_valid: true` (`26` distinct `(target, heading)` pairs across `CLM-001`..`CLM-014` and parent Fact), `0` anchors containing inline backticks, `0` bare non-section raw citations across all `12` multi-section (`>= 2` H2+) raw sources, and `0` `L<start>–L<end>` anchors on mutable `sources/online/`.
  - `read_note(heading_equals=...)` across all `26/26` distinct cited `(target_path, heading)` pairs returned `sections_matched: 1` (`100 %`).
- **Dry-run Grounding Spot-Check Briefing (`vault="dev-project"`, non-mutating):** Rendered risk-ordered table for `Google Colab GPU Tiers and Observed Compute Unit Burn Rates` (`CLM-005` `low` → `CLM-004`/`CLM-006` `medium` → `CLM-001`/`CLM-002`/`CLM-003` `high`) with verbatim 1–2 line quotes matching `## Citations` (after aligning `CLM-001` Empirical Account anchor to `#Results Matrix (2026-12-04 11:18–11:21 CET)` and `CLM-005` historical `@Nouran100` anchor to `#Issue Report (@Nouran100, 2026-10-29)`); zero self-approval mutations performed (`CLM-001`..`CLM-014` remain `grounded`, empty `reviewed_on: ""`). Actual human sign-off (`grounded → reviewed` with `human:<id>`) remains awaiting user confirmation in review.
- **Vault health & `evidence_quality` + `## Citations` alignment (`vault="dev-project"`):** `validate_vault(checks=["sources", "stale", "lifecycle", "links", "frontmatter"])` (`passed: true`, `0` errors/warnings), `okf_validate` (`41/41` `conformant: true`), `graph_report("broken_links")` (`0` broken links), `query_base("Knowledge Colab.base", view="Review Queue")` (`17/17` rows), `query_base("Knowledge Colab.base", view="Claims")` (`14/14` rows), `query_base("Knowledge Colab.base", view="Weak Claims")` (`1/1` row: `CLM-005`), `evidence_quality` breakdown (`7` `high`, `6` `medium`, `1` `low`), uniform `sources IS NULL` & `source_count IS NULL` (`0` non-null rows across `41` files), `generated['by']` / `verified[0]['by'] = 'agent'` across all `17/17` claims+facts, and `analyze_grounding` on `CLM-001` (`has_citations: true`, `citation_count: 2`, no duplicate `sources[]` counting).
- **Antigravity `'Gemini 4 Neon (Medium)'` Review:** Run 1 (`.agy-review/ekbt-012-r1/`) through `.agy-review/ekb-013-quality-r2/` all converged to `READY` (`0` findings); Post-Encapsulation Review converged cleanly (`ekb-013-encapsulate-r1` fixed `F-01` + 2 nits → `ekb-013-encapsulate-r2` `PASS (APPROVED)`: `0` Blockers, `0` Majors, `0` Minors, `0` Nits; `0` `rg` leaks; `0` duplicate/glitched lines).
- **Skill audits, Hermes linter & unit tests (post-encapsulation):** `audit-skill-library.py` (`24 skills, 0 errors`; `project-wiki` `169` lines / `ok`, `product-project` `142` lines / `ok`, `dossier-project` `149` lines / `ok`), `audit-skill-declarations.py --strict` (`0` collisions, `0` overrides), Hermes `tools.skill_linter.lint_skill` (`[]` on all 3 `SKILL.md` files), `product-project` `test_render_tasks_digest.py` (`25/25` OK), `dossier-project` tests (`4/4` + `4/4` OK).
