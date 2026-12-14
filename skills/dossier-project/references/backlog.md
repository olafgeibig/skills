# Vault-Hosted `Backlog.md` Workflow — Dossier Flow (`<wiki_root_prefix>backlog/`)

Use this reference whenever initializing, querying, editing, linking, or rendering operative tasks, docs, or decisions in `<wiki_root_prefix>backlog/`. Milestones here are **Case** milestones (`1 Case = 1 Milestone`). Normal Case tasks stay untyped; `--type chore` is the unified unmilestoned housekeeping escape hatch (matching `product-project`, retiring `-l maintenance`). Product Flow `step:*` labels belong to `product-project`.

## 1. Placement & Initialization

Every `dossier-project` (`Containertyp: standalone | embedded`, Git-backed) hosts its `Backlog.md` directory **inside the vault** at `<wiki_root_prefix>backlog/`. This keeps `[[Wikilinks]]`, `get_links`, `graph_report`, and `move_note` integrity across `backlog/decisions/` ↔ `knowledge/` ↔ `cases/`, and keeps Obsidian Sync and mobile visibility.

Initialize once from `<wiki_root_prefix>` (the vault root for `standalone`/`embedded`). `<CASE_PREFIX>` is 2–5 ASCII letters, because `Backlog.md` accepts letters only in `--task-prefix`:

```bash
cd "<vault_root>/<wiki_root_prefix>" && \
backlog init "<Project Name>" \
  --no-git \
  --defaults \
  --task-prefix <CASE_PREFIX>T \
  --zero-padded-ids 3 \
  --integration-mode none
```

- **Collision-free IDs:** Appending `T` yields `EKBT-001` (subtasks `EKBT-001.01`), which never collides with vault `case_id`s such as `EKB-001`.
- **Visible folder only:** Use `backlog/`, never `.backlog/`, which Obsidian Sync and mobile clients may skip.
- **Obsidian Tasks Global Query:** Its query in `.obsidian/plugins/obsidian-tasks-plugin/data.json` must include `path does not include /backlog/`. Do **not** add `backlog/` to Obsidian's *Excluded files*, because that suppresses search, graph edges, and `move_note` link updates.
- **Legacy projects:** A `v3.0.x` project without `project-wiki` under `Mandatory skills` does not initialize `backlog/` until the approved migration runs (`references/init-project.md` §1).

## 2. Case Anchor (Milestones) & Unmilestoned Escape Hatches (`--type chore`, `fact-review`)

- **Default rule (substantive work):** Every open or active vault case (`cases/<CASE-ID> <Title>.md`) has exactly one milestone, created with `backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`. This gives a per-case progress view and clean CLI filtering (`backlog task list -m <CASE-ID>`). Never encode `<CASE-ID>` into a task ID and never repeat it as a label. Link each task through the milestone, `--doc`, and a body wikilink:
  ```bash
  backlog task create "<Task Title>" \
    -m "<CASE-ID> <Title>" \
    --doc "cases/<CASE-ID> <Title>.md" \
    -d "Context and link to [[<CASE-ID> <Title>]]."
  ```
- **Milestone IDs are auto-assigned and immutable:** `backlog milestone add` generates `m-N`. Never rewrite the `id:` field in `backlog/milestones/*.md` to the case ID, because the ID↔file pairing breaks. The readable anchor is `title: "<CASE-ID> <Title>"`, which appears in the Milestones tab and resolves into `## [[<CASE-ID> <Title>]]` in the digest.
- **Lifecycle sync:** On case rename (`move_note`), run `backlog milestone rename "<old>" "<new>"`. On case close or rejection, after all tasks are `Done` or re-linked, run `backlog milestone archive "<CASE-ID> <Title>"`.
- **Escape hatches (`--type chore`, `fact-review`):**
  - `--type chore` — technical vault/migration housekeeping or small standalone maintenance with no Case or milestone (unified with `product-project`, retiring `-l maintenance`; never park open vault TODOs in `AGENTS.md`). If a durable insight emerges, promote it through `project-wiki`'s readiness and compile flow (`project-wiki`'s `ingest-and-compile.md`).
  - `fact-review` — standalone skill-owned unmilestoned escape hatch for items emitted by `project-wiki`'s **Review-Escalation Hook**. Create or update **one** open unmilestoned ticket with `-l fact-review` and `--ref` paths (reusing an existing open `fact-review` ticket rather than creating duplicates).

## 3. Strict Write-Ownership & `move_note` Coexistence

| Operation | Owner | Rule |
|---|---|---|
| Create, edit, reprioritize, change status, add AC or DoD, rename, or archive anything in `<wiki_root_prefix>backlog/` (`tasks/`, `milestones/`, `docs/`, `decisions/`, `config.yml`) | **`backlog` CLI only** | **Never** call TurboVault `write_note`, `edit_note`, `update_frontmatter`, or `move_note` on a file inside `backlog/`. `Backlog.md` manages filenames on title edits and depends on strict YAML and `<!-- SECTION -->` / `<!-- AC -->` markers. |
| Move or rename a **vault note** (`knowledge/`, `cases/`, `sources/`, …) via TurboVault `move_note` | **TurboVault `move_note`** | Permitted and safe across `backlog/docs/`, `backlog/decisions/`, and `backlog/tasks/`. It rewrites `[[wikilink]]` spans in Markdown bodies and leaves YAML, section markers, and filenames intact. |
| A vault note referenced in task YAML (`documentation:`, `references:`) is moved | **`backlog` CLI follow-up** | These hold plain path strings, not wikilinks. Find affected open tasks with `backlog task list --json` and run `backlog task edit <ID> --remove-doc "<old>" --add-doc "<new>"`. |

## 4. Agent Query & Execution Commands (`--json`)

Run `backlog` from the project root (`<vault_root>/<wiki_root_prefix>` — the vault root for `standalone`/`embedded`, `projects/<x>/` for a legacy shared vault) or set `BACKLOG_CWD`, and prefer `--json`:

- `backlog task list --ready --json` — unfinished tasks whose dependencies are satisfied (`isReady: true`).
- `backlog task list --json` — full list, for digest rendering or checking `--doc` paths.
- `backlog task list -m <CASE-ID> --json` — all tasks of one case (matches the milestone title cleanly, no `m-N` needed).
- `backlog task list --parent <ID> --json` — subtasks of a container task.
- `backlog task <ID> --json` — task detail with derived `dependencyGraph` (`blockingDependencies`, `missingDependencies`).
- `backlog task create -p <PARENT-ID> "<Subtask>" -m "<CASE-ID> <Title>"` — subtask (`<PREFIX>T-001.01`).
- `backlog task edit <ID> -s "In Progress"` / `-s "Done"` / `--dep <BLOCKER-ID>` / `--ac "<criterion>"` / `--check-ac 1`.
- **Task-to-task blockades (`--dep`):** Always express internal dependencies as `--dep <BLOCKER-ID>`, never in prose or labels alone. `isReady` becomes false until the blocker is `Done`. `--ready` evaluates **only `--dep`**, not custom statuses such as `Blocked`.

## 5. `backlog/docs/` & `backlog/decisions/` → Check 2b and Compile

1. Exploratory notes live in `backlog/docs/`. Option comparisons and ADRs live in `backlog/decisions/` (created with the `backlog doc` / `backlog decision` CLI).
2. Use `[[Wikilinks]]` in these bodies to reference `knowledge/`, `sources/`, and `cases/`.
3. **Compile through `project-wiki`'s readiness filter** (`project-wiki`'s `ingest-and-compile.md`):
   - Normative decisions, principles, and conventions become compile candidates for `project-wiki` once `decided`.
   - Realized system or skill behaviour compiles only after the implementing task reaches `Done`.
   - Always carry the underlying primary `sources/` citations alongside the `[[backlog/decisions/...]]` reference.
4. **Supersession cascade (Check 2b):** When a decision in `backlog/decisions/` becomes `superseded`, `rejected`, or `deprecated`, `references/verify-and-lint.md` (Check 2b) hands the hit path to `project-wiki`'s External Supersession Hook.
5. **Review-Escalation Hook reception:** When `project-wiki` emits a Review-Escalation Hook payload, bundle the flagged paths into **one** open unmilestoned ticket without `--type` using `-l fact-review` and `--ref` (reusing an existing open `fact-review` ticket).
6. **Dossier boundary:** Source-critical analyses and external deliverables (legal or financial checks, authority letters, contract reviews) stay in `cases/activities/` and `cases/artifacts/`, not in `backlog/docs/`.

## 6. Live Task Surface: `Tasks <X>.base` (Default)

`Tasks <X>.base` (DE: `Aufgaben <X>.base`, from `assets/template-tasks.base`) replaces `Tasks <X>.md` as the default task surface in Obsidian and TurboVault (`query_base`), querying `<wiki_root_prefix>backlog/tasks/*.md` YAML frontmatter directly (`id`, `title`, `status`, `priority`, `labels`, `assignee`, `due_date`, `milestone`, `ordinal`, `updated_date`) with zero manual re-rendering.

- **Views:** `Priority / Due Soon` (`status != "Done"` and `priority == "high"` or `due_date != ""`, sorted by `due_date ASC`, `priority ASC`, `ordinal ASC`), `All Open` (`status != "Done"`), and `Done` (`status == "Done"`).
- **`milestone: m-N` display trade-off:** `Backlog.md` stores opaque `milestone: m-N` IDs in task frontmatter (while human-readable `<CASE-ID> <Title>` strings live in `backlog/milestones/`). `Tasks <X>.base` therefore sorts and filters primarily by `priority`, `due_date`, `status`, `labels`, `assignee`, and `title`, displaying `milestone` as a secondary column. Resolve human-readable milestone titles via `backlog milestone list` or `backlog browser`.
- Link `[[Tasks <X>.base]]` (alongside `[[Cases <X>.base]]`, `[[Sources <X>.base]]`, and `[[Knowledge <X>.base]]`) under `## Views` in `+<X>.md`.

### 6a. Opt-In Read-Only Markdown Digest: `Tasks <X>.md` / `Aufgaben <X>.md` (Deprecated)

`render_tasks_digest.py` and `Tasks <X>.md` are **deprecated as the default** and retained strictly as an **opt-in** for non-Obsidian Git-only viewers. When opted in:

1. Render with the bundled deterministic script (`scripts/render_tasks_digest.py`, relative to this skill directory):
   ```bash
   python3 "<skill_dir>/scripts/render_tasks_digest.py" \
     --backlog-dir "<vault_root>/<wiki_root_prefix>" \
     --project-name "<X>" \
     --project-slug "<x>" \
     --moc "+<X>" \
     --case-prefix "<CASE_PREFIX>" \
     --language en
   ```
   Use `--language de` for German projects (`Aufgaben <X>.md`). Pass `--include-done` only when a completed section is requested. The main tables show open tasks; the summary line shows the done count.
2. Read the current `<wiki_root_prefix>Tasks <X>.md` (or `Aufgaben <X>.md`) with TurboVault `read_note` to obtain `expected_hash`, then write the stdout with TurboVault `write_note`.
3. Refresh after substantive backlog updates, at case close, or on request. Verify zero `- [ ]` checkboxes in the rendered note.
4. **Grouping:** Each open task is grouped under `## [[<CASE-ID> <Title>]]` when its milestone title starts with the case ID, resolved from `backlog/milestones/` and `cases/`. Tasks without a case milestone, including `--type chore` housekeeping and `-l fact-review` escalation tickets, fall under `## Maintenance / Unassigned` (DE: `## Wartung / Sonstige`). Context labels such as `@hamburg` never affect grouping.

## 7. Review Staging & Status Vocabulary

Three orthogonal knobs; keep their meanings distinct:

- **Drafts = unreviewed agent proposals:** `backlog draft create "<title>" -d "<description>" -a <assignee> -s <status> -l <labels>` stages a task under a `DRAFT-xxx` ID, invisible to `task list`, `board`, and the digest. `draft create` accepts only those four fields; it has no `--type`, `-m`, `--ac`, `--doc`, `--ref`, or `--modified-file` — for a draft that needs them, use `backlog task create ... --draft`. Review in `backlog browser` (or `backlog draft list` / `view`), then `backlog draft promote DRAFT-xxx` — by the **`DRAFT-xxx` ID**, since the task ID does not exist yet — or `backlog draft archive DRAFT-xxx` to discard.
- **Custom statuses = board vocabulary:** `statuses:` in `backlog/config.yml` adds columns (e.g. `["Backlog", "To Do", "In Progress", "Done"]`). A `Backlog` or `Someday` column means *approved but deferred*, which differs from a draft (*not yet approved*). A `Blocked` column separates externally blocked tasks visually; `task list --ready` still includes them unless filtered by status.
- **Workflow and GTD context labels (two tiers):**
  - **Skill-owned English workflow labels:**
    - `@waiting` — blocked by a third party or pending a reply (no internal `--dep`; the default alternative to a `Blocked` column).
    - `@check` — an active check or follow-up driven by `--due-date` and `--comment`. For recurring checks, keep `To Do`, log the outcome with `backlog task edit <ID> --comment "YYYY-MM-DD: ..."`, and roll `--due-date` forward. Set `Done` only when permanently settled.
    - `@agent` — executable or fully preparable by the agent.
    - `@phone` — requires a phone call during business hours.
  - **Project-owned context labels** (declared concisely in `<wiki_root_prefix>AGENTS.md`): physical presence locations (`@hamburg`, `@wilhelmshaven`; name the unlabelled default desk or home location once in `AGENTS.md`), dossier slugs, and cross-cutting topics.
  - **Minimal vocabulary:** Identify real action constraints, name the unlabelled default once, then add durable workstream labels. A review context such as `@review` can be useful without physical contexts or dossiers. Do not manufacture `@waiting` or `@phone` usage where the project has no external waiting or calls. Do not treat a repository or tool boundary as a context unless it changes when work can be done.
  - Attach labels alongside the milestone (`backlog task create "..." -m "<CASE-ID> <Title>" -l @hamburg`) and register only the applicable workflow labels plus the project contexts in `backlog/config.yml` `labels:`. Both `--type chore` and `-l fact-review` stay valid as standalone unmilestoned escape hatches.
