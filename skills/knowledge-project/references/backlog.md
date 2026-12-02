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

## 2. Case Anchor & `maintenance` Escape Hatch

- **Default rule (substantive work):** Every substantive task belongs to a vault `case` (`cases/<CASE-ID> <Title>.md`). Never encode `<CASE-ID>` into the task ID; link via CLI metadata and body wikilinks:
  ```bash
  backlog task create "<Task Title>" \
    -l <CASE-ID> \
    --doc "cases/<CASE-ID> <Title>.md" \
    -d "Context and link to [[<CASE-ID> <Title>]]."
  ```
- **Escape hatch (`maintenance`):** Small housekeeping or routine fixes with no document or evidence trail (e.g., *"update lint check"*, *"submit meter reading"*) may omit a vault case and carry `-l maintenance`. If a durable insight emerges anyway, promote it directly to `knowledge/facts/` via Gate A (`references/ingest-and-compile.md`).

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
- `backlog task list --parent <ID> --json` — subtasks under a container/epic task.
- `backlog task <ID> --json` — full task detail plus derived `dependencyGraph` (`blockingDependencies`, `missingDependencies`).
- `backlog task create -p <PARENT-ID> "<Subtask>" -l <CASE-ID>` — create subtask (`<PREFIX>T-001.01`).
- `backlog task edit <ID> -s "In Progress"` / `-s "Done"` / `--dep <BLOCKER-ID>` / `--ac "<criterion>"` / `--check-ac 1`.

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
3. Refresh the digest after substantive backlog updates or on user request. Verify zero `- [ ]` checkboxes exist anywhere in the rendered note.
