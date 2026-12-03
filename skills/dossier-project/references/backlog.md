# Vault-Hosted `Backlog.md` Workflow — Dossier Flow (`projects/<x>/backlog/`)

Use this reference whenever initializing, querying, editing, linking, or rendering operative tasks, docs, or decisions in `projects/<x>/backlog/`. Milestones here are **Case** milestones (1 Case = 1 milestone). Product Flow (`--type`, Dossier milestones, `step:*` labels) belongs to `product-project`; do not mix the two models.

## 1. Placement & Initialization

Every `dossier-project` (`Containertyp: vault`) hosts its `Backlog.md` directory **inside the vault** at `projects/<x>/backlog/`. This keeps `[[Wikilinks]]`, `get_links`, `graph_report`, and `move_note` integrity across `backlog/decisions/` ↔ `knowledge/facts/` ↔ `cases/`, and keeps Obsidian Sync and mobile visibility.

Initialize once from the project directory. `<CASE_PREFIX>` is 2–5 ASCII letters, because `Backlog.md` accepts letters only in `--task-prefix`:

```bash
cd "<vault_root>/projects/<x>" && \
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
- **Legacy projects:** A `v3.0.x` project without `backlog: enabled` does not initialize `backlog/` until the approved migration runs (`references/init-project.md` §1).

## 2. Case Anchor (Milestones) & Unmilestoned Escape Hatches (`maintenance`, `fact-review`)

- **Default rule (substantive work):** Every open or active vault case (`cases/<CASE-ID> <Title>.md`) has exactly one milestone, created with `backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`. This gives a per-case progress view and clean CLI filtering (`backlog task list -m <CASE-ID>`). Never encode `<CASE-ID>` into a task ID and never repeat it as a label. Link each task through the milestone, `--doc`, and a body wikilink:
  ```bash
  backlog task create "<Task Title>" \
    -m "<CASE-ID> <Title>" \
    --doc "cases/<CASE-ID> <Title>.md" \
    -d "Context and link to [[<CASE-ID> <Title>]]."
  ```
- **Milestone IDs are auto-assigned and immutable:** `backlog milestone add` generates `m-N`. Never rewrite the `id:` field in `backlog/milestones/*.md` to the case ID, because the ID↔file pairing breaks. The readable anchor is `title: "<CASE-ID> <Title>"`, which appears in the Milestones tab and resolves into `## [[<CASE-ID> <Title>]]` in the digest.
- **Lifecycle sync:** On case rename (`move_note`), run `backlog milestone rename "<old>" "<new>"`. On case close or rejection, after all tasks are `Done` or re-linked, run `backlog milestone archive "<CASE-ID> <Title>"`.
- **Escape hatches (`maintenance`, `fact-review`):**
  - `maintenance` — small housekeeping with no document or evidence trail (e.g. *"update lint check"*, *"submit meter reading"*) may omit a case and milestone and carry `-l maintenance`. If a durable insight emerges, promote it through `project-wiki`'s readiness and compile flow (`project-wiki`'s `ingest-and-compile.md`).
  - `fact-review` — standalone skill-owned unmilestoned escape hatch (no `--type`, no `-l maintenance` required) for `project-wiki`'s **Review-Escalation Hook**. Create or update **one** open unmilestoned ticket with `-l fact-review` and `--ref` paths for bundled `stale`, `disputed`, `aging_unverified`, `grounding_gap`, or `incomplete_raw` items (reusing an existing open `fact-review` ticket rather than creating duplicates).

## 3. Strict Write-Ownership & `move_note` Coexistence

| Operation | Owner | Rule |
|---|---|---|
| Create, edit, reprioritize, change status, add AC or DoD, rename, or archive anything in `projects/<x>/backlog/` (`tasks/`, `milestones/`, `docs/`, `decisions/`, `config.yml`) | **`backlog` CLI only** | **Never** call TurboVault `write_note`, `edit_note`, `update_frontmatter`, or `move_note` on a file inside `backlog/`. `Backlog.md` manages filenames on title edits and depends on strict YAML and `<!-- SECTION -->` / `<!-- AC -->` markers. |
| Move or rename a **vault note** (`knowledge/facts/`, `cases/`, `sources/`, …) via TurboVault `move_note` | **TurboVault `move_note`** | Permitted and safe across `backlog/docs/`, `backlog/decisions/`, and `backlog/tasks/`. It rewrites `[[wikilink]]` spans in Markdown bodies and leaves YAML, section markers, and filenames intact. |
| A vault note referenced in task YAML (`documentation:`, `references:`) is moved | **`backlog` CLI follow-up** | These hold plain path strings, not wikilinks. Find affected open tasks with `backlog task list --json` and run `backlog task edit <ID> --remove-doc "<old>" --add-doc "<new>"`. |

## 4. Agent Query & Execution Commands (`--json`)

Run `backlog` from `<vault_root>/projects/<x>` (or set `BACKLOG_CWD`) and prefer `--json`:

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
2. Use `[[Wikilinks]]` in these bodies to reference `knowledge/facts/`, `sources/`, and `cases/`.
3. **Compile through `project-wiki`'s readiness filter** (`project-wiki`'s `ingest-and-compile.md`):
   - Normative decisions, principles, and conventions may compile to `knowledge/facts/` (`status: unverified`, then Tier-2 grounding → `grounded` → human review → `reviewed`) once `decided`.
   - Realized system or skill behaviour compiles only after the implementing task reaches `Done`.
   - Always carry the underlying primary `sources/` citations next to the `[[backlog/decisions/...]]` citation.
4. **Supersession cascade (Check 2b):** When a decision in `backlog/decisions/` becomes `superseded`, `rejected`, or `deprecated`, `references/verify-and-lint.md` (Check 2b) finds the citing `knowledge/facts/` notes and hands them to `project-wiki`'s stale rule (`status: stale`, or `disputed` on conflict).
5. **Review-Escalation Hook reception:** When `project-wiki` emits a Review-Escalation Hook payload (batch compile/triage gaps or Core Wiki Lint Check 9), bundle the flagged paths into **one** open unmilestoned ticket without `--type` using `-l fact-review` and `--ref` (reusing an existing open `fact-review` ticket).
6. **Dossier boundary:** Source-critical analyses and external deliverables (legal or financial checks, authority letters, contract reviews) stay in `cases/activities/` and `cases/artifacts/`, not in `backlog/docs/`.

## 6. Read-Only Digest: `Tasks <X>.md` / `Aufgaben <X>.md`

The digest is a Case-grouped, read-only table in the project root, so open work is visible in Obsidian and on mobile.

1. Render with the bundled deterministic script (`scripts/render_tasks_digest.py`, relative to this skill directory):
   ```bash
   python3 "<skill_dir>/scripts/render_tasks_digest.py" \
     --backlog-dir "<vault_root>/projects/<x>" \
     --project-name "<X>" \
     --project-slug "<x>" \
     --moc "+<X>" \
     --case-prefix "<CASE_PREFIX>" \
     --language en
   ```
   Use `--language de` for German projects (`Aufgaben <X>.md`). Pass `--include-done` only when a completed section is requested. The main tables show open tasks; the summary line shows the done count.
2. Read the current `projects/<x>/Tasks <X>.md` (or `Aufgaben <X>.md`) with TurboVault `read_note` to obtain `expected_hash`, then write the stdout with TurboVault `write_note`.
3. Refresh after substantive backlog updates, at case close, or on request. Verify zero `- [ ]` checkboxes in the rendered note.
4. **Grouping:** Each open task is grouped under `## [[<CASE-ID> <Title>]]` when its milestone title starts with the case ID, resolved from `backlog/milestones/` and `cases/`. Tasks without a case milestone, including `-l maintenance` housekeeping and `-l fact-review` escalation tickets, fall under `## Maintenance / Unassigned` (DE: `## Wartung / Sonstige`). Context labels such as `@hamburg` never affect grouping.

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
  - **Project-owned context labels** (declared concisely in `projects/<x>/AGENTS.md`): physical presence locations (`@hamburg`, `@wilhelmshaven`; name the unlabelled default desk or home location once in `AGENTS.md`), dossier slugs, and cross-cutting topics.
  - **Minimal vocabulary:** Identify real action constraints, name the unlabelled default once, then add durable workstream labels. A review context such as `@review` can be useful without physical contexts or dossiers. Do not manufacture `@waiting` or `@phone` usage where the project has no external waiting or calls. Do not treat a repository or tool boundary as a context unless it changes when work can be done.
  - Attach labels alongside the milestone (`backlog task create "..." -m "<CASE-ID> <Title>" -l @hamburg`) and register only the applicable workflow labels plus the project contexts in `backlog/config.yml` `labels:`. Both `maintenance` and `fact-review` stay valid as standalone unmilestoned escape hatches alongside `labels:`.
