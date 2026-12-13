# Initialize, Adopt, Migrate, or Onboard a `product-project`

Use this reference when creating a `product-project` under `projects/<x>/`, adopting a `flat` project, migrating a `product-project v1.0.x` or `knowledge-project` onto v2.0.0, or onboarding sparse Knowledge via `grill-me`. Every migration is **read-only first**: assess, present the approval list, then write only after explicit approval.

## 1. Set Up a New `product-project`

Preconditions: `Projektform: vault`, `Containertyp: vault`, the vault is registered in TurboVault, and the vault root `AGENTS.md` is read.

1. Confirm the vault and target path `projects/<x>/` via `turbovault-use` (`list_vaults`, `get_vault_context`). Verify that the root `AGENTS.md` lets a Projektskill define project-local `type:` values.
2. Choose a `case_prefix` (2–5 uppercase ASCII letters, unique across the vault, e.g. `EKB`). `Backlog.md` appends `T` to form the task prefix. Confirm the documentation language under the vault language policy (YAML keys and values stay English).
3. Decide the opt-in module in `AGENTS.md`: `dossiers` (Epic hubs, default `disabled`). Communication intake (`sources/communication/`) is owned by `project-wiki`.
4. Bind `project-wiki` in `AGENTS.md` `## Setup`: `wiki_root: projects/<x>/`, `entry_hub: +<X>` (without `.md`), and `exclude_subpaths` (§2).
5. Create the root files:
   - `projects/<x>/AGENTS.md` from `assets/project-AGENTS.md`.
   - `projects/<x>/+<X>.md` from `project-wiki`'s MoC template (`type: moc`, `## Views` linking all `.base` files, Knowledge, Cases, and direct links to Epics when enabled).
   - `projects/<x>/Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md`, variant A.
   - `projects/<x>/Tasks <X>.base` and `projects/<x>/Cases <X>.base` from `assets/template-tasks.base` and `assets/template-cases.base`.
   - `projects/<x>/Knowledge <X>.base`, `projects/<x>/Sources <X>.base`, and (for standalone Git-backed project vaults) `.turbovault.yaml` via `project-wiki` using the project's `wiki_root_prefix` binding.
   - `projects/<x>/Bookmarks <X>.md` (optional) via `project-wiki`.
6. Initialize `projects/<x>/backlog/` per `backlog.md` §1. `Tasks <X>.base` is the default live task surface; render `Tasks <X>.md` via `scripts/render_tasks_digest.py` (`backlog.md` §10) only if the project explicitly opts in for non-Obsidian Git-only viewers.
7. Create Epic hubs only when `dossiers: enabled`, from `assets/template-dossier.md`, with one milestone per Epic (`backlog.md` §3).
8. Register the project in `projects/INDEX.md` with a routing abstract and a bumped `updated:` date, and add the reciprocal pointer in the area sub-index. An entry without a directory, or a directory without an entry, is a defect.
9. **No empty folders.** Create `sources/`, `knowledge/`, `cases/`, `cases/activities/`, `cases/artifacts/`, `dossiers/`, and `archive/` only with their first note.
10. Read back `AGENTS.md` and `+<X>.md`, then run the Product Workflow Lint (`verify-and-lint.md`) and the `project-wiki` Core Wiki Lint.

## 2. Mandatory Skills & Binding (`AGENTS.md` `## Setup`)

```text
Projekttyp: product-project
Containertyp: vault
Mandatory skills: hermes-projects, product-project, project-wiki, vault-ops, turbovault-use
wiki_root: projects/<x>/            (wiki_root_prefix is derived from it)
entry_hub: +<X>
exclude_subpaths: [backlog/, cases/]
  + dossiers/                       when dossiers: enabled
dossiers: disabled | enabled
```

- `project-wiki` owns `sources/` (including `sources/communication/`) and `knowledge/`. Its Core lint skips every `exclude_subpaths` entry, so the Case and backlog content is never linted against wiki rules.

## 3. Adopt a `flat` Project

Follow the `hermes-projects` adoption rules. Never restructure existing notes without explicit approval.

1. Inventory active notes with flat single-table SQL (`path`, `type`, `status`, `case_id`) and capture every page of `graph_report(kind="broken_links")` as `(source_file, target)` pairs.
2. Classify each note: `sources/` and `knowledge/` (`project-wiki`), `cases/` and `cases/artifacts/` (this skill), epics (`dossiers/`), root hubs, or `inbox/` (items that belong in another project).
3. Propose a mapping grid (old path → target path, `case_id`, `status`, Epic `topics:`). Check for vault-wide case-insensitive basename collisions and ban `Draft`, `Entwurf`, `WIP`, and `Final` in `cases/artifacts/` filenames.
4. Wait for approval, then move and edit through TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
5. Run the lint cycle and compare the broken-link pairs against the baseline. Hand over for user inspection before declaring the adoption complete.

## 4. Migrate `product-project v1.0.x` → `v2.0.0`

Read-only assessment first. Use a single flat inventory, then read every suspected exception.

1. **Workflow status & retired keys:** remove `case_kind:` from every Case (removed in v2.0.0); map Case `status: done` → `closed`; leave `status: draft | open | active | blocked | rejected` unchanged.
2. **Retire `cases/product/`.** Map every file in it to `cases/artifacts/` (`type: artifact`) or to the Case hub. Map by document kind:
   - `<CASE-ID> REQ <Title>.md` (requirement): fold its constraints into the Case's `## Acceptance Criteria` (numbered) when they are criteria. Keep the requirement as a general artifact only when it holds substantive content that the criteria cannot carry. Never drop a unique constraint silently.
   - `<CASE-ID> CON <Title>.md` (concept, `CON-a` for complex Cases): → `cases/artifacts/<CASE-ID> CON <Title>.md`, with the CON structure from `template-concept.md`. Status: `draft` → `draft`; `reviewed` → `reviewed` (keep `reviewed_on:` exactly); `evaluated` → `reviewed` only when a recorded review date exists, otherwise `draft` on the approval list.
   - `<CASE-ID> EVA <Title>.md` (evaluation): → `cases/artifacts/<CASE-ID> EVA <Title>.md`. `draft` → `draft`; `decided` → `reviewed` only when the note records an explicit human acceptance, with that date as `reviewed_on:`; otherwise `draft` on the approval list. Move `chosen:` into the body's Verdict section.
   - `<CASE-ID> SPEC <Title>.md`: → `cases/artifacts/<CASE-ID> SPEC <Title>.md`. `reviewed` keeps `reviewed_on:`. `active` → `final` only with recorded acceptance, otherwise `reviewed`. `stale` → `superseded` with `superseded_by:` when a successor exists, otherwise `draft` on the approval list.
   - Strip Draft, Entwurf, WIP, and Final from every filename. Multi-concept suffixes (`CON-a`) stay in the filename.
3. **Remove retired relations** from the migrated files: `requirement:`, `concept:`, `evaluation:`, `implementation_status:`, `ticket:`, `case_kind:`, `origin:`. Preserve every other provenance key unless its removal is part of the approved mapping.
4. **Rewrite Case hubs** to the v2.0.0 anatomy (`template-case.md`): `## Problem`, `## Motivation`, `## Acceptance Criteria`, `## Log`, `## Deliverables`, `## Tasks`. Existing solution text moves to a CON artifact, never deletes. Keep existing Log lines. Do not invent times for date-only entries; leave them date-only and list them for the user if times matter. New entries use `YYYY-MM-DD HH:MM`.
5. **Migrate checkboxes to tickets.** Each open `- [ ]` in a Case or artifact becomes one ticket (`backlog.md` §2 for ticket types; the Epic milestone when `dossiers` is enabled) with the governing artifact in the Documentation field, then the checkbox line is removed and replaced by a `## Tasks` wikilink. Completed `- [x]` lines are not imported as history; confirm that the Case Log records them, and add a missing Log line only.
6. **Create Epic hubs and milestones** when `dossiers` is enabled (§1, step 7). Map each Case to its Epic(s) through `topics:` and the Epic's `## Cases` section.
7. **Backlog board.** Set `statuses` to `["To Do", "In Progress", "Review", "Done"]` in `backlog/config.yml`, and remove labels the project no longer uses.
8. **Task surface & Bases.** Create `Tasks <X>.base`, `Cases <X>.base`, and `Sources <X>.base` (linking them under `## Views` in `+<X>.md`). Replace `Tasks <X>.md` with `Tasks <X>.base`, or re-render it only when opting into the deprecated Markdown digest (`backlog.md` §10).
9. **Knowledge-side mappings** (`sources/`, `knowledge/`, and `Knowledge <X>.base` updates) belong to `project-wiki`. Apply them in the same approved batch; do not duplicate wiki migration rules here.
10. **Rewrite `AGENTS.md`** to the `## Setup` shape in §2, keeping the `hermes-projects` five-section layout.
11. Show the complete approval list: ambiguous mappings, date gaps, status decisions, and removed tickets. Apply only after approval, via TurboVault `move_note` and targeted frontmatter edits. Read back every migrated target to check status, dates, provenance, and links. Remove `cases/product/` only when it is empty.
12. Run the Product Workflow Lint and the `project-wiki` Core Wiki Lint, and report structural conformity separately from grounding and human review status.

## 5. Migrate `knowledge-project` → `product-project`

`knowledge-project` already uses the same Case paths and a vault-hosted `backlog/`, so the migration is smaller. Assess read-only first.

1. **AGENTS.md:** `Projekttyp: product-project`, Mandatory skills per §2, `wiki_root` and `exclude_subpaths` bound. Keep `dossiers` enabled only if Epics are actually in use.
2. **Dossiers → Epics.** Keep `dossiers/` notes only when Epics are used. Then set `type: dossier` and the statuses `active | archived`, and move each Epic's `## Cases` into `### Active`, `### Draft`, `### Closed`.
3. **Milestones.** Current milestones named `<CASE-ID> <Title>` do not render as Epics. Re-assign each open ticket to its Epic milestone through the Backlog CLI (`backlog-use`) or leave it unmilestoned (Maintenance). Archive an old Case milestone only after all its tickets are re-linked. Never edit `backlog/` files through TurboVault.
4. **Ticket types.** Every ticket gets exactly one type (`feature | enhancement | chore | bug | task`). Map by its existing kind and list the ambiguous ones for approval.
5. **Labels.** The Product Flow uses only `step:*` labels, the skill-owned `fact-review` label, and the project's registered workstream labels. Dossier-specific context labels (`@waiting`, `@check`, `@phone`, location tags) are not part of this flow. Keep one only when the project declares it in `AGENTS.md`, and put the rest on the approval list.
6. **Modules.** `correspondence` and `document-review` belong to `dossier-project`. Any legacy communication notes move into `sources/communication/` through `project-wiki` (zero `case_id:`) with immediate Case link-on-ingest.
7. **Case status.** `done` → `closed` (if still present); `case_kind:` removed.
8. **Task surface, Bases & Chronology.** Create `Tasks <X>.base`, `Cases <X>.base`, and `Sources <X>.base` (linked under `## Views` in `+<X>.md`); retire `Tasks <X>.md` unless opted in for non-Obsidian viewers; keep `Chronology <X>.md` as is.
9. Run the Product Workflow Lint and `project-wiki` Core Wiki Lint, then compare broken-link pairs against the baseline and hand over for inspection.

## 6. Knowledge Onboarding (`grill-me`)

For sparse projects, start with a structured interview using `grill-me`: product purpose, domain rules and constraints, people, systems, schedules, and glossary (for initial lookup data and knowledge via `project-wiki`), and the current solution state. Then:

1. Optionally ingest baseline documents into `sources/documents/` through `project-wiki`.
2. Optionally preserve the verbatim `grill-me` interview protocol in `sources/braindumps/` through `project-wiki`.
3. Compile initial knowledge and masterdata from those sources through `project-wiki` (compile, Tier-2 grounding, and single human review gate).
4. Create the first Cases (`open`) for the agreed problems. Create Epics only when `dossiers` is enabled and the user agrees.

## 7. External Integration (e.g. a `cs-project`)

When a `cs-project` consumes a `product-project` as an external knowledge source:

- Declare the product vault name and subtree in the `cs-project`'s `AGENTS.md` as **read-only** unless explicitly requested.
- Ownership: `product-project` owns Cases, artifacts, Epics, and the backlog; `project-wiki` owns `sources/` and `knowledge/`; `cs-project` owns its repositories and compliance deliverables.
- Reference across the boundary by link or identifier. Never mirror the same content in both places.
