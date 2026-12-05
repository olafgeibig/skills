---
change_id: 20261204-turbovault-4.2-surface
date: 2026-12-04
branch: edit/20261104-chores-and-bugs
status: reviewed
ticket: EKBT-021
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-009 Chores and Maintenance.md"
affected_skills:
  - turbovault-use (0.22.0 -> 0.23.0)
  - project-wiki (2.0.0 -> 2.0.1)
---

# 2026-12-04 — turbovault-use 0.23.0: TurboVault 4.2.0 surface

## Goal

Bring `turbovault-use` in line with the measured TurboVault 4.2.0 tool surface after the shared-binary upgrade (EKBT-021), with concise discovery hints for Hermes Tool Search rather than copies of the MCP manuals.

## Summary

- Bumped `turbovault-use` to 0.23.0 and added a short 4.2.0 discovery section to `SKILL.md`.
- Updated mutation guidance for returned hashes, link-safe delete/move defaults, `move_file` confirmations, create-only batch semantics, and deprecated `batch_execute.changes`.
- Updated search/graph guidance for `paths`, match locations, lexical `find_similar`, broken rows in `links`, `validate_vault` checks, and depth-invariant `vault_health`.
- Updated audit/rollback guidance for `transaction_id`, Git-backed history, chain status, and new confirmation gates.
- Updated configuration guidance for 4.2.0 `is_default` selection, missing-vault startup behavior, `add_vault` overlap checks, and the owner-created `.turbovault.yaml` knowledge-base policy. Corrected the cache model: configured vaults take their configured settings on every start; only runtime-added vaults and the active pointer persist.
- Kept `probe-config.py` guidance version-correct and made its live tests accept both 4.2.0 and older `is_default` behavior.
- Addressed independent review findings: Git `commit_outside_edits` behavior, `operation_id` versus `transaction_id` on Git vaults, 4.2.0 `edit_note` whitespace-only warnings, and version-scoped `MOVE` rollback limits. The targeted re-review confirmed F1–F6 fixed with no new findings.
- Tier-2 grounding iterated on the KB fact and finished at 100% true after the missing 4.2.0 SQL/HeadingRef probes and cache semantics were recorded in the verification activity; the fact is `grounded`, with human review still required for `reviewed`.
- Carried the joint `project-wiki` 2.0.1 package: the version-neutral fact rule is this ticket's part; the `analyze_grounding` caveat is EKBT-016's part and is recorded separately in `changes/20261204-analyze-grounding-wikilinks.md`. The same pass removed the stale `.turbovault.yaml` source-folder condition from that caveat. Both changes live in the same working tree and the same version bump.
- Post-completion correction: rewrote `TurboVault Platform Capabilities` as version-neutral base knowledge (scope 4.2.0), removed upgrade deltas and release-notes citations, and simplified it to platform capabilities only. The fact passed grounding with no false, null, or process-knowledge claims and was reviewed again on 2026-12-04.

## Conceptual deltas

- The tool count is no longer the migration signal: 4.1.0 and 4.2.0 expose the same 50 visible tools in this profile, but 34 descriptions and 46 input schemas changed, and four MCP prompts were added.
- Hash preconditions now chain through write responses, not only full reads.
- Direct-backend deletes and moves are link-safe by default; the old `force: true` / `update_backlinks: false` defaults are version-specific history.
- `audit_log` and rollback are no longer Direct-only; Git commits and `transaction_id` are first-class rollback units.
- `.turbovault.yaml` is a per-vault owner policy, distinct from the server `--config` YAML; it gates conventions and immutable folders.

## Verification

- `python3 scripts/test_turbovault_scripts.py`: 17 tests passed.
- `scripts/probe-config.py` against `zeus.yaml` and `bosch.yaml`: clean-start 4.2.0, expected vaults and 50 tools.
- Isolated 4.2.0 fixture regression: 28/28 checks passed (hash chaining, exact-edit refusal, direct delete/move defaults, `move_file` defaults, frontmatter preservation, batch create-only, search fields, `validate_vault` checks, depth-invariant health, transaction rollback).
