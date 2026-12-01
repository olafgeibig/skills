---
change_id: 20261130-dossier-product-curator-sync
date: 2026-11-30
branch: edit/dossier-product-curator-sync
status: draft
affected_skills:
  - dossier-project (2.1.0 -> 2.2.0)
  - product-project (0.4.0 -> 0.5.0)
---

# Change: Clean Up `dossier-project` Curator Learnings & Sync Applicable Rules to `product-project`

## Goal Statement

1. Review and clean up the post-`2.1.0` curator/self-improvement additions in `dossier-project` (stripping domain/session/tool leakage and fixing structural placement).
2. Port the domain-neutral, applicable epistemic and workflow learnings to `product-project` (`0.4.0 → 0.5.0`).

## Summary

- **`dossier-project` (`2.1.0 → 2.2.0`):**
  - `SKILL.md`: Bump version to `2.2.0` (incorporating `af7446f` `document-review.md` and curator learnings).
  - `references/ingest-and-compile.md`: Restore `Resolution lifecycle for ### CTR-xx` as a normal bullet, promote **Cross-layer fan-out after any fact correction** to §5 (applying to all fact corrections, not just `CTR-xx`), replace German/session leakage (`Kurzfassung`, `Klärung <Name>`) with language-neutral phrasing, and explicitly protect immutable `raw/` originals and historical `## Log` entries.
  - `references/masterdata.md`: Strip domain/installation leakage (`PDL`, `Bewohnerservice`, `Mobil`, `google-mcp-use`, `search_threads(view="THREAD_VIEW_IDS_ONLY")`, `get_thread`) in `## Assembling a Contact Entry` while keeping the evidence-based contact-assembly workflow and OCR-vs.-signature pitfall.
  - `references/verify-and-lint.md`: Align Check 5 (`Case ↔ Dossier`) with `case-and-dossier-workflow.md` (`read_note(heading_equals=...)` confirmation under `## Cases` / `## Fälle`); retain `web_extract` and parallel Tier-2 verifier batching.
- **`product-project` (`0.4.0 → 0.5.0`):**
  - `SKILL.md`: Bump version to `0.5.0`; harden Rule 4 (recompute numeric claims/criticisms programmatically, including inherited draft artifacts/notes).
  - `references/verify-and-lint.md`: Align Part 1 §2 Primary-Evidence Rule with draft re-derivation; add `web_extract` read-only external citation access and **Parallel batches** to Part 1 §3 Tier-2 verifier contract.
  - `references/ingest-and-compile.md`: Add first-party handle/name verification pitfall for `masterdata` `class: people` (§2) and **Cross-layer fan-out after any fact correction** (§5, covering `kb/fact`, `+<X>.md`, active `cases/`, and active `product/` notes while preserving immutable `raw/` and historical `## Log`).
  - `references/case-workflow.md`: Document `open → active` transition when starting work (§2).

## Conceptual Deltas

- **Cross-layer fan-out on fact corrections:** Updating a canonical `kb/fact` requires propagating current-state corrections across dependent `kb/fact` notes, hubs, active cases, and active `product/` notes plus a residual sweep for the old value, without mutating immutable `raw/` evidence or rewriting chronological logs.
- **Parallel & web-enabled Tier-2 verification:** Disjoint verifier subagents may run in parallel on multi-note batches and fetch external `[Title](url)` primary sources read-only via `web_extract`.
- **Re-derivation of inherited draft findings & first-party masterdata priority:** Figures/criticisms from prior drafts must be re-derived from primary sources, and `people` handles/names in masterdata prefer first-party correspondence over OCR/contract drafts.
