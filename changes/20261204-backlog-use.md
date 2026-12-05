---
change_id: 20261204-backlog-use
date: 2026-12-04
branch: edit/20261104-chores-and-bugs
status: reviewed
baseline: none
ticket: EKBT-017
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-009 Chores and Maintenance.md"
affected_skills:
  - backlog-use (new, 0.5.0, local)
  - product-project (2.2.0 -> 2.4.0: CLI mechanics removed, workflow-only, points to backlog-use)
  - dossier-project (deferred: drop CLI mechanics, point to backlog-use)
  - knowledge-project (deferred: drop CLI mechanics, point to backlog-use)
---

# 2026-12-04 — backlog-use 0.5.0 and product-project 2.4.0: CLI mechanics split

## Goal Statement

Agents misuse the Backlog.md CLI because its correct use is documented only in fragments across the
project-type skills. One tool-mechanics skill owns the CLI usage; the project-type skills keep only
their workflow rules and point to it.

## Summary

New profile-local skill `backlog-use` (zeus, burn-in, unlocked): lifecycle from draft through
planning, `To Do`, `In Progress`, `Review`, to `Done`; field semantics with the description sections
Goal, Details, Case and one-line acceptance criteria that state a verifiable outcome; implementation
notes as the progress log, with comments as a narrow implementor–reviewer channel; link rules
(wikilinks for vault notes, file paths for targets outside the vault, milestone model delegated to
the project-type skill); list-flag, quoting, and output rules; hard rules and
pitfalls; `references/cli-reference.md` derived from Backlog.md 1.57.4.

## Conceptual Deltas

- Plan and acceptance criteria are written during planning, before a ticket becomes `To Do`; the
  official guides place the plan after pickup.
- Acceptance criteria are one line each and state an outcome a reviewer can verify, not a step to
  perform. Gherkin (`GIVEN`/`WHEN`/`THEN`) was tried in 0.1.0 and dropped: on real tickets it made
  criteria longer without making them easier to check.
- Vault-hosted backlogs link vault notes with wikilinks instead of file paths; the milestone model
  stays with the project-type skill.
- Progress goes into implementation notes. `--comment` is a narrow channel for a message that must
  be communicated between implementor and reviewer, never a progress log.
- `product-project` drops its CLI mechanics and references `backlog-use`; `dossier-project` and
  `knowledge-project` follow in the remaining AC #5 work.

## Product-Project Migration (2.4.0)

`product-project` now owns only the workflow: ticket types and Case coupling, Epic milestones,
step tracking and review gates, field semantics, labels, drafts, write ownership, and the digest.
Every Backlog CLI command, flag, quoting rule, list-splitting caveat, draft ID, and JSON query
moved out of `SKILL.md` and `references/backlog.md`; the reference points to `backlog-use`.

Kept as workflow rules, without CLI syntax: the native Implementation Plan section, implementation
notes as the progress log, comments as implementor–reviewer messages, the digest refresh in the
same change, and plan verification against real artifacts before planning.

The final summary is optional: `Done` requires checked criteria and verification, not a completion
note. Case `## Log` entries record events and outcomes and `## Tasks` carries links only; neither
restates ticket status — status lives in the backlog and the digest. The same rule is in the
project manual. These two rules were added after the external review on user decision and are not
part of its verdict.

The earlier 2.2.1 working-tree patch (from the archived EKBT-019) was superseded by this
migration and was not committed. `dossier-project` and `knowledge-project` remain on the old
mixed model and are the remaining AC #5 scope.

The migration was reviewed with the same external reviewer (Antigravity, `Gemini 4 Neon
(Medium)`). F-01 (the P9 path rule contradicted the wikilink rule of `backlog-use`) was the only
major finding; F-02–F-06 were minor reference and template fixes, F-07 a wording fix after the
first pass. No open findings and no Backlog CLI call remains outside the digest renderer.

## Review Corrections (2026-12-05, 0.4.1)

An external current-state review (Antigravity CLI, `Gemini 4 Neon (Medium)`) checked the skill
against Backlog.md 1.57.4, the shipped `backlog instructions` guides, `product-project`, and the
project manual. The first pass reproduced nine defects; the fix-verification pass reproduced two
more. All are fixed in 0.4.1:

- `subprocess.run` does not prevent comma splitting — the CLI splits list-valued flags itself.
- The milestone model is delegated to the project-type skills; `backlog-use` documents only the CLI.
- The vault deviations are now an explicit `## Deviations From The Guides` section.
- `--comment` is restricted to a message that must be communicated between implementor and
  reviewer; it is never a progress log.
- Index flags silently apply only the first comma-separated index instead of rejecting the list.
- `references/cli-reference.md` gained the missing edit/list/create flags, `decision-view`, the
  corrected `draft promote` ID shape, and the corrected `milestone archive` argument.
- The description headings `### Goal`, `### Details`, `### Case` are exempt from the backtick rule.
- `task edit` no longer lists the nonexistent `--add-dep`/`--remove-dep`; dependency flags are
  `--dep`/`--depends-on` and `--clear-deps`.
- The backtick rule also exempts `[[...]]` wikilinks so vault links stay live syntax.

The findings and dispositions stay with EKBT-017. v0.4.1 was fix-verified by the same reviewer in a
third pass: both follow-up findings are resolved, with no new findings and no regressions.

## Burn-In Addition (0.4.2 → 0.5.0, 2026-12-05)

0.4.2 added the closing-state rules: read a ticket's state as data before calling it finished,
report disagreements instead of silently repairing them, and treat a ticket absent from the task
list as possibly a demoted draft. It also declares CLI semantics single-source in `backlog-use`.

0.5.0 makes the final summary optional: `Done` requires checked criteria and verification, not a
completion note. The official guides ask for a final summary, so this is a documented vault
deviation. The local skill stays in burn-in; these additions have not had a separate external
review.
