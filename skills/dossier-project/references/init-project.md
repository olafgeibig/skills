# Initialize, Adopt, Migrate, or Onboard a `dossier-project`

Use this reference to set up a new `dossier-project` under `projects/<x>/`, adopt a `flat` project, handle a legacy `v3.0.x` project, migrate a `knowledge-project`, or onboard sparse knowledge via `grill-me`. Read the Legacy v3.0.x Guard first if the project's `AGENTS.md` still declares an older version.

## 1. Legacy v3.0.x Guard (normative, SPEC F-01)

**Scope:** Any project whose `AGENTS.md` declares `dossier-project (v3.0.0)` (or another `v3.0.x`) **without** `backlog: enabled` and **without** `project-wiki` under `Mandatory skills`. Today this is `projects/whv/`.

For these projects, until the approved combined `EKB-012 + EKB-007` migration runs:

1. **Implicit project-wiki:** Load `project-wiki` for `sources/` and `knowledge/` even though `Mandatory skills` does not list it. Unless `AGENTS.md` declares otherwise, bind `wiki_root: projects/<x>/`, `entry_hub: +<X>` (without `.md`), and `exclude_subpaths: [cases/, dossiers/, sources/raw/communication/]`.
2. **Leave task surfaces untouched:** Keep in-vault `- [ ]` tasks inside `cases/` and the `Aufgaben <X>.md` task hub (the `template-task-hub` behaviour of `v3.0.x`) exactly as they are. Report them as **known legacy exceptions** in lint, not as failures.
3. **No rollout on the side:** Do **not** initialize `backlog/`, do **not** rewrite `AGENTS.md`, and do **not** render a Backlog digest over the legacy `Aufgaben <X>.md`, until the approved combined migration runs (§4.1).
4. Dossier and case work otherwise follows `SKILL.md` and `references/case-and-dossier-workflow.md`. Read-only assessments are always allowed.

## 2. Set Up a New `dossier-project` (v4.1.1)

Preconditions: `Projektform: vault`, `Containertyp: vault`; the vault is registered in TurboVault and its root `AGENTS.md` is read.

1. Confirm the active vault and target path `projects/<x>/` with `turbovault-use` (`list_vaults`, `get_vault_context`). Check that the vault root `AGENTS.md` lets a Projektskill define project-local `type:` values.
2. Choose a `case_prefix`: 2–5 ASCII letters, unique across the vault's projects (e.g. `ERBDI`, `WHV`). Backlog appends `T`. Confirm the documentation language per the vault language policy (YAML schema keys and values stay English).
3. Create the root files:
   - `projects/<x>/AGENTS.md` from `assets/project-AGENTS.md`. Declare `Projektform: vault`, `Containertyp: vault`, `Projekttyp: dossier-project`, `case_prefix`, `wiki_root`, `entry_hub`, `exclude_subpaths: [backlog/, cases/, dossiers/]`, `dossiers: enabled`, `backlog: enabled`, the correspondence and document-review opt-ins, language, original storage per machine (if any), and the Mandatory skills `hermes-projects`, `dossier-project`, `project-wiki`, `vault-ops`, `turbovault-use`.
   - `projects/<x>/+<X>.md`: entry hub with `type: moc`. Start from the `project-wiki` MoC template and add `## Dossiers`, `## Cases` (Active, Draft, Closed), and `## Knowledge` sections.
   - `projects/<x>/Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md`. Leave it hand-written and newest first; do not pre-fill it with a setup line.
   - `projects/<x>/Knowledge <X>.base` and (for standalone Git-backed project vaults) `.turbovault.yaml` via `project-wiki` using the project's `wiki_root_prefix` binding (keeping `sources/communication` out of `immutable:` when `eml_to_md.py` growing-thread regeneration is used).
   - `projects/<x>/Bookmarks <X>.md` (optional) is owned by `project-wiki`.
4. Initialize `projects/<x>/backlog/` as in `references/backlog.md` §1 (`--no-git --defaults --task-prefix <CASE_PREFIX>T --zero-padded-ids 3 --integration-mode none`). Render `Tasks <X>.md` (DE: `Aufgaben <X>.md`) with `scripts/render_tasks_digest.py` and write it with TurboVault `write_note`.
5. Update `projects/INDEX.md` (routing abstract, bumped `updated:`) and add the reciprocal pointer in the thematic area sub-index.
6. **No empty class folders:** Do not pre-create `sources/`, `knowledge/`, `dossiers/`, `cases/`, or `archive/`. Each folder appears with its first note.
7. Read back `AGENTS.md` and `+<X>.md`. Verify with `references/verify-and-lint.md` (Workflow Lint) and the `project-wiki` Core Wiki Lint, plus `query_base` once `knowledge/` has notes.

## 3. Adopt a `flat` Project

Follow `hermes-projects` adoption rules. Never restructure existing notes without explicit user approval.

1. Inventory existing notes with flat SQL (`WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'`) and capture every page of `graph_report(kind="broken_links")` as `(source_file, target)` pairs.
2. Propose a mapping grid: old path → target folder and filename, `case_id`, `status`, and dossier links in `topics:`. Check for vault-wide basename collisions and ban `Draft`, `Entwurf`, `WIP`, and `Final` in `cases/artifacts/` filenames.
3. Wait for explicit approval, then apply moves and edits through TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
4. Run the lint cycle and compare the broken-link pairs against the baseline. Hand over for user inspection before calling the adoption complete.

## 4. Migrations (Read-Only First)

Any migration assessment is **strictly read-only** until the user approves the exact mapping. Migrations run as the approved combined `EKB-012 + EKB-007` baseline, not as separate per-project rollouts.

### 4.1 `dossier-project v3.0.x → v4.1.x` (legacy projects, e.g. `whv`)

1. **AGENTS.md:** Keep `Projekttyp: dossier-project`. Add `project-wiki` to `Mandatory skills`. Add `wiki_root`, `entry_hub`, `exclude_subpaths: [backlog/, cases/, dossiers/]`, and `backlog: enabled`. Keep the `hermes-projects` five-section shape; inventories nest as `###` under `## Setup`.
2. **Backlog:** Initialize `backlog/` (§2 step 4). Create one milestone per active, open, or blocked case. Migrate open in-vault `- [ ]` tasks from `cases/*.md` into `backlog/` with `-m "<CASE-ID> <Title>"` and `--doc`, and link each task once to exactly one case. Remove the migrated checkboxes from `cases/*.md`. Replace `Aufgaben <X>.md` with the rendered digest.
3. **Sources and knowledge:** Apply `project-wiki`'s migration across `sources/`, `knowledge/`, and `Knowledge <X>.base` in the same approved change, under `project-wiki`'s rules (without duplicating wiki migration rules here).
4. **Conformity:** Quote every YAML scalar containing `: `. Remove `dossier_id:` everywhere. Replace list-valued `cases:`, `dossier:`, and `sources:` frontmatter with scalar `case_id:` and `topics:` dossier wikilinks. Convert trailing `Quellen:` footers to `## Quellen` / `## Citations`.
5. **Verification:** Run the Workflow Lint and the Core Wiki Lint, confirm zero newly broken links across all `graph_report` pages, and hand over for an inspection round.

### 4.2 `knowledge-project → dossier-project` (e.g. `erbe-dieter`)

1. **AGENTS.md:** Switch `Projekttyp` to `dossier-project`. Set `Mandatory skills` to `hermes-projects`, `dossier-project`, `project-wiki`, `vault-ops`, `turbovault-use`. Declare `wiki_root`, `entry_hub`, `exclude_subpaths: [backlog/, cases/, dossiers/]`, `dossiers: enabled`, and `backlog: enabled`.
2. **Backlog:** Same as §4.1 step 2. A `knowledge-project` already has `backlog/`; check it against `references/backlog.md` (prefix, milestones per case, no checkboxes outside `backlog/`).
3. **Project-wiki side:** Apply `project-wiki`'s migration rules across `sources/`, `knowledge/`, and `Knowledge <X>.base` in the same approved batch; keep wiki schema mappings inside `project-wiki`.
4. **Case side:** Map `status: done` to `closed`. Remove `case_kind:` if present. Keep `rejected` as is. Move legacy communication notes into `sources/communication/` through `project-wiki`, drop `case_id:`, and ensure every note has ≥ 1 active Case link-on-ingest (`## Log` or `cases/activities/`).
5. Verify with the Workflow Lint and the Core Wiki Lint, then hand over for user inspection.

### 4.3 Per-note mapping rules (apply to both migrations)

| Source | Target | Rule |
|---|---|---|
| Open `- [ ]` task in `cases/*.md` | `backlog/` task (`-m` + `--doc`) | Migrate open tasks only. |
| Completed `- [x]` task | Dropped | Verify that the case `## Log` mirrors it, and append a missing line only. Never import Done history into `backlog/`. A completed task without a log record goes on the approval list. |
| Case `status: done` | `closed` | Mechanical mapping. |
| `reviewed_on:` | Kept exactly | If missing, use only a documented review event. Never use `updated:`, the migration date, or `decided_on:` in its place. |
| Artifact `status: final` | Kept | Only when recorded acceptance supports that maturity. Otherwise list it for approval. |
| `case_kind:`, `dossier_id:` | Removed | Retired schema fields. |
| `Aufgaben <X>.md` (task hub) | Rendered digest | Regenerate with `scripts/render_tasks_digest.py`. |
| Ambiguous mapping | Approval list | Never invent approval history. |

## 5. Knowledge Onboarding (`grill-me`)

When starting a dossier-project with sparse documentation:

1. Run a structured interview with the `grill-me` skill covering the real-world affair and goal, the core long-lived subject areas (initial `dossiers/`), key contacts, assets, schedules, and the standing legal or factual baseline.
2. Optionally ingest baseline documents into `sources/documents/` through `project-wiki`.
3. Create initial `dossiers/<Title>.md` hubs (`status: active`), and let `project-wiki` create user-confirmed lookup notes in `knowledge/masterdata/`.
4. Optionally preserve the verbatim `grill-me` interview protocol in `sources/braindumps/` through `project-wiki`.
5. Compile initial wiki knowledge from those sources through `project-wiki`'s compile, Tier-2 grounding, and human review workflow. Link promoted facts from `+<X>.md` and the relevant dossiers' `## Reference Knowledge` / `## Grundlagenwissen`.
