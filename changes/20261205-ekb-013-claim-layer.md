---
change_id: 20261205-ekb-013-claim-layer
date: 2026-12-05
branch: edit/ekb-013-claim-layer
status: draft
baseline: project-wiki 2.0.2
ticket: EKBT-010
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-013 Project-Wiki Claim Layer Empirical Knowledge and Precise Citations.md"
affected_skills:
  - project-wiki (2.0.2, primary)
---

# 2026-12-05 — project-wiki claim layer, empirical knowledge, precise citations (EKB-013)

## Goal Statement

`project-wiki` stores grounding per Fact note, so evidence quality lives in prose a reviewer has to
read, empirical findings produced inside Case activities are cited but not reusable as evidence, and
citations use line offsets that break when an online source is re-fetched. The change makes the
claim the unit of evidence: per-claim tiered evidence, activity sections admissible as empirical
evidence without duplication, and section-anchored citations that a human can sign off in a compact
spot-check briefing.

## Summary

Concept work only for `project-wiki` at this point — opening this change does not yet touch
`project-wiki` bytes. The design is carried by the shared `EKB-013 CON` (`draft`), linked as
documentation on `EKBT-010`…`EKBT-012`. The branch additionally carries
`changes/20261205-product-project-self-improvement.md` (`product-project` 2.5.0), a separate change
with its own scope.

Three coupled workstreams:

1. **Claim-DB (`EKBT-010`)** — atomic `knowledge/claims/*.md` per claim, with the Fact note rendered
   deterministically from its claims (`render_fact_claims.py`), so Fact readability, search hits and
   vault file count stay acceptable. Validated on a 1-note prototype in `projects/colab/`.
2. **Empirical Knowledge (`EKBT-011`)** — a zero-duplication boundary that admits `cases/activities/`
   sections as first-class evidence for `evidence: empirical`, instead of re-narrating findings into
   `knowledge/`.
3. **Precise Citations (`EKBT-012`)** — heading-anchored citations as the default (line ranges only
   for immutable files with a `sha256:`), plus a compact spot-check briefing that makes
   `grounded -> reviewed` a 1–2 minute human decision.

## Conceptual Deltas

- **Evidence quality becomes structured, not prose.** A per-claim `evidence` tier
  (`empirical`, `corroborated`, `single-source`, `disputed`) replaces adjectives in the Fact body and
  drives review priority; a derived claim inherits the weakest input tier.
- **The Fact stays the human-facing unit.** Claims are storage and provenance; the Fact note keeps a
  deterministic `## Facts` projection with `### CLM-xx` headings so existing `HeadingRef` links,
  Bases views and full-text search keep working.
- **Activities are evidence, not a second knowledge base.** Curation stays in `project-wiki`; a Case
  activity section is cited in place, never copied, and its verification command plus observed output
  is what a reviewer checks.
- **Anchors survive re-fetch.** Mutable `sources/online/` is cited by heading plus a short verbatim
  quote; line offsets are reserved for immutable artifacts.
- **Review scales by risk, not by volume.** Spot-check briefings order `disputed` and
  `single-source` claims first and carry the verbatim proof per claim, replacing "read every raw
  source". `reviewed` remains a human-only transition.
- **Cascade and lint rules extend to `claims/`.** Contradiction blocks (`### CTR-xx`), supersession
  cascades (`Check 2b`, `Check 7`) and `Check 13` heading links must cover claim notes and roll up to
  the parent Fact.
- **No migration on approval.** The existing monolithic `knowledge/facts/*.md` notes stay as they are;
  conversion happens on next substantive edit or per-project.

## Scope Boundaries

- Knowledge Bridge (`EKB-014` / `EKBT-015`) is out of scope.
- The rules are a general `project-wiki` standard for every host type, not an optional per-host mode.
- The prototype in `projects/colab/` is evidence for the design; it neither sets the standard nor
  proves an unimplemented renderer.

## Open Gates

- CON review: `Decisions Pending Review` #1–#8 must be resolved and folded into the CON before the
  `SPEC` is written.
- `EKBT-010` AC #2 needs the human Obsidian UX check; AC #3 and the `SPEC` follow the CON review.
