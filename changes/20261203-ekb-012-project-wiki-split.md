---
change_id: 20261203-ekb-012-project-wiki-split
date: 2026-12-03
branch: edit/ekb-011-product-flow
status: reviewed
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-012 Project Wiki and Workflow Skill Split.md"
affected_skills:
  - project-wiki (new, 1.0.0)
  - dossier-project (3.0.1 -> 4.0.0)
  - product-project (1.0.1 -> 2.0.0)
  - knowledge-project (1.2.1, deprecated in place)
  - hermes-projects (2.1.2 -> 2.2.0)
---

# Change: Project Wiki Companion Core and Workflow Skill Split

## Goal Statement

Split the monolithic `knowledge-project` skill into a composed epistemic companion core plus two diverging workflow skills. The shared wiki substrate (`sources/`, `knowledge/`, two-gate promotion, grounding, core wiki lint) becomes `project-wiki`, a companion skill that is never a `Projekttyp` and binds through `wiki_root` / `entry_hub` / `exclude_subpaths` parameters. The diverging project-management layer stays in `dossier-project` (Dossier Flow) and `product-project` (Product Flow, absorbing the verified `EKB-011` contracts). `knowledge-project` remains installed and functional for unmigrated projects.

## Summary

- **New `project-wiki` (`1.0.0`):**
  - `metadata.scope: companion`; declares no `Containertyp`, never creates `AGENTS.md`, and requires a TurboVault-registered vault.
  - Owns `inbox/` triage for wiki targets, `sources/raw/{documents,articles,papers}/`, `sources/derived/`, `knowledge/facts/`, `knowledge/masterdata/`, Gate A / Gate B, `### CLM-xx` / `### CTR-xx`, grounding (Tier-1 / Tier-2), archive isolation, and the Core Wiki Lint.
  - Every SQL and search statement is parameterized: `WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%'` plus one clause per `exclude_subpaths` entry. Check 12 (`graph_report`) and Check 13 (`HeadingRef` + basename clashes) cover `<wiki_root_prefix>%` without `exclude_subpaths` filtering.
  - Host-routing hooks: `inbox/` delegation for non-wiki drops, Reverse Fan-Out with an `<wiki_root_prefix>archive/%` filter, and the external supersession hook consumed by the workflow skills' Check 2b.
- **`dossier-project` (`3.0.1` → `4.0.0`):**
  - Deprecation notice removed; requires `project-wiki` under `Mandatory skills`.
  - Owns Hard Rules 7–10, the Legacy `v3.0.x` Guard for unmigrated `whv`, `dossiers/`, `cases/`, `sources/raw/communication/`, correspondence, document-review, and the Dossier `Backlog.md` flow (`1 Case = 1 Milestone`).
  - Gains `references/backlog.md`, `scripts/render_tasks_digest.py` (Case-grouped), `assets/template-activity.md`, and `assets/template-communication.md`; loses the templates and references now owned by `project-wiki`.
- **`product-project` (`1.0.1` → `2.0.0`):**
  - Deprecation notice removed; retires legacy `cases/product/`, `case_kind:`, and `fact.scope`.
  - Implements the verified `EKB-011` Product Flow contracts: `--type` ticket taxonomy, `1 Dossier = 1 Milestone`, `statuses: ["To Do", "In Progress", "Review", "Done"]`, mutually exclusive `step:*` labels, `--draft` staging, `CON` / `EVA` / `SPEC` artifact contracts, and the parent-Case-derived `Artifact → Dossier` backlink rule.
  - Gains `references/case-and-product-workflow.md`, a rewritten `references/backlog.md`, a Dossier-grouped digest renderer with `Type` and `Step` columns, `assets/template-concept.md`, `assets/template-activity.md`, and `assets/template-communication.md`.
- **`knowledge-project` (`1.2.1`, deprecated in place):**
  - `SKILL.md` carries a `> **Deprecated:**` notice pointing at `project-wiki` plus `dossier-project` / `product-project`.
  - Package, scripts, and templates stay byte-for-byte functional so `erbe-dieter` and `whv` keep working until their combined `EKB-012 + EKB-007` migration.
- **`hermes-projects` (`2.1.2` → `2.2.0`):**
  - New Rule 3 defines composed companion skills (`project-wiki`, `csl-vault`) as substrate inside a `Projektskill` level, keeps the three-level hierarchy intact, and requires `Mandatory skills` to list both the `Projektskill` and its companion skill(s).
  - Reaffirms that a TurboVault-dependent companion cannot operate on an embedded project vault until the user registers it per profile.
  - `references/project-forms-and-types.md` lists `dossier-project` and `product-project` as the active vault types with composed `project-wiki`, and marks `knowledge-project` as deprecated transitional.

## Conceptual Deltas

- **Companion skill vs. `Projekttyp`:** the epistemic core no longer claims a project type. A workflow skill composes it and binds it through parameters, so the same wiki rules serve Dossier Flow, Product Flow, and later `cs-project` without conditional branches.
- **Lint partitioning:** the Core Wiki Lint lives with the substrate it checks; the Workflow Lint covers only `cases/`, `dossiers/`, and `sources/raw/communication/`. Check 2b crosses the boundary deliberately — the workflow skill detects an external supersession and hands the citing facts to `project-wiki`.
- **Two deprecation paths, both safe:** `knowledge-project` stays whole, and `dossier-project` carries an explicit `v3.0.x` guard so an unmigrated project is neither initialized into `backlog/` nor has its `AGENTS.md` rewritten.
- **Digest renderer differs per flow:** Dossier Flow groups by Case milestone, Product Flow groups by Dossier milestone and adds `Type` and `Step` columns. One shared renderer with a mode switch would reintroduce the conditional bloat the split removes.

## Review Corrections (2026-12-03)

An independent `agy` review (`Gemini 4 Neon (Medium)`) against the reviewed SPEC found 3 major and 6 minor issues; every finding was reproduced against the repository before fixing. The three major ones and one minor (F-09) are corrected here; the remaining five minor findings were closed in R3 below.

- **`entry_hub` contract unified without `.md` (major).** `project-wiki` renders `[[{{entry_hub}}]]` and resolves Check 5 as `<wiki_root_prefix><entry_hub>.md`, so the declared value must omit the suffix — but both host skills declared `+<X>.md`. A fresh project would have produced `[[+<X>.md]]` and a Check 5 query ending in `+<X>.md.md` (0 rows). Fixed in `dossier-project` (`SKILL.md`, `assets/project-AGENTS.md`, `references/init-project.md`) and `product-project` (same three files). The SPEC's binding table and the dogfooding instruction carried the same wrong value and were corrected with it.
- **Check 13 basename clash is vault-wide again (major).** Step 2 had been narrowed to `wiki_root`, but Obsidian resolves an unqualified `[[Stem]]` vault-wide, so a clash with a note outside the wiki root went undetected — a regression against both the baseline and SPEC §4. Step 1 stays wiki-root-scoped (only wiki notes carry the `HeadingRef` rows); step 2 now scans the vault, excluding only `<wiki_root_prefix>archive/%`. Verified live: the narrowed query returns 0 rows for `INDEX` where the vault-wide query returns 3 (`INDEX.md`, `area/INDEX.md`, `projects/INDEX.md`).
- **`Child → Case` link direction corrected (major).** `product-project/references/case-and-product-workflow.md` verified the backlink with `get_links(child, direction="incoming")`, which re-checks Case → Child instead of the child's backlink to the Case. Now uses `get_links(case_path, direction="incoming")`, matching the `knowledge-project` v1.2.1 baseline and both workflow lints (P4, W4).
- **Branch decision (minor, resolved as SPEC correction).** SPEC §1 and §5 required a feature branch `edit/ekb-012-project-wiki-split`. The user decided on 2026-12-03 to continue on `edit/ekb-011-product-flow`; the SPEC was corrected rather than the change doc.

Re-verified after the corrections: `lint_skill` returns `[]` for all five packages, 33 unittests pass (8 dossier, 25 product), and `audit-skill-library.py` reports `0 errors`.

## Review R2 Corrections (2026-12-03)

A second review round verified the three R1 fixes (**all VERIFIZIERT**) and found one further major issue plus four minor ones. The review ran with direct TurboVault vault access instead of a materialized diff, which kept input cost lower (`79.8k` vs `90.2k` briefing tokens) while covering a larger subject (EKB-007, EKBT-005/007, `whv`, vault root).

- **Legacy `v3.0.x` Guard — W-list completed (major).** The guard listed `W1, W2, W3, W5, W7` and silently skipped `W4` (Case ↔ Child / N:M symmetry) and `W8` (Graph). Both apply to a legacy project and are now named; only `W6` (checkbox sweep & backlog boundary) and `W9` (on demand) are suspended. `dossier-project/references/verify-and-lint.md:106`.
- **`projects/whv/AGENTS.md` — `Projektform` corrected to `vault` (major, project side).** The manual still declared `hybrid`, which `dossier-project/references/init-project.md:18,23` rejects as a precondition. The user confirmed `hybrid` is obsolete for this project, so the manual was corrected rather than the skill widened — the other nine vault projects already declare `vault`.
- **Vault root `AGENTS.md` — false `casefile` claim removed (minor).** The type-vocabulary paragraph asserted that the WHV inventory still carries `casefile` types. A vault-wide query returns 0 `casefile` notes; `whv` holds 20 `case` notes and was migrated to `dossier-project v3.0.0` on 2026-12-01. The sentence now states the real `v3.0.0` state and the remaining legacy surfaces (in-vault tasks, `Aufgaben WHV.md`).
- **`EKBT-008` AC #3 checked (minor).** The criterion was still open although `EKB-012 SPEC` carries `status: reviewed` since 2026-12-03, contradicting the skill's own rule that a criterion is checked only after its review passes. AC #4 and #5 remain open.
- **Task digest re-rendered (minor).** `Tasks Epistemic KB Projects.md` was stale from 18:42, still showed the old six-column format and `EKBT-008` under `Review`. Re-rendered with `product-project/scripts/render_tasks_digest.py`: now carries `Type` and `Step`, reports `1 in progress`, and shows `EKBT-008` as `In Progress` / `step:implement`. Zero checkboxes.

Left open at the end of R2: `F-04` through `F-08` (CLI flag accuracy in `backlog.md`, P3/Core-Check-3 duplication, `template-utility.md` section reference, P7 column reference, Check 2 root-utility leak) — all closed in R3 below. `N-05` is a commit-hygiene note: `skills/antigravity-cli-use/SKILL.md` sits in the same working tree and must stay out of an EKB-012 commit — never `git add -A`.

## Review R3 Corrections — F-04 to F-08 closed (2026-12-03)

All five remaining minor findings were fixed and verified; each fix was tested against `backlog` v1.57.4 or live GlueSQL rather than accepted from the review report.

- **F-04 — `backlog` CLI accuracy (`product-project` + `dossier-project` `references/backlog.md`).** Removed the non-existent `--add-modified-file`/`--remove-modified-file` implication: `--add-*`/`--remove-*` exist only for `--doc` and `--ref`, while `--modified-file` replaces the whole list. Named the verified flags directly instead of deferring to `--help` (`--type feature|enhancement`, `--remove-label step:old --add-label step:new`). Documented that `backlog draft create` accepts only `-d`, `-a`, `-s`, `-l`, and that a draft needing type/milestone/AC/doc/ref must use `backlog task create … --draft`. Every named flag was confirmed against `backlog task create --help` and `backlog task edit --help`.
- **F-05 — P3 no longer duplicates Core Check 3.** `product-project/references/verify-and-lint.md` P3 now covers only the workflow layer (`dossier_id IS NOT NULL OR (dossiers/% AND case_id IS NOT NULL)`) and states that the wiki-side identifier rule belongs to `project-wiki` Core Check 3. Matches `dossier-project` W3. Live query: 0 rows.
- **F-06 — `template-utility.md` section reference corrected** from `section 6` (Drafts) to `section 10` (Read-Only Digest).
- **F-07 — P7 retired-key check is executable again.** P7 pointed at "Check 2 inventory columns", but P2 selects only `path, type, status, case_id, sources` — none of the seven retired keys. Added a dedicated flat `IS NOT NULL` query over the seven keys, excluding `archive/` and `backlog/`. Verified against GlueSQL that `IS NOT NULL` works on a column no note declares; live run returns 0 rows for the project (and correctly finds one archived note when `archive/` is not excluded).
- **F-08 — Core Check 2 no longer reports host files as wiki defects.** The inventory now excludes the three root manuals (`AGENTS.md`, `conventions.md`, `INDEX.md`) exactly as Check 1 does, and the matrix names host-owned root utilities (`Tasks <X>.md`, `Chronology <X>.md`, `type: utility`) as legitimate, reported to the host instead of flagged. Live run drops from 20 rows with three false positives to 19 legitimate rows.

### Check 13 scope — specification corrected, implementation kept vault-wide

The SPEC contradicted itself: §4 Z. 130 described Check 13 as `<wiki_root_prefix>%`-scoped, while the same §4 table said "vault-wide basename clashes", and the `knowledge-project` baseline queried vault-wide (`WHERE path LIKE '%/<stem>.md'`). The extraction had silently narrowed it.

Decision: **vault-wide stays.** Obsidian resolves an unqualified `[[Stem]]` vault-wide, so a clash with a note outside the wiki root is a real ambiguity for the wiki's own links. Noise stays low because step 2 only iterates over stems that step 1 found in actual wiki-note `HeadingRef` rows, not over the whole vault. SPEC §4 Z. 130 and the Check-13 table row were corrected to state the split explicitly: step 1 wiki-root-scoped, step 2 vault-wide, both excluding `<wiki_root_prefix>archive/%`.

Verified after all fixes: `lint_skill` returns `[]` for all five packages, 41 unittests pass (8 dossier, 25 product, 8 knowledge-project), and the four changed SQL statements run cleanly under GlueSQL.
