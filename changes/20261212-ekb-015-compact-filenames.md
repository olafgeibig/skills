---
change_id: 20261212-ekb-015-compact-filenames
date: 2026-12-12
branch: edit/ekb-015-masterdata-product-refinements
status: reviewed
ticket: EKBT-023
affected_skills:
  - project-wiki (3.0.0 -> 3.1.0, combined phase release with EKBT-024)
  - product-project (2.5.0 -> 2.6.0, combined phase release with EKBT-024)
  - dossier-project (4.3.1 -> 4.4.0, combined phase release with EKBT-024)
---

# 2026-12-12 — Activity type filenames, online date suffixes, and compact `YYYYMMDD` source dates (EKBT-023)

## Goal Statement

Remove date prefixes from `cases/activities/` and `sources/online/` filenames and adopt compact dashless `YYYYMMDD` dates across `project-wiki`, `product-project`, and `dossier-project`, while preserving `sources/online/` immutability and tolerating legacy `YYYY-MM-DD` filenames without modifying live vaults.

## Summary

- **`project-wiki` (`3.0.0 -> 3.1.0`, combined with `EKBT-024`):**
  - Updated `SKILL.md`, `references/ingest-and-compile.md`, `references/verify-and-lint.md` (Check 4 & Check 13), `assets/template-raw.md`, `assets/template-fact.md`, and `assets/template-claim.md`.
  - `sources/online/` now uses `<Title> YYYYMMDD.md` (compact dashless date suffix from `retrieved` or `source_date`), keeping `sources/online` under `immutable:` in `assets/template-turbovault.yaml` and Hard Rule 5 while grouping multiple snapshots of the same online resource alphabetically; resolved a pre-existing wording contradiction in `SKILL.md` and `references/verify-and-lint.md` (`mutable sources/online/` → `unpinned sources/online/ captures lacking sha256:`).
  - `sources/{documents,communication,braindumps}/` now use compact dashless `YYYYMMDD <Title>.md`.
  - Check 4 and ingest docs explicitly continue tolerating legacy `YYYY-MM-DD <Title>.md` filenames.
- **`product-project` (`2.5.0 -> 2.6.0`, combined with `EKBT-024`):**
  - Updated `SKILL.md`, `references/case-and-product-workflow.md`, `references/verify-and-lint.md` (P2), `assets/template-activity.md`, and `assets/template-artifact.md`.
  - `cases/activities/` now uses `<CASE-ID> <Type> <Title>.md` with Title Case `<Type>` (`Analysis`, `Research`, `Extract`, `Note`), aligning with `cases/artifacts/` (`<CASE-ID> <TYPE> <Title>.md`). Repeated activities on the same topic disambiguate via a suffix in `<Title>` (e.g., `Smoke Test 2` or `Smoke Test 20261212`).
  - P2 explicitly tolerates legacy `<CASE-ID> YYYY-MM-DD <Title>.md` filenames.
- **`dossier-project` (`4.3.1 -> 4.4.0`, combined with `EKBT-024`):**
  - Updated `SKILL.md`, `references/case-and-dossier-workflow.md`, `references/correspondence.md`, `references/document-review.md`, `references/verify-and-lint.md` (W2), `assets/template-activity.md`, and `assets/template-artifact.md`.
  - `cases/activities/` now uses `<CASE-ID> <Type> <Title>.md` (Title Case: `Analysis`, `Research`, `Extract`, `Note`) with W2 tolerating legacy `<CASE-ID> YYYY-MM-DD <Title>.md` filenames.
  - `sources/communication/` correspondence naming now uses compact `YYYYMMDD <Title>.md` (first message `source_date:`, tolerating legacy `YYYY-MM-DD <Title>.md`); `scripts/eml_to_md.py` takes an explicit output path and required no code change.

## Conceptual Deltas

- **Activity naming aligns with artifacts:** Replacing date prefixes in `cases/activities/` with Title Case `<Type>` (`Analysis`, `Research`, `Extract`, `Note`) makes activity kinds immediately scannable alongside `cases/artifacts/` (`CON`, `EVA`, `SPEC`) while keeping `created:` / `updated:` in frontmatter.
- **Immutable alphabetical snapshots for `sources/online/`:** Moving the compact date to a suffix (`<Title> YYYYMMDD.md`) groups successive captures of a living online document together in the filesystem without weakening Hard Rule 5 or `.turbovault.yaml` `immutable:` ledger semantics.
- **Compact `YYYYMMDD` dates & non-breaking legacy tolerance:** Dashless dates shorten source filenames and match existing original-archive naming (e.g. `20261118-Thread.eml`), while explicit lint tolerance in `project-wiki` Check 4, `product-project` P2, and `dossier-project` W2 avoids forcing immediate live-vault renames.

## Verification

- `grep -rnE '(YYYY-MM-DD (<Title>|<Short Title>|Raw source|raw source|Aktivität|Attachment)|<CASE-ID> YYYY-MM-DD)' skills/{project-wiki,product-project,dossier-project}/`: every remaining match is an explicit legacy-tolerance clause.
- `assets/template-turbovault.yaml` verified unchanged: `sources/online` remains under `immutable:`.
- `product-project` `python3 scripts/test_render_tasks_digest.py`: 25 tests passed.
- `dossier-project` `python3 scripts/test_render_tasks_digest.py` (4 tests) and `python3 scripts/test_eml_to_md.py` (4 tests): passed.
- Package audit (`audit-skill-library.py skills --json`): 0 errors and 0 warnings across `project-wiki`, `product-project`, and `dossier-project` (8 pre-existing warnings in unrelated skills).
- Declaration audit (`audit-skill-declarations.py --strict`): 0 collisions, 0 local overrides, 0 overlaps for `project-wiki`, `product-project`, and `dossier-project` (full `--strict` run exited 1 due to pre-existing unrelated profile override/overlaps: `smart-document-converter`, `macos-update-tooling`, `secret-leak-forensics`).
- Hermes authoring linter (`lint_skill`): `[]` (0 findings) on `project-wiki`, `product-project`, and `dossier-project`.
- Optional portability check (`skills-ref`): not run (`uvx` not installed on this host).
- Review fixes incorporated (from `agy` `Gemini 4 Neon (Medium)` review `a5eb9870-8838-421d-a317-03b9efbb6996`): `F-01` (scoped declaration-audit reporting), `F-02` (separated activity placeholder `<CASE-ID> <Type> <Title>` from `YYYYMMDD` raw-source placeholder in both `template-artifact.md`), `F-03` (replaced `mutable sources/online/` wording with `unpinned sources/online/ captures lacking sha256:`), and `F-04` (Option A: single combined minor bump `3.1.0` / `2.6.0` / `4.4.0` for the `EKBT-024` + `EKBT-023` phase). Approved as `reviewed` by the user.
