# Initialize, Adopt, Migrate, or Onboard a `knowledge-project`

Use this reference when setting up a new `knowledge-project` under `projects/<x>/`, adopting a `flat` project, migrating from `product-project` or `dossier-project` to `knowledge-project v1.0.0`, or onboarding sparse **Knowledge** via `grill-me`.

## 1. Set Up a New `knowledge-project`

Preconditions: `Projektform: vault` or `hybrid`, `Containertyp: vault`; vault is registered in TurboVault and its root `AGENTS.md` is read.

1. Confirm the active vault and target path `projects/<x>/` via `turbovault-use` (`list_vaults`, `get_vault_context`). Verify the vault root `AGENTS.md` allows a Projektskill to define project-local `type:` values.
2. Pick a short uppercase ASCII `case_prefix` (**2–5 letters**, e.g. `EKB`, `ERBDI`, `WHV` — `Backlog.md` appends `T` to form `<CASE_PREFIX>T`) unique across the vault's projects, and confirm documentation language per vault language policy (YAML schema keys/values stay English).
3. Decide which opt-in modules are enabled in `AGENTS.md`: `backlog` (default enabled), `dossiers` (default disabled; enable for multi-year affairs), `correspondence` / `document-review` (default disabled).
4. Create the root files from `assets/`:
   - `projects/<x>/AGENTS.md` from `assets/project-AGENTS.md` — declare `Projektform: vault` (or `hybrid`), `Containertyp: vault`, `Projekttyp: knowledge-project`, `case_prefix: <PREFIX>`, enabled modules, language, original storage root per machine (if any), mandatory skills (`hermes-projects`, `knowledge-project`, `vault-ops`, `turbovault-use`), and optional KB promotion / verification / `KB Log` overrides.
   - `projects/<x>/+<X>.md` from `assets/template-moc.md` (`type: moc`) — entry hub (opt-in Dossiers, Knowledge, Cases).
   - `projects/<x>/Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md` (`type: utility`) — hand-written milestones, newest first; do not pre-fill with a setup line.
   - `projects/<x>/Knowledge <X>.base` from `assets/template-knowledge.base` — Obsidian Base providing live `Review Queue`, `Facts`, and `Masterdata` views over `knowledge/` (no `scope` column; optional `KB Log <X>.md` only if opted in via `AGENTS.md`).
   - `projects/<x>/Bookmarks <X>.md` (`type: bookmarks`, optional) — curated external links at project root.
5. Initialize vault-hosted `projects/<x>/backlog/` per `references/backlog.md` (`--no-git --defaults --task-prefix <CASE_PREFIX>T --zero-padded-ids 3 --integration-mode none`) and render initial `projects/<x>/Tasks <X>.md` (DE: `Aufgaben <X>.md`) via `scripts/render_tasks_digest.py` + TurboVault `write_note`.
6. Update `projects/INDEX.md` (with routing abstract and bumped `updated:`) and add a reciprocal pointer from the thematic area sub-index.
7. **No empty class folders:** Do not pre-create `sources/`, `knowledge/`, `dossiers/`, `cases/`, or `archive/`. Each folder appears with its first note.
8. Read back `AGENTS.md` and `+<X>.md` and verify via `references/verify-and-lint.md` (strict-YAML `type IS NULL` check + all pages of `graph_report(kind="broken_links")`, plus `query_base` smoke check once `knowledge/` has notes).

## 2. Adopt a `flat` Project

Follow `hermes-projects` adoption rules — never restructure existing notes without explicit user approval:

1. Inventory existing notes with flat SQL (`WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'`) and capture all pages of `graph_report(kind="broken_links")` as concrete `(source_file, target)` pairs.
2. Propose a concrete mapping grid (old path → target folder/filename, `case_id`, `status`, linked dossier(s) in `topics:`), checking for vault-wide case-insensitive basename collisions and banning `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/` filenames.
3. Wait for explicit user approval, then apply moves and edits via TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
4. Run the TurboVault-native lint cycle (`references/verify-and-lint.md`) and compare broken-link `(source_file, target)` pairs against baseline. Hand over to the user for an inspection round before declaring complete.

## 3. Migrate from `product-project` or `dossier-project` to `knowledge-project v1.0.0` (Read-Only First)

Treat any migration assessment as **strictly read-only** until the user approves the exact mapping:

1. Inventory all active notes via flat single-table SQL (`AND path NOT LIKE 'projects/<x>/archive/%' AND path NOT LIKE 'projects/<x>/backlog/%'`) and capture all pages of `graph_report(kind="broken_links")` as `(source_file, target)` pairs. Size the task delta in the same pass: count `- [ ]` / `- [x]` lines in raw `cases/*.md` bodies and note which completed tasks already carry a `## Log` record.
2. Build the mechanical migration delta. Migrate only open `- [ ]` tasks into `backlog/`; completed `- [x]` tasks drop after verifying the case `## Log` mirrors them (append a missing `## Log` line only) — never import Done history into `backlog/`, and put any completed task without a log record on the approval list instead of deciding silently. When rewriting `AGENTS.md`, keep the `hermes-projects` five-section shape (project inventories like module or dossier catalogues nest as `###` under `## Setup`, never a sixth top-level section):
   - **From `product-project v1.0.0` → `knowledge-project v1.0.0`:**
     1. Update `AGENTS.md` to `Projekttyp: knowledge-project`, declare enabled modules (`backlog: enabled`, `dossiers: disabled`, etc.).
     2. Initialize `projects/<x>/backlog/` (`--no-git --task-prefix <CASE_PREFIX>T --zero-padded-ids 3 --integration-mode none`), create one Backlog milestone per active/open/blocked case (`backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`), migrate open in-vault `- [ ]` tasks into `backlog/` (`-m "<CASE-ID> <Title>"` + `--doc`), remove `## Tasks` checkboxes from `cases/*.md`, and replace `Tasks <X>.md` with the read-only table from `scripts/render_tasks_digest.py`.
     3. Remove `scope:` from `knowledge/facts/` notes and `Knowledge <X>.base`.
     4. On `cases/*.md`: map `status: done` → `closed` and remove retired `case_kind:`.
     5. Read each historical `cases/product/` note (`REQ`/`CON`/`EVA`/`SPEC`) before mapping it into `cases/artifacts/` as `type: artifact`. Build an explicit old→new status/date mapping: preserve `draft` and `reviewed`; map to `final` only when recorded acceptance supports that maturity. Preserve existing `reviewed_on:` exactly; if missing, use only a documented review event, never the note's `updated:` date or the migration date. Do not substitute `decided_on:` for `reviewed_on:` unless the decision explicitly records review/acceptance. Include ambiguous mappings in the approval request. Move via TurboVault `move_note`, then remove only the retired schema fields (`concept:`, `evaluation:`, `requirement:`, `implementation_status:`, `ticket:`); preserve other provenance unless its removal is explicitly part of the approved mapping. Prefer a targeted frontmatter edit; if replacing the whole frontmatter, derive it from the complete read and account for every removed key. Read back each exact target to verify status, dates, retained provenance, and links; remove `cases/product/` only once empty.
     6. Map `masterdata.class: people` → `contact`.
   - **From `dossier-project v3.0.0` → `knowledge-project v1.0.0`:**
     1. Update `AGENTS.md` to `Projekttyp: knowledge-project`, keeping `dossiers: enabled`, `correspondence: enabled`, `document-review: enabled`, and adding `backlog: enabled`.
     2. Initialize `projects/<x>/backlog/` (`--no-git --task-prefix <CASE_PREFIX>T --zero-padded-ids 3 --integration-mode none`), create one Backlog milestone per active/open/blocked case (`backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`), migrate open in-vault `- [ ]` tasks from `cases/*.md` into `backlog/` (`-m "<CASE-ID> <Title>"` + `--doc`), remove `- [ ]` checkboxes from `cases/*.md`, and replace `Aufgaben <X>.md` with the read-only digest from `scripts/render_tasks_digest.py`.
3. Put vault-wide side effects (e.g. the Obsidian Tasks Global Query in the vault's `.obsidian/plugins/obsidian-tasks-plugin/data.json`) on the approval request explicitly — they reach notes outside the project subtree. After user approval, apply changes via TurboVault (`move_note`, `edit_note`, `write_note`), grep note bodies project-wide for superseded folder literals (pre-rename pillar paths such as old `knowledge/<sub>/` names) and fix them in the same pass — frontmatter and link lint never flag stale paths in prose — then run the full TurboVault-native lint (`references/verify-and-lint.md`, including Check 2b), verify zero newly broken links, and hand over for user inspection.

## 4. Knowledge Onboarding (`grill-me`)

When starting a `knowledge-project` with sparse documentation:

1. Run a structured user interview using the `grill-me` skill covering: the real-world affair and goal, core long-lived subject areas (initial `dossiers/`), key contacts, assets, and upcoming schedules (`knowledge/masterdata/`), and standing legal/factual baseline.
2. Optionally scan any initial baseline documents placed in `sources/raw/documents/`.
3. Create user-confirmed lookup notes in `knowledge/masterdata/` (`class: contact | asset | schedule`; omit `status:`) and initial `dossiers/<Title>.md` hubs (`status: active`).
4. Record the onboarding interview synthesis in `sources/derived/` (`type: extract` or `research`, `status: current`, `as_of: YYYY-MM-DD`) if large or multi-topic, with `## Citations` / `## Quellen`.
5. Compile initial atomic `knowledge/facts/` `fact` notes (`status: draft`), link them from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`, run the Tier-2 pre-review grounding check (`references/verify-and-lint.md`), verify `Knowledge <X>.base` (`Review Queue`), and present to the user for review (`status: reviewed` + `reviewed_on:`).
