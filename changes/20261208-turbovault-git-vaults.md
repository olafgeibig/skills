---
change_id: 20261208-turbovault-git-vaults
date: 2026-12-08
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-029
affected_skills:
  - turbovault-use (0.23.0 -> 0.24.0)
---

# 2026-12-08 — turbovault-use 0.24.0: Git-native project vaults

## Goal Statement

Align `turbovault-use` with the two-vault operating model: Obsidian-synced note vaults use the Direct backend, while Git-native project vaults may use per-vault Git commits without fixing a canonical branch. Keep isolated-worktree tooling as a separate, explicitly authorized capability.

## Summary

- Replaced the Direct-only configuration baseline with per-vault backend selection.
- Documented that `git.branch` is optional: commits follow the checked-out branch when it is omitted, while a configured branch is a guard that refuses writes on other checkouts.
- Separated the Git backend from `fanout` / `list_orphan_fanouts`: the backend does not require fanout, and fanout is enabled only for authorized isolated-worktree workflows.
- Removed the stale profile-specific "50 visible tools" statement from the 4.2.0 discovery hints.
- Reframed audit/drift guidance so Git-backed project vaults are a normal choice without a competing sync layer.

## Conceptual Deltas

- Vault type determines the default backend: synced note vaults stay `direct`; Git-native project vaults may opt into `git`.
- Branch-per-task work omits `git.branch` and merges through ordinary Git. A fixed `git.branch` is only a canonical-branch safety guard.
- Sequential branch isolation and parallel/long-running worktree isolation are different: branches serve the former, `fanout` serves the latter.
- The visible tool count is configuration-dependent; the 4.2.0 capability surface is 52 tools.

## Verification

- `python3 scripts/test_turbovault_scripts.py`: 17 tests passed.
- `python3 scripts/probe-config.py --list-tools ~/.turbovault/zeus.yaml`: clean start on TurboVault 4.2.0; `dev-project` and `epistemic-kb-projects` use `backend=git`; 52 tools listed, including `fanout` and `list_orphan_fanouts`.
- Parsed the YAML example in `references/vault-configuration.md` after the edit; its top-level sections are valid.
- Package audit: 0 errors; `turbovault-use` has no warnings. Declaration audit: no collisions or overrides. Hermes authoring linter: no findings.
- `skills-ref` reports only the known portability finding for the existing `author` and `version` frontmatter fields; no content change made for it.
