---
change_id: 20261219-canonify-backlog-use
date: 2026-12-19
branch: edit/canonify-backlog-use
status: draft
baseline: none
affected_skills:
  - backlog-use (0.5.0 local -> 0.5.1 canonical)
---

# 2026-12-19 — Canonify `backlog-use` (0.5.1)

## Goal Statement

Promote the previously profile-local `backlog-use` skill (`0.5.0`, introduced alongside `product-project` 2.4.0 in `20261204-backlog-use`) into the canonical `olafgeibig/skills` repository so it is distributed across machines via Git.

## Summary

- Added `skills/backlog-use/SKILL.md` and `skills/backlog-use/references/cli-reference.md` to `olafgeibig/skills`.
- Updated `SKILL.md` frontmatter from profile-local metadata (`source: profile-local, not published`, `category: local`) to canonical repository metadata (`source: https://github.com/olafgeibig/skills`, `category: personal`) and bumped `version` from `0.5.0` to `0.5.1`.

## Conceptual Deltas

- No workflow or CLI-semantics changes compared to `0.5.0` (`changes/20261204-backlog-use.md`); purely promotes the package from profile-local burn-in to canonical distribution.
