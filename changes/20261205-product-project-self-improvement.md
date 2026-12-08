---
change_id: 20261205-product-project-self-improvement
date: 2026-12-05
branch: edit/ekb-013-claim-layer
status: draft
baseline: product-project 2.4.0
affected_skills:
  - product-project (2.4.0 -> 2.5.0)
---

# 2026-12-05 — product-project 2.5.0: prototype discipline and digest re-render pitfall

## Goal Statement

Two rules earned during real work reached the working copy of `product-project` without a change
record. Give them one, so they ship as a deliberate 2.5.0 instead of riding along as an unexplained
diff.

## Summary

- `SKILL.md` → Contract, "Concept readiness and coupled tickets": a live prototype must name its
  exact target notes and affected views, preserve untouched controls, and distinguish measured
  behaviour from projected cost; proposed schemas and automation stay explicitly provisional; a
  criterion is checked only when its whole outcome is verified, while human UX checks and concept
  approval stay open until performed.
- `SKILL.md` → Pitfalls and `references/backlog.md` §9: a digest re-render is not shape-neutral.
  Without `--include-done` the renderer emits no Completed table, so re-rendering silently drops an
  existing `## Completed` section. Every re-render must match the note's current table shape.

## Conceptual Deltas

- **A successful prototype authorizes nothing.** Naming the touched notes, marking the candidate
  schema provisional, and keeping human approval open are now part of the concept-readiness contract,
  not reviewer etiquette. This closes the gap where a working `CLB-001` prototype could be read as
  approval of the standard.
- **The digest has two shapes.** "Refresh the digest" means reproducing the existing shape, not just
  running the renderer: with a Completed table present, omitting `--include-done` is a destructive
  edit that looks like a clean render.

## Provenance

Self-improvement while `product-project` was unlocked for burn-in; found on 2026-12-05 as uncommitted
worktree changes on `main`. The prototype rule came from the `EKB-013` / `CLB-001` prototype work
(`EKBT-010`); the digest pitfall came from the Backlog CLI / digest work (`EKBT-017`, `Done`). The
change carries no ticket of its own, so its status stays `draft`.

## Verification

- Digest claim checked against the shipped renderer: `render_tasks_digest.py:316` appends the
  Completed table only when `include_done` is set — the pitfall describes real behaviour, not a
  guessed one.
- `product-project` frontmatter carries `2.5.0`; the two referenced sections exist in `SKILL.md` and
  `references/backlog.md` §9.
