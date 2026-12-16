# Initialize, Adopt, Migrate, or Onboard a `dossier-project`

Use this reference to set up a new `dossier-project` at a standalone or embedded vault root, adopt a `flat` project, handle a legacy `v3.0.x` project, migrate a `knowledge-project`, or onboard sparse knowledge via `grill-me`. Read the Legacy v3.0.x Guard first if the project's `AGENTS.md` still declares an older version.

## 1. Legacy v3.0.x Guard (normative, SPEC F-01)

**Scope:** Any project whose `AGENTS.md` declares `dossier-project (v3.0.0)` (or another `v3.0.x`) **without** `project-wiki` under `Mandatory skills` (do not trigger merely because a `v4.9.0+` `AGENTS.md` omits `backlog: enabled`).

For these projects, until an approved migration to the current standalone/embedded + `project-wiki` baseline runs:

1. **Implicit project-wiki:** Load `project-wiki` for `sources/` and `knowledge/` even though `Mandatory skills` does not list it, using the project's declared `wiki_root` and `entry_hub` (legacy shared vault: `projects/<x>/`, `+<X>`).
2. **Leave task surfaces untouched:** Keep in-vault `- [ ]` tasks inside `cases/` and the `Aufgaben <X>.md` task hub (the `template-task-hub` behaviour of `v3.0.x`) exactly as they are. Report them as **known legacy exceptions** in lint, not as failures.
3. **No rollout on the side:** Do **not** initialize `backlog/`, do **not** rewrite `AGENTS.md`, and do **not** render a Backlog digest over the legacy `Aufgaben <X>.md`, until the approved combined migration runs (§4.1).
4. Dossier and case work otherwise follows `SKILL.md` and `references/case-and-dossier-workflow.md`. Read-only assessments are always allowed.

## 2. Set Up a New `dossier-project` (v4.10.0)

Preconditions: `Containertyp: standalone` (`Projektform: vault`) or `Containertyp: embedded` (`Projektform: hybrid`, vault in a subdirectory of the workdir). **Git is required:** the standalone vault or the enclosing workdir must be an initialized Git repository with a baseline commit, and the vault must be registered in TurboVault (for `standalone`, with `.turbovault.yaml` and `write_backend: git`).

1. Confirm the active vault (`list_vaults`, `get_vault_context`) and verify Git is initialized (`git status`).
2. Choose a `case_prefix`: 2–5 ASCII letters, unique across the project/vault (e.g. `ERBDI`, `WHV`, `JOB`). Backlog appends `T`. Confirm the documentation language (YAML schema keys and values stay English).
3. Create the root files at `<wiki_root_prefix>` (vault root for `standalone`/`embedded`):
   - `AGENTS.md` from `assets/project-AGENTS.md`. Declare `Projektform`, `Containertyp`, `Projekttyp: dossier-project`, `case_prefix`, `correspondence`, `document-review`, `publication`, and the versioned `Mandatory Skills` (`hermes-projects`, `dossier-project`, `project-wiki`, `backlog-use`, `vault-ops`, `turbovault-use`) plus optional capture skills. When the project uses money records, add `project-ledger` under `Mandatory Skills` with config only (archive project key/path, path deviations; generic conventions stay in the skill; interpreter is resolved by the skill launcher, optional `LEDGER_PYTHON` env override). For `standalone` vaults, `wiki_root: .` and `entry_hub: INDEX` are implicit defaults (no `exclude_subpaths` needed). (For `embedded`, keep the enclosing workdir's `AGENTS.md` as the workdir manual and link to the vault's `AGENTS.md` per `hermes-projects`.)
   - `INDEX.md`: entry hub with `type: moc` (legacy `+<X>.md` remains supported). Start from the `project-wiki` MoC template (including `## Views` linking all `.base` files) and add direct links under `## Dossiers`, `## Cases` (Active, Draft, Closed), and `## Knowledge`.
   - `Chronology <X>.md` (DE: `Chronologie <X>.md`) from `assets/template-utility.md`. Leave it hand-written and newest first; do not pre-fill it with a setup line.
   - `Tasks <X>.base` (DE: `Aufgaben <X>.base`) and `Cases <X>.base` from `assets/template-tasks.base` and `assets/template-cases.base`.
   - `Knowledge <X>.base`, `Sources <X>.base`, and `.turbovault.yaml` via `project-wiki` using the project's `wiki_root_prefix` binding (which keeps `sources/communication` out of `immutable:` for growing-thread regeneration).
   - `Bookmarks <X>.md` (optional) is owned by `project-wiki`.
4. Initialize `<wiki_root_prefix>backlog/` as in `references/backlog.md` §1 (`--no-git --defaults --task-prefix <CASE_PREFIX>T --zero-padded-ids 3 --integration-mode none`). `Tasks <X>.base` is the default task surface; render `Tasks <X>.md` / `Aufgaben <X>.md` via `scripts/render_tasks_digest.py` (`references/backlog.md` §6a) only if the project explicitly opts in for non-Obsidian Git-only viewers.
5. **No empty class folders:** Do not pre-create `sources/`, `knowledge/`, `dossiers/`, `cases/`, or `archive/`. Each folder appears with its first note.
6. Read back `AGENTS.md` and `INDEX.md` (or `<entry_hub>.md`). Verify with `references/verify-and-lint.md` (Workflow Lint) and the `project-wiki` Core Wiki Lint, plus `query_base` once `knowledge/` has notes.

## 3. Adopt a `flat` Project

Follow `hermes-projects` adoption rules. Never restructure existing notes without explicit user approval.

1. Inventory existing notes with flat SQL (`WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%'`) and capture every page of `graph_report(kind="broken_links")` as `(source_file, target)` pairs.
2. Propose a mapping grid: old path → target folder and filename, `case_id`, `status`, and dossier links in `dossiers:`. Check for vault-wide basename collisions and ban `Draft`, `Entwurf`, `WIP`, and `Final` in `cases/artifacts/` filenames.
3. Wait for explicit approval, then apply moves and edits through TurboVault (`move_note`, `edit_note`, `update_frontmatter`).
4. Run the lint cycle and compare the broken-link pairs against the baseline. Hand over for user inspection before calling the adoption complete.

## 4. Migrations (Read-Only First)

Any migration assessment is **strictly read-only** until the user approves the exact mapping. Apply any project-specific combined-rollout gate only to the legacy projects that declare it; it is not a prerequisite for unrelated conversions.

Before proposing a conversion from another project type:

1. Read both manuals for an embedded vault, resolve the registered vault, and verify `git status --short --branch` and `git log -1 --oneline` in the owning repository. If a baseline commit is missing, obtain commit authorization before creating it; baseline approval does not approve restructuring.
2. Inventory exact source paths and baseline broken-link pairs. Build a mapping with one disposition per source file: keep, move, split, or remove. Reconcile the mapping against the inventory programmatically, including manuals, context notes, indexes, and inbox drops; abbreviated filenames and an asserted total are not a complete migration manifest.
3. Preserve existing source bodies, epistemic state, original storage, and date precision. Distinguish document dates from retrieval or conversion dates; omit an unverified filename date rather than filling an unknown day with the first of a month. Mark unresolved types and destinations as decisions, not executable mappings.
4. Obtain approval of the exact mapping and initial case/task scope, then use the target setup and adoption workflows. Keep the enclosing workdir and its embedded vault in place unless relocation was separately requested.
5. Verify the resulting inventory and link delta, run both lints, and report migration completion separately from skill script tests; passing script tests does not establish that a live vault was migrated. Collect every broken-link page, deduplicate `(source_file, target)` pairs, and classify note links, conversion assets, and intentional out-of-vault references separately. Compare the sets with the baseline; do not infer that all remaining failures are image placeholders from a truncated page or suppress them solely by filename pattern. Check the actual referenced files before calling asset failures pre-existing or harmless.
6. Read back the effective manuals at both workdir and vault level and confirm the new project type, companion skills, entry hub, and container bindings agree with the migrated structure. If a protected manual still needs user action, supply the smallest exact replacement and report a partial migration with that acceptance criterion outstanding; a proposed manual in chat is not an applied update. Keep the completion reply concise: result, verification scope, remaining blockers, and next decision.

### 4.1 `dossier-project v3.0.x → v4.x` (legacy `v3.0.x` projects)

1. **AGENTS.md:** Keep `Projekttyp: dossier-project`. Add `project-wiki` and `backlog-use` to `Mandatory Skills` with adopted versions (`assets/project-AGENTS.md`). Omit `exclude_subpaths` (`project-wiki` uses positive-list scoping) and declare `wiki_root` / `entry_hub` only when non-default.
2. **Backlog:** Initialize `backlog/` (§2 step 4). Create one milestone per active, open, or blocked case. Migrate open in-vault `- [ ]` tasks from `cases/*.md` into `backlog/` with `-m "<CASE-ID> <Title>"` and `--doc`, and link each task once to exactly one case. Remove the migrated checkboxes from `cases/*.md`. Replace `Aufgaben <X>.md` with `Tasks <X>.base` / `Aufgaben <X>.base` (or opt-in rendered digest only for non-Obsidian viewers).
3. **Sources and knowledge:** Apply `project-wiki`'s migration across `sources/`, `knowledge/`, and `Knowledge <X>.base` in the same approved change, under `project-wiki`'s rules (without duplicating wiki migration rules here).
4. **Conformity:** Quote every YAML scalar containing `: `. Remove `dossier_id:` everywhere. Replace list-valued `cases:`, `dossier:`, and `sources:` frontmatter with scalar `case_id:` and `dossiers:` dossier wikilinks. Convert trailing `Quellen:` footers to `## Quellen` / `## Citations`.
5. **Verification:** Run the Workflow Lint and the Core Wiki Lint, confirm zero newly broken links across all `graph_report` pages, and hand over for an inspection round.

### 4.2 `knowledge-project → dossier-project` (legacy transitional projects)

1. **AGENTS.md:** Switch `Projekttyp` to `dossier-project` using `assets/project-AGENTS.md` (`Mandatory Skills`: `hermes-projects`, `dossier-project`, `project-wiki`, `backlog-use`, `vault-ops`, `turbovault-use` with adopted versions). Omit `exclude_subpaths` and declare `wiki_root` / `entry_hub` only when non-default.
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
| `Aufgaben <X>.md` (task hub) | `Tasks <X>.base` / `Aufgaben <X>.base` | Create from `assets/template-tasks.base` (opt-in `render_tasks_digest.py` only for non-Obsidian viewers). |
| Ambiguous mapping | Approval list | Never invent approval history. |

## 5. Knowledge Onboarding (`grill-me`)

When starting a dossier-project with sparse documentation:

1. Run a structured interview with the `grill-me` skill covering the real-world affair and goal, the core long-lived subject areas (initial `dossiers/`), key contacts, assets, schedules, and the standing legal or factual baseline.
2. Optionally ingest baseline documents into `sources/documents/` through `project-wiki`.
3. Create initial `dossiers/<Title>.md` hubs (`status: active`), and let `project-wiki` create user-confirmed lookup notes in `knowledge/masterdata/`.
4. Optionally preserve the verbatim `grill-me` interview protocol in `sources/braindumps/` through `project-wiki`.
5. Compile initial wiki knowledge from those sources through `project-wiki`'s compile, Tier-2 grounding, and human review workflow. Link promoted facts from `+<X>.md` and the relevant dossiers' `## Reference Knowledge` / `## Grundlagenwissen`.
