---
change_id: 20261202-ekb-006-knowledge-project
date: 2026-12-02
branch: edit/ekb-006-knowledge-project
status: reviewed
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-006 External Task Management.md"
affected_skills:
  - knowledge-project (new -> 1.0.0)
  - hermes-projects (2.1.1 -> 2.1.2)
  - product-project (1.0.0 -> 1.0.1, deprecated)
  - dossier-project (3.0.0 -> 3.0.1, deprecated)
---

# Change: EKB-006 Unified `knowledge-project` Skill (`v1.0.0`), Vault-Hosted `Backlog.md`, Two-Gate KB Promotion & Predecessor Deprecation

## Goal Statement

Implement the approved `EKB-006` specification (`EKB-006 SPEC External Task Management`): consolidate `product-project` and `dossier-project` into a single modular epistemic project skill **`knowledge-project` (`v1.0.0`)** backed by vault-hosted `Backlog.md` (`projects/<x>/backlog/`), add the deterministic read-only `Tasks <X>.md` digest renderer, codify the two-gate KB promotion protocol and targeted `backlog/decisions/` supersession lint check, map `knowledge-project` in `hermes-projects`, and mark `product-project` and `dossier-project` as deprecated during incremental project migration.

## Summary

- **`knowledge-project` (`new → 1.0.0`, 25 files):**
  - `SKILL.md` (160 lines, 55-char description) + 9 `references/` + 11 `assets/` + 2 scripts & 2 test suites.
  - Consolidates the three-pillar `sources/` / `knowledge/` / `cases/` architecture with opt-in `dossiers/`, `correspondence`, `document-review`, and `backlog` modules declared in `AGENTS.md`.
  - Retires `cases/product/` (`REQ/CON/EVA/SPEC`), `case_kind:`, `fact.scope`, and in-vault `- [ ]` task checkboxes.
  - Harmonizes enums: `case.status` (`draft | open | active | blocked | closed | rejected`) and `masterdata.class` (`contact | asset | system | schedule | glossary`).
  - Adds `references/backlog.md`: vault-hosted `projects/<x>/backlog/` (`--no-git`, collision-free prefix `<CASE_PREFIX>T`, `--zero-padded-ids 3`), Case anchor (`-l <CASE-ID>`, `--doc`, `[[<CASE-ID> <Title>]]`) + `-l maintenance` escape hatch, strict CLI-only active write-ownership with safe passive TurboVault `move_note` backlink updates, Obsidian Tasks Global Query exclusion (`path does not include /backlog/`), and `backlog/decisions/` → KB compile (`decided` vs. `implemented`).
  - Adds `scripts/render_tasks_digest.py` + `scripts/test_render_tasks_digest.py` (3/3 passing) alongside carried-over `scripts/eml_to_md.py` + `scripts/test_eml_to_md.py` (4/4 passing): renders a read-only Markdown table (`Tasks <X>.md` / `Aufgaben <X>.md`) grouped by Case + `Maintenance` with explicit `--project-slug`/`--moc` frontmatter, `Done` exclusion by default, and zero `- [ ]` checkboxes.
  - Hardens `references/ingest-and-compile.md` and `references/case-and-dossier-workflow.md` with the two-gate KB promotion protocol (Gate A blocker criteria, caveated provisional facts passing Gate B to `reviewed`, in-place updates for same-source evolution vs. `disputed`/`### CTR-xx` for multi-source conflicts, Case-Close Gate-A checklist, SQL-first absorb check, plain `type: fact` synthesis hubs).
  - Hardens `references/verify-and-lint.md` with `AND path NOT LIKE 'projects/<x>/backlog/%'` across standard queries plus **Check 2b** explicitly inspecting `projects/<x>/backlog/decisions/%` for `superseded`/`rejected`/`deprecated` decisions (`→ stale` cascade).
- **`hermes-projects` (`2.1.1 → 2.1.2`):**
  - Updated `references/project-forms-and-types.md` to map `knowledge-project | vault | knowledge-project` and mark `dossier-project` / `product-project` as deprecated during migration.
- **`product-project` (`1.0.0 → 1.0.1`) & `dossier-project` (`3.0.0 → 3.0.1`):**
  - Added prominent deprecation banners in `SKILL.md` pointing to `knowledge-project` while keeping both skills discoverable until `whv` and `erbe-dieter` complete migration.

## Conceptual Deltas

- **Externalized, vault-hosted task execution:** Separates operative tasks/subtasks/dependencies/boards into `projects/<x>/backlog/` (`Backlog.md`) while keeping full `[[Wikilink]]`, TurboVault graph/move, and Obsidian Sync integration for both `vault` and `hybrid` projects.
- **Single modular epistemic project skill:** Eliminating `cases/product/` and `fact.scope` removes the structural split between `product-project` and `dossier-project`, unifying both into `knowledge-project` with progressive-disclosure opt-in modules.
- **Two-gate KB promotion & Review Queue clarity:** Separates Gate A (what enters `knowledge/facts/` as `draft`) from Gate B (source-faithfulness review → `reviewed`), allowing properly caveated provisional facts to pass Gate B and using current-state in-place updates for same-source evolution (`draft → final`) rather than inline claim ledgers.

## Verification

- Hermes `skill_linter`: `[]` on `knowledge-project`, `hermes-projects`, `product-project`, and `dossier-project`.
- `audit-skill-library.py`: `ok` on all 4 touched skills (`0` errors across 22 skills).
- `audit-skill-declarations.py`: `0` collisions, `0` local overrides.
- Unit tests: `test_render_tasks_digest.py` (`3/3 OK`), `test_eml_to_md.py` (`4/4 OK`).
- Dogfooding migration verified on `akademeia: projects/epistemic-kb-projects/` (`0` YAML drops, `0` in-vault checkboxes outside `backlog/`).
