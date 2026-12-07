---
change_id: 20261205-ekb-013-empirical-knowledge
date: 2026-12-05
branch: edit/ekb-013-claim-layer
status: reviewed
baseline: project-wiki 3.0.0 (EKBT-010)
ticket: EKBT-011
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-013 Project-Wiki Claim Layer Empirical Knowledge and Precise Citations.md"
affected_skills:
  - project-wiki (3.0.0, primary)
  - product-project (2.5.0, compatibility sync)
  - dossier-project (4.1.1, compatibility sync)
---

# 2026-12-05 — project-wiki 3.0.0: Empirical Knowledge from Case Activities (EKBT-011)

## Goal Statement

Empirical measurements, telemetry, and local code inspections recorded in `cases/activities/` remained trapped outside `knowledge/claims/` or forced verbose log duplication into `sources/` because `Hard Rule 4` did not admit `cases/activities/` sections and lacked an immediate `Activity → KB State-Delta` trigger, expedited empirical grounding, and `superseded` activity cascades. This change implements `EKBT-011` (`2nd` of `3` under reviewed `EKB-013 CON`).

## Summary

Implemented `EKBT-011` across `project-wiki`, `product-project`, and `dossier-project`:

1. **`Hard Rule 4` Empirical Activity Clause (`skills/project-wiki/SKILL.md`):** Admitted `cases/activities/` sections (`**Empirical:**` citations under `## Citations`, or host-designated evidence notes in non-case hosts such as `cs-project`) strictly bound to three admissibility criteria: (a) reproducible command, script, or local repository file + line range; (b) execution timestamp + tool/host/account context; (c) verbatim observed output/exit codes. Empirical activity citations contribute toward `evidence_quality` (`medium` alone or on 1+1 composite claims; `high` with independent external/official confirmation). Added explicit boundary rule excluding interpretations, hypotheses, and design recommendations from empirical evidence, and extended Hook #3 (`External supersession hook`) for `status: superseded` empirical activities.
2. **Immediate `Activity → KB State-Delta` Trigger & Provenance (`skills/project-wiki/references/ingest-and-compile.md`):** Added `Activity → KB State-Delta Update Trigger` so admissible empirical observations resolving gaps, superseding estimates, or contradicting `reviewed` claims immediately invoke 4-Way Delta-Compile without waiting for Case close, citing `**Empirical:** [[<Activity>#<Section>]]` directly in body `## Citations` plus optional supporting sources (zero frontmatter `sources:` or `source_count:`; machine provenance recorded via Block-YAML `generated` / `verified[]` with `by: agent`).
3. **Expedited Tier-2 Grounding & `Check 7` / `Check 2b` Cascades (`skills/project-wiki/references/verify-and-lint.md`):** Added `Expedited Tier-2 Grounding (Empirical Activity Citations)` (admissibility + boundary check, verbatim measurement check, programmatic arithmetic recomputation, derived `evidence_quality` weakest-link check, zero external web search required, `unverified → grounded` / `draft → stable` transition) and extended Check 7 (plus Hook #3 handoff and Core-scoped standalone claims + facts outgoing-link check across all `evidence_quality` levels) so `status: superseded` empirical activities cascade `review_state: stale` onto dependent `knowledge/claims/` and affected parent `knowledge/facts/` hubs.
4. **Host Readiness & Check 2b Sync:** Cross-referenced the immediate empirical `State-Delta` trigger across `product-project` (`SKILL.md`, `references/case-and-product-workflow.md` §5) and `dossier-project` (`SKILL.md`, `references/case-and-dossier-workflow.md` §5), and extended `Check 2b` (`P10` in `product-project/references/verify-and-lint.md`, `W5` in `dossier-project/references/verify-and-lint.md`) to scan `cases/activities/` with `LOWER(COALESCE(status, '')) = 'superseded'`.

## Verification

- **Isolated Expedited Tier-2 Grounding (`vault="dev-project"`):** Verifier subagent (`98ac034f`) verified updated `CLM-004` (`6/6` `true`) and `CLM-006` (`6/6` `true`, arithmetic `200 / 1.32 = 151.52h`, `200 / 2.73 = 73.26h`, `200 / 0.08 = 2500.00h`, HeadingRefs `sections_matched: 1`) against `DEV-001` activity sections (`status: current`) without duplicating logs into `sources/`. *(First verifier run surfaced missing account-context citation on `CLM-004` and a heading/parenthetical scope gap on `CLM-006`, both resolved before re-verification.)*
- **Fault-Tests (`vault="dev-project"`, reverted clean afterwards):**
  1. Non-empirical recommendation claim (`CLM-998`) evaluated by isolated verifier (`a406d490`) returned `FAIL` (`0/3` `true`, `3/3` `false` via empirical boundary rule).
  2. Temporary `status: superseded` empirical activity citing test (`CLM-999`) verified via `Check 2b` SQL + `get_links(incoming)` + `Review Queue` parity (`19/19` rows) before temporary fault-test files were removed.
- **Post-cleanup `dev-project` health:** `validate_vault` (`0` errors/warnings), `okf_validate` (`41/41` conformant), `graph_report(kind="broken_links")` (`0` broken links), `query_base("Claims")` (`14/14` rows), broadened Check 7 SQL (`17/17` claims + facts) and bulk `links` query (`110` rows: `50` `HeadingRef` + `60` `WikiLink`) verified, later re-confirmed after Option B and `evidence_quality` + `## Citations` schema refinement (`sources IS NULL` and `source_count IS NULL` on `41/41` files, `51/51` `HeadingRef` `is_valid: true`, `17/17` `by: agent` in Block-YAML).
- **Antigravity `'Gemini 4 Neon (Medium)'` Review:** Run 1 (`.agy-review/ekbt-011-r1/`) returned `READY` (`0` Critical, `0` High, `1` Medium `F-01`, `1` Low `F-02` — both fixed); Run 2 (`.agy-review/ekbt-011-r2/`) confirmed both fixes and returned `READY` (`0` Critical, `0` High, `0` Medium, `1` Low `F-01` bulk-links count `74` vs. `110` — fixed).
- **Skill audits & unit tests:** `audit-skill-library.py` (`0` errors; `0` warnings on `project-wiki`, `product-project`, `dossier-project`), `audit-skill-declarations.py --strict` (`0` collisions/overrides), Hermes `lint_skill` (`[]` on all three), `product-project` `test_render_tasks_digest.py` (`25/25` OK), `dossier-project` tests (`8/8` OK).
