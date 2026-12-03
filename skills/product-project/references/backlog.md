# Vault-Hosted Backlog for Product Flow (`projects/<x>/backlog/`)

Use this reference when initializing, creating, editing, linking, or rendering Backlog tickets, Epic milestones, drafts, or decisions in a `product-project`. Case anatomy and artifacts: `case-and-product-workflow.md`. Lint: `verify-and-lint.md`.

## 1. Placement & Initialization

The `Backlog.md` directory lives inside the vault at `projects/<x>/backlog/`, so `[[Wikilinks]]`, `get_links`, and `graph_report` stay live across tickets, Cases, and Epics. Use the visible folder name `backlog/` only (never `.backlog/`, which sync clients may skip).

```bash
cd "<vault_root>/projects/<x>" && \
backlog init "<Project Name>" \
  --no-git \
  --defaults \
  --task-prefix <CASE_PREFIX>T \
  --zero-padded-ids 3 \
  --integration-mode none
```

- `--task-prefix` accepts letters only (2–5 letters, no hyphen). `EKB` yields `EKBT-001`, which never collides with Case IDs such as `EKB-001`.
- In `backlog/config.yml`, set the board: `statuses: ["To Do", "In Progress", "Review", "Done"]` and `defaultStatus: "To Do"`. Register only the labels named in §4 and the project's own workstream labels under `labels:`.
- Obsidian Tasks Global Query must include `path does not include /backlog/`. Do not add `backlog/` to Obsidian's excluded files, which would hide it from search, graph, and link updates.

## 2. Ticket Types (`--type`) & Case Coupling

Every ticket carries exactly one `--type`: `feature | enhancement | chore | bug | task`.

| `--type` | Flow | Case coupling | Epic milestone |
|---|---|---|---|
| `feature` | Case → optional Analysis → CON(s) → optional EVA → optional SPEC → Implementation → Closure | Dedicated vault Case; one ticket with step ACs (`--ac`) | `-m "<Primary Epic>"` when `dossiers/` is enabled and the parent Case belongs to an Epic |
| `enhancement` | Case → CON → optional SPEC → Implementation → Closure | Dedicated vault Case; one ticket with step ACs | `-m "<Primary Epic>"` when `dossiers/` is enabled and the parent Case belongs to an Epic |
| `chore` | Direct implementation, logged | Standing collection Case (for example `[[<PREFIX>-009 Chores and Maintenance]]`); scope lives in the ticket | Optional |
| `bug` | Reproduce, fix, verify | Standing collection Case (for example `[[<PREFIX>-010 Bugs and Fixes]]`); repro lives in the ticket | Optional |
| `task` | Standalone idea or reminder | No vault Case until promoted to `feature` or `enhancement` | None |

- A `task` idea that is not yet confirmed is staged as a draft (§6). When it is promoted to `feature` or `enhancement`, create its Case first, then set the type with `backlog task edit <ID> --type feature` (or `--type enhancement`).
- A feature or enhancement without a Case is a defect. A `task` never receives a Case by default.

## 3. Epic Milestones (`dossiers/` enabled)

When `dossiers: enabled`, **1 Epic = 1 Milestone** and the milestone title equals the Epic filename stem exactly.

- Create the milestone together with the Epic: `backlog milestone add "<Epic Title>" -d "Dossier: [[<Epic Title>]]"`.
- Require an Epic milestone only when the parent Case actually links an Epic in `dossiers/`. During partial adoption, a Case without an Epic remains unassigned; do not invent a Dossier or milestone merely because `dossiers: enabled`.
- Multi-Epic Cases: assign the primary Epic with `-m "<Primary Epic>"` and list each further Epic as `--ref "dossiers/<Other Epic>.md"`.
- `chore` and `bug` tickets may use `-m "<Epic>"` or none. `task` tickets carry no milestone. Dossier-less projects omit milestones entirely; the digest then lists every open ticket under Maintenance / Unassigned.
- Milestone IDs (`m-N`) are auto-assigned and immutable. Never edit an `id:` in `backlog/milestones/`; the readable anchor is `title:`.
- Rename an Epic only together with its milestone: `backlog milestone rename "<old>" "<new>"` and the Epic note's rename in the same change.
- Archive a milestone (`backlog milestone archive "<Epic Title>"`) only when the Epic is `status: archived` and every ticket in it is `Done` or re-linked.

## 4. Step Tracking, Review Gate & Labels

- Board columns: `To Do | In Progress | Review | Done`.
- `In Progress` with `step:<phase>` means active drafting or implementation.
- `Review` with `step:<phase>` is the human review gate. Use it instead of ad-hoc `@review` labels.
- The step labels are mutually exclusive: `step:case`, `step:analysis`, `step:concept`, `step:eval`, `step:spec`, `step:implement`. Set exactly one at a time and remove the previous one in the same edit: `backlog task edit <ID> --remove-label step:old --add-label step:new`.
- Check off acceptance criterion `#N` (`backlog task edit <ID> --check-ac N`) only after its review passes. Advance the step label only after the check.
- `--ready` honours `--dep` only; it does not know custom statuses. A `Review` ticket is ready when its dependencies are Done.
- Link internal ordering with `--dep <BLOCKER-ID>`, never with prose or labels.
- Project labels are limited to the `step:*` labels, the skill-owned `fact-review` label, and the workstream or topic labels the project declares in `AGENTS.md`. Ordinary work stays unlabelled.
- **`fact-review` (Review-Escalation Hook):** when `project-wiki` emits a Review-Escalation Hook payload (batch compile/triage gaps or Core Wiki Lint Check 9), create or update **one** open unmilestoned `--type task -l fact-review` ticket referencing the affected notes via `--ref` (reusing an existing open `fact-review` ticket). It runs `To Do → In Progress → Done` directly without `Review`-column `step:*` requirements (exempt under `P9`).

## 5. Field Semantics (no `Implementation Notes`, no `Plan`)

| Field | Use | Rule |
|---|---|---|
| Title | `<CASE-ID> <Topic>` for `feature` and `enhancement`; an action phrase for `chore`, `bug`, `task` | Case ID is the title prefix only, never a label. |
| Description (`-d`) | One to three readable sentences | No plans, no checklists, no solution design. |
| `--ref` | Input context: the Case, the Epic, and sources | Project-relative paths inside `projects/<x>/` (or vault-relative paths / wikilinks). |
| `--doc` | Governing artifact: the CON, SPEC, or EVA in `cases/artifacts/` | One governing artifact per ticket (`cases/artifacts/...md`). Optional unreviewed scratch goes to `backlog/docs/`. |
| `--modified-file` | Files this ticket changed | Strictly project-relative inside `projects/<x>/` (for example `cases/artifacts/...md`). Never absolute, never `~`, never `..`. |
| `--comment` | Timestamped progress: `YYYY-MM-DD HH:MM — …` | Add an external workdir, skill-repository branch, or commit only when an external repository was modified. |
| `--final-summary` | Completion outcome | Set when the ticket moves to `Done`. |

Acceptance criteria are added with `--ac "<criterion>"`. Substantive tickets link their Case through `-m` (Epic) or `--ref`, and link the Case body with `[[<CASE-ID> <Title>]]` in the description.

## 6. Drafts (`DRAFT-xxx`) for Unreviewed Proposals

Agent proposals and unconfirmed `task` ideas are staged, not created on the board.

- Stage: `backlog draft create "<title>" -d "<description>" -a <assignee> -s <status> -l <labels>` mints `DRAFT-xxx`. `draft create` accepts only those four fields (`-d`, `-a`, `-s`, `-l`); it has no `--type`, `-m`, `--ac`, `--doc`, `--ref`, or `--modified-file`. Drafts are invisible to `task list`, `board`, and the digest; for a draft that already needs those fields, use `backlog task create ... --draft` instead.
- Review: `backlog draft list` and `backlog draft view DRAFT-xxx`, or `backlog browser`.
- Promote by the **`DRAFT-xxx` ID**: `backlog draft promote DRAFT-xxx` mints `<CASE_PREFIX>T-xxx` in `To Do`. The task ID does not exist before promotion.
- Discard with `backlog draft archive DRAFT-xxx`.
- A Case's `## Tasks` links a ticket only after promotion.

## 7. Strict Write-Ownership & `move_note` Coexistence

| Operation | Owner | Rule |
|---|---|---|
| Create, edit, reprioritize, change status, add or check AC, rename, archive anything in `projects/<x>/backlog/` | `backlog` CLI only | Never call TurboVault `write_note`, `edit_note`, `update_frontmatter`, or `move_note` on a file inside `backlog/`. The CLI owns filenames and the section and AC markers. |
| Move or rename a vault note (`cases/`, `dossiers/`, `knowledge/`, `sources/`) | TurboVault `move_note` | Safe across `backlog/`: it rewrites only `[[Wikilink]]` spans in bodies and leaves Backlog YAML and filenames intact. |
| A moved note referenced by `--doc`, `--ref`, or `--modified-file` | `backlog` CLI follow-up | These fields hold plain path strings. Find affected tickets with `backlog task list --json` and fix them with `backlog task edit <ID> --remove-doc "<old>" --add-doc "<new>"` and `--remove-ref "<old>" --add-ref "<new>"`. `--add-*`/`--remove-*` exist only for `--doc` and `--ref`; `--modified-file` has no add/remove variant and **replaces the whole list**, so pass every path that should remain. |

## 8. Agent Query Commands (`--json`)

Run from `<vault_root>/projects/<x>` (or set `BACKLOG_CWD`) and prefer `--json`:

- `backlog task list --ready --json` — open tasks with satisfied dependencies.
- `backlog task list --json` — every ticket, including `type`, `labels`, `milestone`, and `parentTaskId`.
- `backlog task list -m "<Epic Title>" --json` — tickets of one Epic.
- `backlog task <ID> --json` — detail with dependency graph.
- `backlog task create "<Title>" --type feature -m "<Epic>" --doc "cases/artifacts/<file>.md" -d "<description>" --ac "<criterion>"` — one ticket per initiative.
- `backlog task create -p <PARENT-ID> "<Subtask>"` — subtask (`<PREFIX>T-001.01`).

## 9. Decisions & Docs → Readiness & Compile

- `backlog/decisions/` holds ADRs and option comparisons (`backlog decision` CLI). `backlog/docs/` holds optional unreviewed scratch.
- A normative decision that reaches `decided` (or user acceptance) is a compile candidate (`status: unverified` → Tier-2 grounding → `grounded` → human review → `reviewed`). Realized behaviour becomes a candidate only when its implementing ticket reaches `Done` (`case-and-product-workflow.md` §5).
- When a decision is later `superseded`, `rejected`, or `deprecated`, Check 2b in `verify-and-lint.md` flags every citing fact (`status: stale`).

## 10. Read-Only Digest: `Tasks <X>.md` / `Aufgaben <X>.md`

Render with the bundled script from the skill directory:

```bash
python3 "<skill_dir>/scripts/render_tasks_digest.py" \
  --backlog-dir "<vault_root>/projects/<x>" \
  --project-name "<X>" \
  --project-slug "<x>" \
  --moc "+<X>" \
  --language en
```

- Add `--case-prefix "<CASE_PREFIX>"` only for CLI parity. It does not affect grouping. Use `--language de` for `Aufgaben <X>.md`, and `--include-done` only when a Completed table is requested.
- Read the current `Tasks <X>.md` through TurboVault `read_note` to get `expected_hash`, then write the stdout through `write_note`.
- Grouping: an open ticket whose milestone title is an Epic in `dossiers/` renders under `## [[<Epic Title>]]`. Everything else (no milestone, unresolved ID, non-Epic milestone such as a legacy `<PREFIX>-<N>` Case milestone) renders under `## Maintenance / Unassigned` (DE `## Wartung / Sonstige`).
- Columns: `ID | Task | Type | Step | Status | Priority | Due | Ready` (DE: `ID | Aufgabe | Typ | Phase | Status | Priorität | Fällig | Bereit`). `Review` tickets stay in the open count and show `Review` in Status.
- `--input-json` carries no milestone map, so all its tickets land in Maintenance. Use `--backlog-dir` for Epic grouping.
- Refresh after substantive backlog updates, after an Epic is created, renamed, or archived, and on request. Verify zero `- [ ]` or `- [x]` in the rendered note (`verify-and-lint.md`, Check P8).
- Tests: `python3 scripts/test_render_tasks_digest.py` from the skill directory.
