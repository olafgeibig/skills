---
change_id: 20261205-ekb-013-claim-layer
date: 2026-12-05
branch: edit/ekb-013-claim-layer
status: reviewed
baseline: project-wiki 2.0.2
ticket: EKBT-010
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-013 Project-Wiki Claim Layer Empirical Knowledge and Precise Citations.md"
affected_skills:
  - project-wiki (2.0.2 -> 3.0.0, primary)
  - product-project (2.5.0, compatibility sync)
  - dossier-project (4.1.0 -> 4.1.1, compatibility sync)
---

# 2026-12-05 — project-wiki 3.0.0: Claim-DB (Option 2a) and OKF v0.3 Profile (EKBT-010)

## Goal Statement

`project-wiki` `v2.0.2` stored grounding at the Fact-file level, masking heterogeneous claim strength inside monolithic notes and blocking per-claim Obsidian Bases/SQL queries and OKF v0.3 lifecycle/provenance portability for standalone Git-backed project vaults. This change implements `EKBT-010` (`1st` of `3` under reviewed `EKB-013 CON`), establishing `knowledge/claims/` (`Option 2a` Synthesis Hubs + embedded ```` ```base ````), the simplified OKF v0.3 metadata profile, standalone `.turbovault.yaml` defaults, Two-Stage Absorb / 4-Way Delta-Compile, Core Wiki Lint Checks 1–14, and host-skill compatibility sync.

## Summary

Implemented `EKBT-010` across `project-wiki` (`2.0.2 -> 3.0.0`) and minimal host-skill compatibility updates in `product-project` (`2.5.0`) and `dossier-project` (`4.1.0 -> 4.1.1`):

1. **Atomic Claim Layer (`Option 2a` Synthesis Hubs):** Added `knowledge/claims/` (`type: claim`) sibling to `knowledge/facts/` (`type: fact`). Parent Facts hold topic-level `## Summary`, optional cross-claim comparison tables, and an embedded ```` ```base ```` view under `## Claims` (filtering active `status != "deprecated"` claims) — zero claim prose duplication and zero render scripts (Option 3 rejected).
2. **Claim Naming & Description Contract:** `<CLM-ID> <Short Claim Title>.md` with project-wide unique, 3-digit zero-padded sequential IDs (`CLM-001`, `CLM-002`, …), no `<Short Fact Stem> - ` prefix, and direct one-sentence `description:` without an `"Atomic claim — "` prefix. Clarified `evidence_quality: high | medium | low` derived from distinct independent sources cited under `## Citations` (zero duplicate `source_count:` scalar).
3. **OKF v0.3 Profile & Lifecycle Coupling (Option B Simplification):** Separated lifecycle `status: draft | stable | deprecated` (+ `superseded_by:` on replaced notes; immediate archival with empty `superseded_by:` on outright retirement without non-resolving sentinel strings) from flat epistemic `review_state: unverified | grounded | reviewed | stale | disputed`, optional `stale_after: YYYY-MM-DD` (orthogonal to `evidence_quality` per OKF §5.5: set only for time-bound/volatile subjects, omitted for stable rules), orthogonal derived `evidence_quality: high | medium | low`, and indented Block-YAML `generated` / `verified[]` (`by: agent` or `process:<id>` for machines, `by: "human:<id>"` for human sign-off per OKF §7; contradictions never encoded in `verified[]`). Kept `sources IS NULL` and removed duplicate `source_count:` universally across all vault notes so provenance lives solely in body `## Citations` `[[Wikilinks]]`.
4. **Templates & Base Views:** Added `assets/template-claim.md` and `assets/template-turbovault.yaml` (`immutable` on `sources/{documents,online,braindumps}` + `conventions: AGENTS.md`, noting `dossier-project`'s `sources/communication` carve-out); updated `assets/template-fact.md`, `assets/template-knowledge.base` (`Review Queue`, `Claims`, `Weak Claims`, `Facts`, `Masterdata`), and `assets/template-moc.md`.
5. **Two-Stage Absorb & Lint Extensions:** Documented Stage (a) Topic-Fact Routing → Stage (b) Atomic Claim 4-Way Delta-Compile (with `### CTR-xx` strictly inside the affected claim note) → Stage (c) Selective Fact Synthesis Refresh (`Option A`: independent synthesis review). Updated Core Wiki Lint Checks 1–13 (with `COALESCE`-hardened GlueSQL predicates for `evidence_quality`, `status`, and nullable `stale_after`, explicit Check 6 guard `source_count IS NOT NULL` against retired counters, `CASE WHEN <col> IS NOT NULL` / filtered-subquery guards for `generated['by']` / `verified`, Check 2 uniform `sources IS NULL`, and Check 13 `heading_equals` backtick note) and added Check 14 (`validate_vault(checks=["sources", "stale", "lifecycle"])` / `okf_validate`).
6. **Host-Skill Compatibility & Encapsulation Sync:** Updated `review_state` / `status` wording, `knowledge/claims/` Check 2b coverage, Check 12–14 references, uniform zero-`sources:` enforcement, and standalone `.turbovault.yaml` initialization notes across `product-project` (`SKILL.md`, `assets/project-AGENTS.md`, `references/{init-project.md,backlog.md,case-and-product-workflow.md,verify-and-lint.md}`) and `dossier-project` (`SKILL.md`, `assets/project-AGENTS.md`, `references/{init-project.md,backlog.md,case-and-dossier-workflow.md,correspondence.md,verify-and-lint.md}`), delegating wiki internals strictly via `project-wiki`'s four Host-Routing Hooks.

## Verification

- Verified end-to-end in standalone `dev-project` (`CLM-001`..`CLM-014`, 3 Option 2a Fact Synthesis Hubs, `Knowledge Colab.base` all views via `query_base`, Core Wiki Lint Checks 1–14 = 0 defects including uniform `sources IS NULL` / `source_count IS NULL` across 41/41 files and `generated['by']` / `verified[0]['by'] = 'agent'` across 17/17 claims+facts, `validate_vault` = 0 warnings/errors, `okf_validate` = 41/41 full vault / 18/18 `knowledge` subtree conformant).
- Passed `audit-skill-library.py` (`0` errors, `0` warnings across `project-wiki`, `product-project`, `dossier-project`), `audit-skill-declarations.py --strict`, Hermes `lint_skill`, `product-project` `test_render_tasks_digest.py` (25 tests), and `dossier-project` `test_render_tasks_digest.py` + `test_eml_to_md.py`.

## Conceptual Deltas

- **Option 2a confirmed over Option 3:** `knowledge/facts/` acts as a Synthesis Hub with an embedded ```` ```base ```` table; agents traverse `Fact ↔ Claims` via `get_links` / `query_frontmatter_sql` without duplicated prose or render cascades.
- **OKF lifecycle split & portability:** `status: draft | stable | deprecated` separates lifecycle maturity from flat `review_state: unverified | grounded | reviewed | stale | disputed`, preserving historical `review_state`/`reviewed_on` across `deprecated` retirement and enabling Knowledge Bridge portability.
- **Zero frontmatter `sources[]` / `source_count:` + Block-YAML `generated`/`verified[]` + derived `evidence_quality` (Post-CON refinement):** Removing frontmatter `sources[]` and `source_count:` eliminates duplication and count drift against body `## Citations` `[[Wikilinks]]` and stops TurboVault `analyze_grounding` from double-counting `sources/online/` targets alongside `.turbovault.yaml` `immutable:` folders; meanwhile, `evidence_quality: high | medium | low` (derived directly from typed `## Citations`) pairs cleanly with indented Block-YAML `generated` & `verified[]` (`by: agent` / `by: "human:<id>"`) for Obsidian Base `"Weak Claims"` filtering and GlueSQL queryability.
- **Independent Fact synthesis review (`Option A`):** Grounding or adding a child claim does not dirty a `reviewed` parent Fact unless `## Summary`/comparison tables change or a child becomes `disputed`/`stale`.
- **Explicit per-project migration (`Option B`):** Shared-vault legacy projects stay untouched until extracted into standalone Git-backed vaults (`write_backend: git` + `.turbovault.yaml`).

## Scope Boundaries

- `EKBT-011` (Empirical Knowledge from `cases/activities/`, `Hard Rule 4` clause, `State-Delta` trigger, expedited empirical grounding) and `EKBT-012` (section-anchored citations, anti-circular multi-source evidence, Spot-Check Briefings) are sequenced separately after `EKBT-010`.
- Knowledge Bridge publishing (`EKB-014` / `EKBT-015`) remains out of scope.
