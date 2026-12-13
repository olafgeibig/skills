---
change_id: 20261211-dossier-project-standalone-embedded
date: 2026-12-11
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-027
affected_skills:
  - dossier-project (4.1.1 -> 4.3.1)
  - hermes-projects (2.2.1 -> 2.2.2)
---

# 2026-12-11 — dossier-project 4.3.1: standalone/embedded containers and Git requirement

## Goal Statement

Replace the obsolete requirement that a `dossier-project` use `Containertyp: vault` inside a shared
vault. A dossier project now runs either as a Git-backed `standalone` vault (Projektform `vault`) or
as an `embedded` vault in a subdirectory of a Git workdir (Projektform `hybrid`). Git is mandatory in
both layouts, and `hermes-projects` carries the same container vocabulary.

## Summary

- `dossier-project` 4.3.1 declares `Containertyp: standalone` or `embedded` and states the Git
  requirement; the shared-vault `projects/<x>/` layout remains only for legacy projects.
- New projects bind `wiki_root: .` at the vault root; `projects/<x>/` is no longer a setup
  prerequisite. The directory tree, entry-hub bindings, and the setup reference start at the vault
  root.
- The Backlog moves with the vault root: `<wiki_root_prefix>backlog/`, including init, run, digest,
  and lint commands. Remaining `projects/<x>/` path assumptions in `verify-and-lint.md`,
  `backlog.md`, `case-and-dossier-workflow.md`, and `SKILL.md` Rule 8 now use
  `<wiki_root_prefix>`; only explicit legacy statements name `projects/<x>/`.
- `assets/project-AGENTS.md` templates `Projektform: {{vault | hybrid}}`,
  `Containertyp: {{standalone | embedded}}`, `wiki_root: .`, and vault-root `backlog/` paths.
- `hermes-projects` 2.2.2 defines `standalone | embedded` as the dossier container vocabulary and
  updates the `Projekttyp × Containertyp` row in `references/project-forms-and-types.md`.
- Conversion guardrails added in the same version: verify the Git baseline before restructuring;
  treat `standalone` versus `embedded` as placement, not a reason to relocate an embedded vault;
  inventory and disposition every source path; and accept both manuals for an embedded vault.
  Migration completion is reported separately from passing script tests.
- The legacy guard now names `whv` as the standalone Git vault `~/vaults/whv` (formerly
  `akademeia/projects/whv/`).

## Conceptual Deltas

- Containertyp is a placement decision derived from where the project root sits, not a fixed
  directory convention. `standalone` and `embedded` both mean "the project's own vault"; they differ
  in whether that vault is its own Git repository or a subdirectory of a Git workdir.
- Git is the safety net in both layouts. A TurboVault Git backend applies to the standalone vault;
  an embedded vault relies on the enclosing workdir repository.
- A dossier project inside a shared vault is a legacy layout. Existing projects keep working under
  the Legacy v3.0.x Guard; new projects start at a vault root.
- Converting an existing project is a migration of placement and paths, not of epistemic state:
  review dates and artifact maturity survive, and unresolved mappings stay decisions rather than
  executable steps.

## Verification

- `python3 scripts/test_eml_to_md.py`: 4 tests passed.
- `python3 scripts/test_render_tasks_digest.py`: 4 tests passed.
- Package audit (`audit-skill-library.py skills --json`): 0 errors; the 8 library warnings are
  pre-existing and none belongs to `dossier-project` or `hermes-projects`.
- Declaration audit (`audit-skill-declarations.py --strict --json`): no name collisions and no local
  overrides.
- Hermes authoring linter on `skills/dossier-project/SKILL.md`: no findings.
- `skills-ref validate skills/dossier-project`: only the known pre-existing `author`/`version`
  frontmatter finding; no content change made for it.
- `grep -rn 'projects/<x>' skills/dossier-project` returns only explicit legacy statements.
