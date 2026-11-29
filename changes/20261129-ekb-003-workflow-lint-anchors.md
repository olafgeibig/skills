---
change_id: 20261129-ekb-003-workflow-lint-anchors
date: 2026-11-29
branch: edit/ekb-003-workflow-lint-anchors
status: reviewed
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-003 Product-Project Workflow and Lint Hardening.md"
affected_skills:
  - product-project (0.3.1 -> 0.4.0)
  - dossier-project (2.0.0 -> 2.1.0)
---

# Change: EKB-003 Workflow/Lint Hardening, `case_kind: medium`, Case `draft` Status, and Claim-Level Anchors

## Goal Statement

Implement `EKB-003` (`projects/epistemic-kb-projects/cases/EKB-003 Product-Project Workflow and Lint Hardening.md`, executed in `case_kind: medium` flow: `Case → Concept → Spec`), building directly on `EKB-001` (`changes/20261127-product-project-v0.2.0.md`) and `EKB-002` (`changes/20261128-dossier-project-epistemic-workflows.md`):

1. Harden `product-project` workflow (Tier-2 `CON-x` validation before `EVA`/`reviewed`) and TurboVault `4.1.0` lint (strict-YAML `COALESCE(type, '') = ''` check, all-scalar `: `-quoting, flat single-table SQL, and GlueSQL `COALESCE` null-safety).
2. Add `case_kind: medium` (`Case → Concept → Spec`, omitting separate `REQ` and `EVA`) to `product-project`.
3. Formalize `cases/` `status: draft` (crisp `draft` vs. `open` boundary, MoC `Draft Cases` / `Entwürfe`, zero tasks in `draft` cases) across `product-project` and `dossier-project`.
4. Specify opt-in local claim/contradiction heading anchors (`### CLM-xx <Short Title>` / `### CTR-xx <Short Title>` under `## Contradictions` / `## Widersprüche`, resolution lifecycle, trailing-space `HeadingRef` blast-radius SQL) and GlueSQL-safe scalar contradiction tracking (`open_contradictions:`) in `knowledge/kb/` `fact` notes.
5. Close the `[[Target#Anchor]]` integrity and basename-clash lint gap across `kb/fact` and `knowledge/masterdata/` with a 4-step 100% TurboVault-native check in both project skills (plus an upstream TurboVault follow-up proposal).

## Summary

- **`product-project` (`0.3.1 → 0.4.0`, 17 files):**
  - `SKILL.md`: Bumped to `0.4.0`, added strict-YAML `: `-quoting rule, extended `cases/` (`case_kind: simple | medium | complex`, `status: draft | open | active | done | rejected`), `knowledge/kb/` (optional integer `open_contradictions`), and `product/` (`medium` `Case → Concept → Spec`, optional `concept.reviewed_on`, `concept.status: draft | reviewed | evaluated`), updated Hard Rules 2 & 9, Validation (12 checks, flat SQL + `COALESCE`), and Pitfalls.
  - `references/case-workflow.md`: Documented `case_kind: medium`, `simple → medium → complex` promotion, `status: draft` vs. `open`, and MoC `Draft Cases` / `Entwürfe`.
  - `references/product-chain.md`: Documented `medium` (`CON → SPEC`) alongside `complex`, added mandatory Tier-2 pre-`EVA` / pre-review `CON` validation while `draft`, and scoped universal `evaluation` to `complex`.
  - `references/ingest-and-compile.md`: Added opt-in `### CLM-01 <Short Title>` / `### CTR-01 <Short Title>` heading anchors, append-only ID & title stability rules, trailing-space `HeadingRef` blast-radius SQL, `open_contradictions:` scoped disputes, and `### CTR-xx` resolution lifecycle (`## Contradictions` / `## Widersprüche`).
  - `references/verify-and-lint.md`: Added `CON` drafts to Default Tier-2 triggers (Part 1 §1); expanded Part 2 to 12 deterministic flat-SQL checks with GlueSQL `COALESCE` null-safety, bulk `links` shortcut, Check 1 (`COALESCE(type, '') = ''`), Check 4 (`draft` zero-task check), Check 5 (`COALESCE` gates incl. `medium` `concept`), Check 6 (`medium` vs. `complex` two-query check), Check 8 (`COALESCE(open_contradictions, 0) > 0`), and Check 12 (4-step `HeadingRef` integrity & basename-clash check using in-context `\n`/`[[` inspection and `sections_matched == 0`).
  - `assets/template-*.md` (all 12 templates): Quoted `description:` across all 12 templates; updated `template-case.md`, `template-concept.md` (incl. `reviewed_on: ""`), `template-spec.md`, `template-fact.md`, and `template-moc.md` (`### Entwürfe`).
- **`dossier-project` (`2.0.0 → 2.1.0`, 8 files):**
  - `SKILL.md`: Bumped to `2.1.0`, added `cases/` `status: draft`, optional integer `open_contradictions` on `kb/fact`, aligned Hard Rule 2, Validation (13 checks, `COALESCE` null-safety), and Pitfalls (`COALESCE` + zero tasks in `draft` cases).
  - `references/case-and-dossier-workflow.md`: Defined `status: draft` vs. `open` (zero `- [ ]` tasks, ≥1 dossier link) and `### Entwürfe` / `### Draft Cases` placement.
  - `references/ingest-and-compile.md`: Aligned opt-in `### CLM-01 <Short Title>` / `### CTR-01 <Short Title>`, stability/resolution lifecycle, and `open_contradictions:` verbatim with `product-project v0.4.0`.
  - `references/verify-and-lint.md`: Added GlueSQL `COALESCE` rule (Checks 1, 4, 6 incl. `COALESCE(status/type/class, '')`, and 9), allowed `draft` in Checks 5–6, enforced zero tasks in `draft` cases (Check 8), updated Check 9 (`COALESCE(open_contradictions, 0) > 0`), updated bulk `links` shortcut to include Check 13, and added Check 13 (`HeadingRef` anchor-integrity & basename-clash check).
  - `assets/template-{case,dossier,fact,moc}.md`: Updated `status: draft`, `### Entwürfe` / `### Draft` in `template-dossier.md` and `template-moc.md`, and `open_contradictions:` / `### CLM-xx` / `### CTR-xx` in `template-fact.md`.

## Conceptual Deltas

- **Three-tier `product-project` case workflow (`simple | medium | complex`):** `medium` (`Case → Concept → Spec`) eliminates redundant `REQ`/`EVA` ceremony for single-path enhancements while keeping `reviewed_on:` governance on `concept` and `spec` and realized-state `State-Delta-Compile` into `knowledge/kb/`.
- **Formal `cases/` `status: draft`:** Cleanly separates unprioritized backlog ideas (zero deliverables, zero tasks, `### Draft Cases` MoC section) from committed `open`/`active` cases across both project types.
- **Claim-level anchors & scoped disputes without a central ledger:** Opt-in `### CLM-xx <Short Title>` / `### CTR-xx <Short Title>` headings plus integer `open_contradictions:` enable exact `read_note(heading_equals=..., heading_level=3)` retrieval, trailing-space `HeadingRef` blast-radius SQL, and partial-dispute tracking without demoting unaffected `reviewed` claims.
- **GlueSQL `COALESCE` & TurboVault-native `HeadingRef` lint:** Prevents silent 0-row queries caused by GlueSQL's `TRUE OR NULL` evaluation and closes `HeadingRef` broken-anchor, cross-line unclosed-`[[`, and vault-wide basename-clash gaps without custom runtime Python scripts.
