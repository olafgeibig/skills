---
change_id: 20261212-ekb-015-prefix-free-descriptions
date: 2026-12-12
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-024
affected_skills:
  - project-wiki (3.0.0 -> 3.1.0, combined phase release with EKBT-023)
  - product-project (2.5.0 -> 2.6.0, combined phase release with EKBT-023)
  - dossier-project (4.3.1 -> 4.4.0, combined phase release with EKBT-023)
---

# 2026-12-12 — Prefix-free Progressive Disclosure `description:` across project skills (EKBT-024)

## Goal Statement

Remove redundant type, class, folder, and Case-ID prefixes from frontmatter `description:` across `project-wiki`, `product-project`, and `dossier-project`, and codify the Progressive Disclosure `description:` rule so agents can evaluate note relevance from frontmatter alone without duplicating metadata already carried by `type:`, `raw_type:`, `class:`, `case_id:`, or folder paths.

## Summary

- **`project-wiki` (`3.0.0 -> 3.1.0`):**
  - Codified the **`description:` (Progressive Disclosure)** rule with concrete Bad/Good examples under `### Universal Frontmatter & OKF v0.3 Rules` in `SKILL.md`, and aligned the `Claim naming & description` bullet with it.
  - Updated `assets/template-fact.md`, `assets/template-masterdata.md`, and `assets/template-raw.md` to prefix-free Progressive Disclosure `description:` placeholders (`template-claim.md` was already prefix-free).
- **`product-project` (`2.5.0 -> 2.6.0`):**
  - Added a concise cross-reference to `project-wiki`'s Progressive Disclosure `description:` rule under `## Case, Ticket & Artifact Contract` in `SKILL.md` so it applies at note creation.
  - Updated all 8 affected templates (`assets/template-{case,activity,artifact,concept,evaluation,spec,dossier,utility}.md`) to prefix-free Progressive Disclosure `description:` placeholders.
- **`dossier-project` (`4.3.1 -> 4.4.0`):**
  - Added a concise cross-reference to `project-wiki`'s Progressive Disclosure `description:` rule under `## Folders, Types, and Status` in `SKILL.md` so it applies at note creation.
  - Updated all 5 affected templates (`assets/template-{case,activity,artifact,dossier,utility}.md`) to prefix-free Progressive Disclosure `description:` placeholders (preserving German phrasing in `template-artifact.md` and `template-dossier.md`).

## Conceptual Deltas

- **Progressive Disclosure at note creation:** `description:` is treated as a relevance-filtering summary for agents reading frontmatter alone — one concise, self-contained sentence abstract enough to characterize the whole note yet concrete enough (key entity, topic, or outcome) to distinguish it from neighbouring notes.
- **Zero metadata duplication:** Prefixes such as `"Case <ID> — "`, `"Concept for <ID> — "`, `"Raw source: "`, `"Master data for "`, `"Atomic claim — "`, `"Artefakt zu <ID> — "`, and `"Dossier zu "` duplicate `type:`, `raw_type:`, `class:`, `case_id:`, or folder paths and are forbidden on new notes.
- **No dedicated migration prompt:** Existing live project vaults are untouched here and adopt the rule during their separate rollout tickets (respecting `.turbovault.yaml` `immutable:` on `sources/`).

## Verification

- `grep -rn '^description:' skills/{project-wiki,product-project,dossier-project}/assets/`: verified all 16 updated templates plus `template-claim.md` use prefix-free Progressive Disclosure placeholders.
- `product-project` `python3 scripts/test_render_tasks_digest.py`: 25 tests passed.
- `dossier-project` `python3 scripts/test_render_tasks_digest.py` (4 tests) and `python3 scripts/test_eml_to_md.py` (4 tests): passed.
- Package audit (`audit-skill-library.py skills --json`): 0 errors and 0 warnings across `project-wiki`, `product-project`, and `dossier-project` (8 pre-existing warnings in unrelated skills).
- Declaration audit (`audit-skill-declarations.py --strict`): 0 collisions, 0 local overrides, 0 overlaps for `project-wiki`, `product-project`, and `dossier-project` (full `--strict` run exited 1 due to pre-existing unrelated profile override/overlaps: `smart-document-converter`, `macos-update-tooling`, `secret-leak-forensics`).
- Hermes authoring linter (`lint_skill`): `[]` (0 findings) on `project-wiki`, `product-project`, and `dossier-project`.
- Optional portability check (`skills-ref`): not run (`uvx` not installed on this host).
- Review fixes incorporated (from `agy` `Gemini 4 Neon (Medium)` review `a5eb9870-8838-421d-a317-03b9efbb6996`): `F-01` (scoped declaration-audit reporting), `F-04` (Option A: single combined minor bump for the `EKBT-024` + `EKBT-023` phase), and `F-05` (generalized `<ID>` and `TurboVault README` examples in `project-wiki/SKILL.md`). Approved as `reviewed` by the user.
