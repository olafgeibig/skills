---
change_id: 20261204-analyze-grounding-wikilinks
date: 2026-12-04
branch: edit/20261104-chores-and-bugs
status: reviewed
ticket: EKBT-016
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-010 Bugs and Fixes.md"
affected_skills:
  - project-wiki (2.0.0 -> 2.0.1)
---

# Goal Statement

Make the grounding procedure state explicitly that `analyze_grounding` cannot count `[[wikilink]]` citations, so an agent running Tier-2 grounding stops reading its `uncited: true` as a grounding gap (EKBT-016, surfaced during CLB-001).

This is the EKBT-016 part of the joint `project-wiki` 2.0.1 package; the version-neutral fact rule is
EKBT-021's part (`changes/20261204-turbovault-4.2-surface.md`).

# Summary

- `references/verify-and-lint.md` Part 1 §2: new rule bullet after the retrieval bullet. In this vault (verified on TurboVault 4.1.0 and 4.2.0), `analyze_grounding` counts only `[text](url)` Markdown links, never `[[wikilinks]]`, and is at most an optional claim-decomposition aid. The release notes describe broader source/`sources` counting, but that is not a grounding signal here. EKBT-021 later removed the earlier `.turbovault.yaml` source-folder condition from this wording. The `## Citations` body is the citation list; `get_links(target, direction="outgoing")` resolves the internal targets named there and is not a citation counter.
- `SKILL.md` Pitfalls: one bullet pointing to Part 1. It merges two near-duplicate bullets that two writers had added concurrently to the same working tree (review finding F-01); the other writer's instruction ("never use its counts as a grounding signal") is preserved.
- Review: agy (`Gemini 4 Neon (Medium)`) findings F-01 to F-04 incorporated; see the EKBT-016 ticket for dispositions.

# Conceptual Deltas

- The `## Citations` body is the citation list. `get_links` resolves the internal targets named there; it returns every outgoing link (including `topics:` and `## Related`) and is therefore not a citation counter. The tool fields `citation_count` and `uncited` are URL-link signals and do not reflect Hard Rule 3 compliance.
- Verified behaviour in this vault: TurboVault 4.1.0 and 4.2.0 count only `[text](url)` links under a Citations heading, never `[[wikilinks]]`. The release notes describe broader source/`sources` counting, but that is not a grounding signal here; EKBT-021 removed the earlier `.turbovault.yaml` source-folder condition from the skill wording.
- No schema, template, status, or convention change: `## Citations` with wikilinks stays as is.
