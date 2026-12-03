# Vault-Hosted `Backlog.md` Workflow (`projects/<x>/backlog/`)

Use this reference whenever initializing, querying, editing, linking, or rendering operative tasks, docs, or decisions in `projects/<x>/backlog/`.

## 1. Placement & Initialization (Vault-Hosted for `vault` and `hybrid`)

Every `knowledge-project` (`Containertyp: vault` — both `Projektform: vault` and `Projektform: hybrid`) hosts its `Backlog.md` directory **inside the vault** at `projects/<x>/backlog/`. Keeping `backlog/` inside the vault guarantees live `[[Wikilinks]]`, TurboVault `get_links` / `graph_report` / `move_note` integrity across `backlog/decisions/` ↔ `knowledge/facts/` ↔ `cases/`, and Obsidian Sync + mobile visibility. *(Pure code-only team repositories without a `knowledge-project` vault are outside this skill's scope.)*

Initialize once from the project directory (`<CASE_PREFIX>` is ≤ 5 ASCII letters; `Backlog.md` `--task-prefix` accepts **letters only**, no hyphens):

```bash
cd "<vault_root>/projects/<x>" && \
backlog init "<Project Name>" \
  --no-git \
  --defaults \
  --task-prefix <CASE_PREFIX>T \
  --zero-padded-ids 3 \
  --integration-mode none
```

- **Collision-free IDs:** Appending `T` produces `EKBT-001`, `WHVT-001`, `ERBDIT-001` (subtasks `EKBT-001.01`), which never collide with vault `case_id`s (`EKB-001`, `WHV-001`, `ERBDI-001`).
- **Visible folder only:** Always use `backlog/` (never `.backlog/`, which Obsidian Sync and mobile clients may skip).
- **Obsidian Tasks Global Query exclusion:** Ensure Obsidian Tasks' Global Query in `.obsidian/plugins/obsidian-tasks-plugin/data.json` includes:
  ```text
  path does not include /backlog/
  ```
  Do **not** add `backlog/` to Obsidian's *Excluded files* list (which suppresses search, graph edges, and `move_note` link updates).

## 2. Case Anchor (Milestones) & `maintenance` Escape Hatch

- **Default rule (substantive work):** Every active/open vault `case` (`cases/<CASE-ID> <Title>.md`) has a matching Backlog milestone (`backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`), giving a dedicated per-case progress view in `backlog browser` and direct CLI filtering (`backlog task list -m <CASE-ID>`). Never encode `<CASE-ID>` into the task ID and never duplicate `<CASE-ID>` as a label — keep labels strictly for workflow, GTD contexts, dossiers, and `maintenance`. Link each task via milestone, `--doc`, and body wikilink:
  ```bash
  backlog task create "<Task Title>" \
    -m "<CASE-ID> <Title>" \
    --doc "cases/<CASE-ID> <Title>.md" \
    -d "Context and link to [[<CASE-ID> <Title>]]."
  ```
- **Milestone IDs are auto-assigned and immutable:** `backlog milestone add` generates `m-N`. Never rewrite the `id:` field in `backlog/milestones/*.md` to the case ID — Backlog.md's ID↔file pairing breaks (`milestone list` truncates the displayed title, `milestone archive` can no longer resolve the milestone). The readable case anchor lives in `title: "<CASE-ID> <Title>"` (shown in the Milestones tab and resolved into `## [[<CASE-ID> <Title>]]` in `Tasks <X>.md`).
- **Case lifecycle sync:** On case rename (`move_note`), run `backlog milestone rename "<old>" "<new>"`. On case close (`status: closed | rejected`), once all tasks are `Done` or re-linked, run `backlog milestone archive "<CASE-ID> <Title>"`.
- **Escape hatch (`maintenance`):** Small housekeeping or routine fixes with no document or evidence trail (e.g., *"update lint check"*, *"submit meter reading"*) may omit a vault case and milestone and carry `-l maintenance`. If a durable insight emerges anyway, promote it directly to `knowledge/facts/` via Gate A (`references/ingest-and-compile.md`).

## 3. Strict Write-Ownership & `move_note` Coexistence

| Operation | Owner | Rule |
|---|---|---|
| Create, edit, reprioritize, change status, add AC/DoD, rename, or archive anything in `projects/<x>/backlog/` (`tasks/`, `milestones/`, `docs/`, `decisions/`, `config.yml`) | **`backlog` CLI only** | **Never** call TurboVault `write_note`, `edit_note`, `update_frontmatter`, or `move_note` targeting a file inside `backlog/`. `Backlog.md` manages filenames on title edits and depends on strict YAML + `<!-- SECTION:... -->` / `<!-- AC:... -->` markers. |
| Move or rename a **vault note** (`knowledge/facts/`, `cases/`, `sources/`, etc.) via TurboVault `move_note` | **TurboVault `move_note`** | **Permitted and safe** across `backlog/docs/`, `backlog/decisions/`, and `backlog/tasks/` — `move_note` only rewrites `[[Wikilink]]` spans in Markdown bodies and leaves Backlog YAML, section markers, and filenames intact. |
| Vault note moved when referenced in Backlog task YAML (`documentation:`, `references:`) | **`backlog` CLI follow-up** | Because YAML `documentation:`/`references:` hold plain relative path strings (not wikilinks), check open tasks via `backlog task list --json` and update via `backlog task edit <ID> --remove-doc "<old>" --add-doc "<new>"`. |

## 4. Agent Query & Execution Commands (`--json`)

Always run `backlog` from `<vault_root>/projects/<x>` (or with `BACKLOG_CWD="<vault_root>/projects/<x>"`) and prefer `--json`:

- `backlog task list --ready --json` — all unfinished tasks with satisfied dependencies (`isReady: true`), `priority`, `dueDate`, `parentTaskId`, `labels`, and AC counts.
- `backlog task list --json` — full task list (for digest rendering or cross-checking `--doc` paths).
- `backlog task list -m <CASE-ID> --json` — all tasks belonging to one vault case (matches milestone title/ID cleanly without needing `m-N`).
- `backlog task list --parent <ID> --json` — subtasks under a container/epic task.
- `backlog task <ID> --json` — full task detail plus derived `dependencyGraph` (`blockingDependencies`, `missingDependencies`).
- `backlog task create -p <PARENT-ID> "<Subtask>" -m "<CASE-ID> <Title>"` — create subtask (`<PREFIX>T-001.01`).
- `backlog task edit <ID> -s "In Progress"` / `-s "Done"` / `--dep <BLOCKER-ID>` / `--ac "<criterion>"` / `--check-ac 1`.
- **Task-to-task blockades (`--dep`):** Always link internal task dependencies via `--dep <BLOCKER-ID>` (never via prose or labels alone). `Backlog.md` derives `isReady: false` automatically until the blocker reaches `Done`, and `backlog task list --ready` excludes blocked tasks. Note: `--ready` evaluates **only `--dep`**, not custom statuses such as `Blocked`.

## 5. `backlog/docs/` & `backlog/decisions/` → KB Compile

1. Exploratory technical specs/notes live in `backlog/docs/`; option comparisons and ADRs live in `backlog/decisions/` (created/updated via `backlog doc` / `backlog decision` CLI).
2. Use `[[Wikilinks]]` inside `backlog/docs/` and `backlog/decisions/` bodies to reference `knowledge/facts/`, `sources/`, and `cases/`.
3. **Compile via Gate A (`references/ingest-and-compile.md`):**
   - *Normative decisions / principles / conventions* may compile to `knowledge/facts/` (`status: draft`) once `accepted`/`decided`.
   - *Realized system / skill behavior* compiles to `knowledge/facts/` **only** after the implementing Backlog task reaches `Done`.
   - Always carry underlying primary `sources/` citations alongside the `[[backlog/decisions/...]]` citation.
4. **Supersession cascade:** If a cited decision in `backlog/decisions/` is later marked `superseded`, `rejected`, or `deprecated`, Check 2b (`references/verify-and-lint.md`) flags every citing `knowledge/facts/` note as `status: stale`.
5. **Dossier boundary:** Source-critical dossier analyses and external deliverables (legal/financial checks, authority letters, contract reviews) stay in vault `cases/` (`activities/` and `artifacts/`), not `backlog/docs/`.

## 6. Read-Only Digest: `Tasks <X>.md` / `Aufgaben <X>.md`

Keep a read-only overview table in the project root so the user can see open work in Obsidian and on mobile without asking an agent:

1. Run the bundled deterministic renderer from the skill directory:
   ```bash
   python3 "<skill_dir>/scripts/render_tasks_digest.py" \
     --backlog-dir "<vault_root>/projects/<x>" \
     --project-name "<X>" \
     --project-slug "<x>" \
     --moc "+<X>" \
     --case-prefix "<CASE_PREFIX>" \
     --language en
   ```
   *(Use `--language de` for German projects targeting `Aufgaben <X>.md`; pass `--include-done` only if a completed section is explicitly requested — by default main tables display open tasks only and show the `Done` count in the summary.)*
2. Read the current `projects/<x>/Tasks <X>.md` (or `Aufgaben <X>.md`) via TurboVault `read_note` to obtain `expected_hash`, then write the rendered stdout via TurboVault `write_note`.
3. Refresh the digest after substantive backlog updates or on user request. Verify zero `- [ ]` checkboxes exist anywhere in the rendered note. Group headings are emitted as `## [[<CASE-ID> <Title>]]` wikilinks with titles resolved from `backlog/milestones/` and `cases/`; labels that do not match the case prefix (e.g. `@…` context labels) never affect grouping.

## 7. Review Staging & Status Vocabulary (Drafts, Custom Statuses, Context Labels)

Three orthogonal workflow knobs in `backlog/`; keep their meanings distinct:

- **Drafts = unreviewed agent proposals:** `backlog draft create "<title>" [flags]` stages a task in `backlog/drafts/` under its own `DRAFT-xxx` ID — invisible to `task list`, `board`, and the `Tasks <X>.md` digest. Review in `backlog browser` (or `backlog draft list` / `view`), then `backlog draft promote DRAFT-xxx` — promote by the **`DRAFT-xxx` ID**, not the task or case prefix (the task ID does not exist yet) — to mint the real `<CASE_PREFIX>T-xxx` task in `To Do`, or `backlog draft archive DRAFT-xxx` to discard. Use this when the user wants to review agent-created tasks before they hit the board.
- **Custom statuses = board vocabulary:** `statuses:` in `backlog/config.yml` adds columns (e.g. `["Backlog", "To Do", "In Progress", "Done"]`); `defaultStatus` sets the creation-time status. A `Backlog`/`Someday` column means *approved but deferred* — distinct from a draft, which is *not yet approved*. A `Blocked` column visually separates externally blocked tasks on the board, though `backlog task list --ready` still includes them unless filtered by status.
- **Workflow & GTD context labels (two-tier split):**
  - **Skill-owned English workflow labels** (keep schema-level tags English across all projects):
    - `@waiting` — blocked externally by a third party / pending reply (no internal `--dep` task; default alternative to a `Blocked` column).
    - `@check` — active check or follow-up driven by `--due-date` + `--comment` (single-date or recurring **roll-forward**: keep `To Do`, log the check outcome via `backlog task edit <ID> --comment "YYYY-MM-DD: ..."`, and advance `--due-date` to the next check date; set `Done` only when permanently settled).
    - `@agent` — executable or fully preparable by the agent.
    - `@phone` — requires a phone call during business hours.
  - **Project-owned context labels** (declared concisely in `projects/<x>/AGENTS.md` without repeating skill workflow labels): physical presence locations (`@hamburg`, `@wilhelmshaven` — leave the default desk/home location unlabelled and name that default once in `AGENTS.md`), dossier slugs, and cross-cutting topics.
  - Select the smallest useful project vocabulary before registering it: identify real action constraints, name the unlabelled default once, then add durable workstream/topic labels for filtering. A review context such as `@review` can be useful without physical-location contexts or dossiers. Do not manufacture `@waiting` or `@phone` usage where the project has no external waiting or calls, and do not treat a repository/tool boundary as a context unless it changes when work can be done.
  - Attach alongside the milestone (`backlog task create "..." -m "<CASE-ID> <Title>" -l @hamburg`) and register only the applicable workflow labels plus the project's context/workstream labels in `backlog/config.yml` `labels:` for CLI/UI selection (`maintenance` remains valid alongside `labels:`).
