# Initialize, Adopt, Migrate, or Onboard a `dossier-project`

Use this reference when setting up a new `dossier-project` under `projects/<x>/`, adopting a `flat` project, assessing a version migration (`0.x` or `1.0.0` → `2.0.0`), or onboarding sparse **Project Knowledge** via `grill-me`.

## 1. Set Up a New `dossier-project`

Preconditions: `Projektform: vault`, `Containertyp: vault`; vault is registered in TurboVault and its root `AGENTS.md` is read.

1. Confirm the active vault and target path `projects/<x>/` via `turbovault-use` (`list_vaults`, `get_vault_context`). Verify the vault root `AGENTS.md` allows a Projektskill to define project-local `type:` values.
2. Pick a short uppercase `case_prefix` (2–6 letters/digits, e.g. `ERBDI`, `WHV`) unique across the vault's projects, and confirm documentation language per vault language policy (YAML schema keys/values stay English).
3. Create the root files from `assets/`:
   - `projects/<x>/AGENTS.md` from `assets/project-AGENTS.md` — declare `Projektform: vault`, `Containertyp: vault`, `Projekttyp: dossier-project`, `case_prefix: <PREFIX>`, language, original storage root per machine (if any), mandatory skills (`hermes-projects`, `dossier-project`, `vault-ops`, `turbovault-use`), and optional project-specific KB promotion or verification-gate overrides.
   - `projects/<x>/+<X>.md` from `assets/template-moc.md` (`type: moc`) — entry hub (Dossiers, Project Knowledge, Master Data, Cases pointer).
   - `projects/<x>/Tasks <X>.md` (DE: `Aufgaben <X>.md`) from `assets/template-task-hub.md` (`type: utility`) — single `tasks` query block strictly scoped to `path regex matches /^projects\/<x>\/cases\//`.
   - `projects/<x>/Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md` (`type: utility`) — hand-written milestones, newest first; do not pre-fill with a setup line.
   - `projects/<x>/Bookmarks <X>.md` (`type: bookmarks`, optional) — curated external links at project root.
4. Update `projects/INDEX.md` (with routing abstract and bumped `updated:`) and add a reciprocal pointer from the thematic area sub-index.
5. **No empty class folders:** Do not pre-create `knowledge/`, `dossiers/`, `cases/`, `activities/`, `artifacts/`, or `archive/`. Each folder appears with its first note (`knowledge/kb/KB Log <X>.md` appears with the first `fact` note).
6. Read back `AGENTS.md` and `+<X>.md` and verify via `references/verify-and-lint.md` (strict-YAML `type IS NULL` check + all pages of `graph_report(kind="broken_links")`).

## 2. Adopt a `flat` Project

Follow `hermes-projects` adoption rules — never restructure existing notes without explicit user approval:

1. Inventory existing notes with flat SQL (`WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'`) and capture all pages of `graph_report(kind="broken_links")` as concrete `(source_file, target)` pairs.
2. Propose a concrete mapping grid (old path → target folder/filename, `case_id`, `status`, linked dossier(s) in `topics:`), checking for vault-wide case-insensitive basename collisions.
3. Wait for explicit user approval, then apply moves and edits via TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
4. Run the TurboVault-native lint cycle (`references/verify-and-lint.md`) and compare broken-link `(source_file, target)` pairs against baseline. Hand over to the user for an inspection round before declaring complete.

## 3. Assess Migration to `v2.0.0` (Read-Only First)

Treat any migration assessment from `0.x` or `1.0.0` to `2.0.0` as **strictly read-only** until the user approves the exact mapping:

1. Read `SKILL.md`, affected workflow references, matching templates, and the project's `AGENTS.md` / `conventions.md`. Label an unrecorded baseline as unknown rather than inferring a version from formatting alone.
2. Inventory all active notes via flat single-table SQL (never nested `files` subqueries):
   - Run Check 1 (`type IS NULL`) first — unquoted `: ` inside YAML scalars (such as `description:` or `source:`) causes TurboVault to silently drop the entire frontmatter block.
   - Read representative note bodies and every exception; inspect all incoming links from **outside** the project and capture all pages of `graph_report(kind="broken_links")` as `(source_file, target)` pairs.
3. Build the exact old-path → proposed-path and frontmatter delta:
   - **Mandatory mechanical conformity delta (`1.0.0 → 2.0.0`):**
     1. Quote **every** YAML scalar containing `: ` (`description:`, `source:`, `attachment:`, etc.) so strict YAML parses cleanly.
     2. Remove `dossier_id:` across `knowledge/`, `cases/`, and `dossiers/`. Ensure every case in `cases/` links to ≥1 dossier in `topics:` (and header `Dossier:` / `Dossiers:`) and appears under each linked dossier's `## Cases` / `## Fälle`. Ensure every relevant `kb/fact` or baseline doc is linked from its dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen` or `## Key Documents` / `## Dokumente`.
     3. Convert trailing `---\n\nQuellen:` footers (`fact`, `distilled/`, `activities/`) AND frontmatter `sources:` (`artifacts/`) into uniform body `## Quellen` / `## Citations` sections. An `artifact` carrying `raw/`-style scalar `source:`/`sha256:` is a per-item decision: the note IS the converted original → relocate to `activities/raw/` as `document`; the note drafts or cites an original held elsewhere → keep `artifact` and cite that original in `## Quellen`.
     4. Add `status: current` on active `knowledge/distilled/` and `activities/` notes (and `superseded_by: ""` where applicable).
   - **Additional mechanical conformity delta (`0.x → 2.0.0`):**
     1. Relocate `raw/`, `resources/`, `analyses/`, `events/`, and `masterdata/` into **Project Knowledge** (`knowledge/{raw,distilled,kb,masterdata}/`, no `case_id`) vs. **Case Knowledge** (`activities/raw/` without `<CASE-ID>` prefix; `activities/` as `<CASE-ID> YYYY-MM-DD <Title>.md`), assign sequential `case_id`s, and declare `case_prefix:` in `AGENTS.md`.
     2. Replace list-valued `cases:`, `dossier:`, and `sources:` frontmatter with scalar `case_id:`, `topics:` dossier wikilinks, and body `## Quellen` / `## Citations`; convert `event` → `note` in `activities/`; strip `<!-- GENERIERT -->` sections into hand-maintained `## Log` and `## Cases` (`## Fälle`).
     3. Remove `## Stand` and `## Aufgaben` from `dossiers/`, convert checkbox Acceptance Criteria in `cases/` to numbered lists (`1.`, `2.`, …), and preserve every open task's stable ID in exactly one case.
4. Keep filenames that `2.0.0` already accepts (dated `raw/` names stay; identity lives in `case_id:`, not the filename) and rename only where `2.0.0` requires a prefix. Preserve uncertainty qualifiers during mechanical migration — moving `sources:` into `## Citations` / `## Quellen` does not validate the underlying claims.
5. Report three separate groups: **mandatory conformity changes**, **decisions / evidence gaps**, and **optional content improvements** (e.g., adding passage anchors, horizontal `## Related` links, or retroactive Tier-2 grounding checks). Do not write during an assessment.
6. After user approval, apply changes via TurboVault (`move_note`, `edit_note`, `write_note`), repair HeadingRefs and raw-text mentions of renamed files, run the full 12-check TurboVault-native lint (`references/verify-and-lint.md`), verify zero newly broken links across all `graph_report` pages, and hand the migrated project to the user for an **inspection round** before marking done.

## 4. Project Knowledge Onboarding (`grill-me`)

When starting a `dossier-project` with sparse documentation:

1. Run a structured user interview using the `grill-me` skill covering: the real-world affair and goal, core long-lived subject areas (initial `dossiers/`), key contacts, assets, and upcoming schedules (`knowledge/masterdata/`), and standing legal/factual baseline.
2. Optionally scan any initial baseline documents placed in `knowledge/raw/`.
3. Create user-confirmed lookup notes in `knowledge/masterdata/` (`class: contact | asset | schedule`; omit `status:`) and initial `dossiers/<Title>.md` hubs (`status: active`).
4. Record the onboarding interview synthesis in `knowledge/distilled/` (`type: extract` or `research`, `status: current`, `as_of: YYYY-MM-DD`) if large or multi-topic, with `## Citations` / `## Quellen`.
5. Compile initial atomic `knowledge/kb/` `fact` notes (`status: draft`), link them from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`, run the Tier-2 pre-review grounding check (`references/verify-and-lint.md`), log in `KB Log <X>.md`, and present to the user for review (`status: reviewed` + `reviewed_on:`).
