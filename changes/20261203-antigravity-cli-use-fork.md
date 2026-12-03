---
change_id: 20261203-antigravity-cli-use-fork
date: 2026-12-03
branch: edit/antigravity-cli-use-fork
status: closed
affected_skills:
  - antigravity-cli-use (new, baseline: none — fork of upstream antigravity-cli v0.2.0 as 1.0.0)
---

# Change: Adopt the Antigravity CLI Skill as a Maintained Canonical Fork

## Goal Statement

Give the `antigravity-cli-use` skill an owned, Git-versioned home so the local corrections and
procedures survive `hermes skills update` and reach a second machine. The skill existed only as a
hub-installed official skill (`origin=hub`, v0.2.0) that was edited in place ten times: an upstream
refresh would have silently overwritten that work, and a second install would have seeded the stock
text. Fork it into the canonical repository, genericize the machine-bound paths, and record upstream
provenance so later syncs are a per-file decision.

## Summary

- **Fork, not sidekick.** The content is the delta of one existing skill, so it becomes that skill —
  no parallel sibling and no shadow copy (`skill-governance`).
- **Package `skills/antigravity-cli-use/`**, version `1.0.0`, frontmatter in the library variant
  (top-level `version`/`author`/`license`, `metadata.source`, `metadata.adapted_from`,
  `metadata.attribution: Tony Simons (asimons81), Hermes Agent`, `hermes.category: personal`).
- **Content carried over unchanged** from the edited hub copy (393 lines, +170/−18 against
  upstream), except for three machine-bound spots made neutral:
  - the plugin/symlink layout diagram now shows `<canonical skills dir>` instead of the absolute path;
  - the MCP example uses `$HOME/.local/bin/turbovault`;
  - `scripts/setup-agy.sh` defaults `SKILLS_DIR` to `$HOME/work/agent-skills/personal/skills/skills`
    and still accepts an override argument.
- **Two upstream factual errors stay corrected:** `--output-format json|stream-json` does exist, and
  `--print-timeout` defaults to `0` (wait for turn completion), not `5m`. Both are recorded as
  `rewritten` so no later sync copies the wrong text back.
- **`UPSTREAM.md`** records the upstream repo/path, the base commit `c25002c` (upstream content
  v0.2.0, byte-identical to the adopted hub bundle), the read-only reference checkout
  `~/work/agent-skills/adopted/hermes-agent-skills`, the sync procedure, and the per-file classes
  (`references/cli-docs.md` verbatim, `SKILL.md` rewritten, `scripts/setup-agy.sh` own).
- **Hub copy retired** once the fork resolved (`hermes skills uninstall antigravity-cli`), so the bare
  name maps to the canonical package and `hermes skills check` stops offering an overwrite. The new
  name is `antigravity-cli-use` per the library's `<tool>-use` convention; upstream stays
  `antigravity-cli`, and the mapping is recorded in `UPSTREAM.md`.

## Conceptual Deltas (Input for Concept Documentation Update)

### 1. Third-party source → maintained fork

An official optional skill that accumulates local corrections is either kept stock (corrections
reported upstream and re-applied after each refresh) or adopted as a fork with provenance. It is
adopted once the corrections carry information the upstream text lacks — here, version-verified CLI
behaviour and a machine integration procedure. The fork's execution layer is Hermes-owned; upstream
is reached only through a separate read-only checkout, never as a `git remote` of the canonical repo.

### 2. `agy` is a worker backend, and its context comes through files

The skill states the boundary explicitly: Antigravity is an execution backend or third-opinion
reviewer inside a task, not an orchestration primitive (not a kanban card, not a coordination
layer). Because its inline prompt truncates around 191 KB and it ignores stdin in text print mode,
context is handed over as files in the workspace (`diff.patch`, `CONTEXT.md`, `TASK.md`) referenced
by relative path.

### 3. Reviews are briefed by the model that reads the change

A frozen review rubric checks every change against the same criteria. The skill instead runs two
steps in one conversation: `agy` writes its own `BRIEF.md` (scope, affected areas, risks) from the
materialized diff, then reviews against that briefing into `FINDINGS.md`. Findings are claims until
they reproduce in the repo, and schema/SQL/`.base` changes get a runtime check rather than a static
parse.

## Phase Closure

- **Ending:** committed on `edit/antigravity-cli-use-fork` as `4f2bf35` — local publication only,
  not yet merged into `main` and not pushed. The branch stays open until the merge runs.
- **Active source:** `skill_view antigravity-cli-use` resolves
  `skills/antigravity-cli-use` from the external root; the declaration audit reports no collision
  and no local override.
- **Recovery:** none needed. The adopted content is preserved in `4f2bf35`; the retired hub copy
  differed from it only by the documented edits (frontmatter, genericized paths, name).
- **Lock state:** intentionally **unlocked** (burn-in). Re-lock with
  `hermes curator lock antigravity-cli-use` once the second machine has worked with it and the
  lessons are folded in.
- **Original retired:** `hermes skills uninstall antigravity-cli --yes` removed the hub package on
  2026-12-03. `.hub/lock.json` carries no antigravity entry any more, so `hermes skills update`
  cannot overwrite the fork.
