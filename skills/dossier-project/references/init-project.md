# Initialize, Adopt, Migrate, or Onboard a `dossier-project`

Use this reference when setting up a new `dossier-project` under `projects/<x>/`, adopting a `flat` project, assessing a version migration (`0.x`/`1.0.0`/`2.x` → `3.0.0`), or onboarding sparse **Knowledge** via `grill-me`.

## 1. Set Up a New `dossier-project`

Preconditions: `Projektform: vault`, `Containertyp: vault`; vault is registered in TurboVault and its root `AGENTS.md` is read.

1. Confirm the active vault and target path `projects/<x>/` via `turbovault-use` (`list_vaults`, `get_vault_context`). Verify the vault root `AGENTS.md` allows a Projektskill to define project-local `type:` values.
2. Pick a short uppercase `case_prefix` (2–6 letters/digits, e.g. `ERBDI`, `WHV`) unique across the vault's projects, and confirm documentation language per vault language policy (YAML schema keys/values stay English).
3. Create the root files from `assets/`:
   - `projects/<x>/AGENTS.md` from `assets/project-AGENTS.md` — declare `Projektform: vault`, `Containertyp: vault`, `Projekttyp: dossier-project`, `case_prefix: <PREFIX>`, language, original storage root per machine (if any), mandatory skills (`hermes-projects`, `dossier-project`, `vault-ops`, `turbovault-use`), and optional project-specific KB promotion, verification-gate, or `KB Log` opt-in overrides.
   - `projects/<x>/+<X>.md` from `assets/template-moc.md` (`type: moc`) — entry hub (Dossiers, Knowledge, Cases pointer).
   - `projects/<x>/Tasks <X>.md` (DE: `Aufgaben <X>.md`) from `assets/template-task-hub.md` (`type: utility`) — single `tasks` query block strictly scoped to `path regex matches /^projects\/<x>\/cases\/[^\/]+$/`.
   - `projects/<x>/Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md` (`type: utility`) — hand-written milestones, newest first; do not pre-fill with a setup line.
   - `projects/<x>/Knowledge <X>.base` from `assets/template-knowledge.base` — Obsidian Base providing live `Review Queue`, `Facts`, and `Masterdata` views over `knowledge/` (replacing mandatory `KB Log <X>.md`; create `knowledge/facts/KB Log <X>.md` only if explicitly opted into via `AGENTS.md`).
   - `projects/<x>/Bookmarks <X>.md` (`type: bookmarks`, optional) — curated external links at project root.
4. Update `projects/INDEX.md` (with routing abstract and bumped `updated:`) and add a reciprocal pointer from the thematic area sub-index.
5. **No empty class folders:** Do not pre-create `sources/`, `knowledge/`, `dossiers/`, `cases/`, or `archive/`. Each folder appears with its first note.
6. Read back `AGENTS.md` and `+<X>.md` and verify via `references/verify-and-lint.md` (strict-YAML `type IS NULL` check + all pages of `graph_report(kind="broken_links")`, plus `query_base` smoke check once `knowledge/` has notes).

## 2. Adopt a `flat` Project

Follow `hermes-projects` adoption rules — never restructure existing notes without explicit user approval:

1. Inventory existing notes with flat SQL (`WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'`) and capture all pages of `graph_report(kind="broken_links")` as concrete `(source_file, target)` pairs.
2. Propose a concrete mapping grid (old path → target folder/filename, `case_id`, `status`, linked dossier(s) in `topics:`), checking for vault-wide case-insensitive basename collisions and banning `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/` filenames.
3. Wait for explicit user approval, then apply moves and edits via TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
4. Run the TurboVault-native lint cycle (`references/verify-and-lint.md`) and compare broken-link `(source_file, target)` pairs against baseline. Hand over to the user for an inspection round before declaring complete.

## 3. Assess Migration to `v3.0.0` (Read-Only First)

Treat any migration assessment (`0.x`, `1.0.0`, or `2.x` → `3.0.0`) as **strictly read-only** until the user approves the exact mapping:

1. Read `SKILL.md`, affected workflow references, matching templates, and the project's `AGENTS.md` / `conventions.md`. Label an unrecorded baseline as unknown rather than inferring a version from formatting alone.
2. Inventory all active notes via flat single-table SQL (never nested `files` subqueries):
   - Run Check 1 (`type IS NULL`) first — unquoted `: ` inside YAML scalars (such as `description:` or `source:`) causes TurboVault to silently drop the entire frontmatter block.
   - Read representative note bodies and every exception; inspect all incoming links from **outside** the project and capture all pages of `graph_report(kind="broken_links")` as `(source_file, target)` pairs.
3. Build the exact old-path → proposed-path and frontmatter delta:
   - **Three-pillar relocation (`2.x → 3.0.0`):**
     1. Move `knowledge/raw/` → `sources/raw/documents/` (DMS records), `sources/raw/articles/`, or `sources/raw/papers/` (always without `case_id:`).
     2. Move `activities/raw/` → `sources/raw/communication/` (for email threads, transcripts, chats, faxes — keeping scalar `case_id:` and `YYYY-MM-DD <Title>.md`) OR `sources/raw/documents/` (for contracts, appraisals, invoices, official notices, removing `case_id:` and updating `topics: ["[[+<X>]]"]`, while preserving links from `cases/`).
     3. Move `knowledge/distilled/` → `sources/derived/`, `knowledge/kb/` → `knowledge/facts/`, `activities/` → `cases/activities/`, and `artifacts/` → `cases/artifacts/` (stripping `Draft`/`Entwurf`/`WIP`/`Final` from artifact filenames while updating links).
     4. Add root `Knowledge <X>.base` from `assets/template-knowledge.base`, update `Tasks`/`Aufgaben <X>.md` to `path regex matches /^projects\/<x>\/cases\/[^\/]+$/` (confirming via `query_tasks(path="projects/<x>")` that zero checkboxes sit inside `cases/{activities,artifacts}/`), and update `+<X>.md` and `AGENTS.md`. Move any existing `knowledge/kb/KB Log <X>.md` → `knowledge/facts/KB Log <X>.md` with its historical entries untouched (continue updating only if opted in via `AGENTS.md`; otherwise point `+<X>.md` and `AGENTS.md` to `Knowledge <X>.base` or archive the legacy log on explicit user request).
   - **Additional mechanical conformity delta (`0.x` / `1.0.0` → `3.0.0`):**
     1. Quote **every** YAML scalar containing `: ` (`description:`, `source:`, `attachment:`, etc.) so strict YAML parses cleanly.
     2. Remove `dossier_id:` everywhere; replace list-valued `cases:`, `dossier:`, and `sources:` frontmatter with scalar `case_id:`, `topics:` dossier wikilinks (≥1 dossier per case, mirrored under `## Cases` / `## Fälle`), and body `## Citations` / `## Quellen`. Convert trailing `---\n\nQuellen:` footers (`fact`, `derived/`, `activities/`) to `## Quellen` / `## Citations`. For any `1.0.0` `artifact` carrying `raw/`-style scalar `source:`/`sha256:`, apply a per-item decision: if the note IS the converted original, relocate it to `sources/raw/documents/` (or `communication/`) as `document`; if it drafts or cites an original held elsewhere, keep it in `cases/artifacts/` and cite that original in `## Quellen`.
     3. *(From `0.x`:)* Relocate `raw/`, `resources/`, `analyses/`, `events/`, and `masterdata/` into the three pillars (`sources/raw/{documents,articles,papers,communication}/`, `sources/derived/`, `knowledge/{facts,masterdata}/`, `cases/{activities,artifacts}/`), assign sequential `case_id`s, and declare `case_prefix:` in `AGENTS.md`.
     4. Add `status: current` on active `sources/derived/` and `cases/activities/` notes (`superseded_by: ""` where applicable); convert `event` → `note` in `cases/activities/`; strip `<!-- GENERIERT -->` sections into hand-maintained `## Log` and `## Cases` (`## Fälle`).
     5. Remove `## Stand` and `## Aufgaben` from `dossiers/`, convert checkbox Acceptance Criteria in `cases/` to numbered lists (`1.`, `2.`, …), and preserve every open task's stable ID in exactly one case.
4. Keep filenames that `3.0.0` already accepts (dated `sources/raw/` names stay; identity lives in `case_id:` where required) and rename only where `3.0.0` requires a prefix or removes `Draft`/`Entwurf`/`WIP`/`Final` from `cases/artifacts/`. Preserve uncertainty qualifiers during mechanical migration — moving `sources:` into `## Citations` / `## Quellen` does not validate the underlying claims.
5. Report three separate groups: **mandatory conformity changes**, **decisions / evidence gaps**, and **optional content improvements** (e.g., slimming verbose case bodies into `cases/activities/`, adding passage anchors, horizontal `## Related` links, or retroactive Tier-2 grounding checks). Do not write during an assessment.
6. After user approval, apply changes via TurboVault (`move_note`, `edit_note`, `write_note`), repair HeadingRefs and raw-text mentions of renamed files, run the full 13-check TurboVault-native lint (`references/verify-and-lint.md`), verify zero newly broken links across all `graph_report` pages, and hand the migrated project to the user for an **inspection round** before marking done.

## 4. Knowledge Onboarding (`grill-me`)

When starting a `dossier-project` with sparse documentation:

1. Run a structured user interview using the `grill-me` skill covering: the real-world affair and goal, core long-lived subject areas (initial `dossiers/`), key contacts, assets, and upcoming schedules (`knowledge/masterdata/`), and standing legal/factual baseline.
2. Optionally scan any initial baseline documents placed in `sources/raw/documents/`.
3. Create user-confirmed lookup notes in `knowledge/masterdata/` (`class: contact | asset | schedule`; omit `status:`) and initial `dossiers/<Title>.md` hubs (`status: active`).
4. Record the onboarding interview synthesis in `sources/derived/` (`type: extract` or `research`, `status: current`, `as_of: YYYY-MM-DD`) if large or multi-topic, with `## Citations` / `## Quellen`.
5. Compile initial atomic `knowledge/facts/` `fact` notes (`status: draft`), link them from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`, run the Tier-2 pre-review grounding check (`references/verify-and-lint.md`), verify `Knowledge <X>.base` (`Review Queue`), and present to the user for review (`status: reviewed` + `reviewed_on:`).
