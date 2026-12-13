# Vault-Hosted Backlog for Product Flow (`<wiki_root_prefix>backlog/`)

This reference owns the workflow: ticket types, Case coupling, Domain milestones, field semantics,
review gates, labels, drafts, and the `Tasks <X>.base` live surface (plus opt-in digest). The Backlog CLI mechanics — commands,
flags, quoting, list splitting, drafts, decisions, and JSON output — live in the `backlog-use`
skill. Load it for every write and every unfamiliar query. Case anatomy and artifacts:
`case-and-product-workflow.md`. Lint: `verify-and-lint.md`.

## 1. Placement & Initialization

Every `product-project` (`Containertyp: standalone | embedded`, Git-backed) hosts its `Backlog.md`
directory inside the vault at `<wiki_root_prefix>backlog/` (vault root `backlog/` for `standalone`/`embedded`;
`projects/<x>/backlog/` only in legacy shared vaults), so `[[Wikilinks]]`, `get_links`, and `graph_report`
stay live across tickets, Cases, and Domains. Use the visible folder name `backlog/` only (never `.backlog/`,
which sync clients may skip).

- Initialize once per project with the prefix `<CASE_PREFIX>T`, zero-padded IDs, and no Git
  integration; `backlog-use` carries the exact invocation. Letters only, 2–5 letters, no hyphen:
  `EKB` yields `EKBT-001`, which never collides with Case IDs such as `EKB-001`.
- Board: `To Do | In Progress | Review | Done`, default `To Do`.
- Register only the labels named in §4 and the project's own workstream labels; ordinary work
  stays unlabelled.
- Obsidian Tasks Global Query must exclude `/backlog/`. Do not hide `backlog/` in Obsidian's
  excluded files; that would remove it from search, graph, and link updates.

## 2. Ticket Types & Case Coupling

Every ticket carries exactly one type: `feature | enhancement | chore | bug | task`.

| Type | Flow | Case coupling | Domain milestone |
|---|---|---|---|
| `feature` | Case → optional Analysis → CON(s) → optional EVA → optional SPEC → Implementation → Closure | Dedicated vault Case; one ticket with step-level acceptance criteria | Primary Domain when `domains/` is enabled and the Case links a Domain |
| `enhancement` | Case → CON → optional SPEC → Implementation → Closure | Dedicated vault Case; one ticket with step-level acceptance criteria | Primary Domain when `domains/` is enabled and the Case links a Domain |
| `chore` | Direct implementation, logged | Standing collection Case (for example `[[<PREFIX>-009 Chores and Maintenance]]`); scope lives in the ticket | Optional |
| `bug` | Reproduce, fix, verify | Standing collection Case (for example `[[<PREFIX>-010 Bugs and Fixes]]`); repro lives in the ticket | Optional |
| `task` | Standalone idea or reminder | No vault Case until promoted to `feature` or `enhancement` | None |

- A feature or enhancement without a Case is a defect. A `task` never receives a Case by default.
- An unconfirmed `task` idea is staged as a draft (§6). Create its Case first, then promote it and
  set the confirmed type.

## 3. Domain Milestones (`domains/` enabled)

When `domains: enabled`, **1 Domain = 1 Milestone** and the milestone title equals the Domain filename
stem exactly.

- Create the milestone together with the Domain, with a description that links the Domain hub.
- Require a Domain milestone only when the parent Case actually links a Domain in `domains/`. During
  partial adoption, a Case without a Domain remains unassigned; do not invent a Domain or milestone
  merely because `domains: enabled`.
- Multi-Domain Cases: name the primary Domain as the milestone and link each further Domain as a
  reference.
- `chore` and `bug` tickets may carry a Domain milestone or none. `task` tickets carry no milestone.
  Domain-less projects omit milestones entirely.
- Milestone IDs are auto-assigned and immutable. Never edit an `id:` in `backlog/milestones/`; the
  readable anchor is the title.
- Rename a Domain only together with its milestone, in the same change.
- Archive a milestone only when the Domain is `status: archived` and every ticket in it is `Done` or
  re-linked.

## 4. Step Tracking, Review Gate & Labels

- `In Progress` with `step:<phase>` means active drafting or implementation.
- `Review` with `step:<phase>` is the human review gate. Use it instead of ad-hoc `@review` labels.
- The step labels are mutually exclusive: `step:case`, `step:analysis`, `step:concept`,
  `step:eval`, `step:spec`, `step:implement`. Set exactly one at a time and remove the previous one
  in the same change.
- Check off an acceptance criterion only after its review passes. Advance the step label only after
  the check.
- Readiness honours dependencies only; it does not know custom statuses. A `Review` ticket is ready
  when its dependencies are `Done`.
- Link internal ordering with a dependency, never with prose or labels.
- Project labels are limited to the `step:*` labels, the skill-owned `fact-review` label, and the
  workstream or topic labels the project declares in `AGENTS.md`.
- **`fact-review` (Review-Escalation Hook):** when `project-wiki` emits a Review-Escalation Hook
  payload, create or update **one** open unmilestoned task ticket with the `fact-review` label,
  referencing the affected notes. It runs `To Do → In Progress → Done` directly without
  `Review`-column `step:*` requirements (exempt under `P9`).

## 5. Field Semantics

| Field | Carries | Rule |
|---|---|---|
| Title | `<CASE-ID> <Topic>` for `feature` and `enhancement`; an action phrase for `chore`, `bug`, `task` | The Case ID is the title prefix only, never a label. |
| Description | One to three readable sentences | No plans, no checklists, no solution design. |
| Acceptance criteria | One line each, stating a verifiable outcome | The list decides completion; keep criteria independent and checkable on their own. |
| References | Input context: the Case, the Domains, and sources | Vault notes as `[[Wikilinks]]`; file paths only for targets outside the vault. |
| Documentation | The governing artifact: CON, SPEC, or EVA in `cases/artifacts/` | Vault wikilink to one governing artifact. Optional unreviewed scratch goes to `backlog/docs/`. |
| Modified files | Files this ticket changed | Strictly project-relative inside the project root (`<wiki_root_prefix>`); never absolute, `~`, or `..`. |
| Plan | Implementation plan in the native Implementation Plan section | The sanctioned home for a plan — never comments, a free-text section, or a hand-written heading. Rewritten in place when the approach changes. |
| Implementation notes | Dated progress log, one entry per line | Where the implementor records progress; never a hand-written section. |
| Comments | A message between implementor and reviewer | Use only for something one side must tell the other; never a progress log. |
| Final summary | Optional completion note | Use for substantive closures; not a gate for `Done`. |

Reopen a closed criterion only when its scope or evidence changes. Substantive tickets link
their Case through the milestone (Domain) or a reference, and link the Case body with
`[[<CASE-ID> <Title>]]` in the description.

## 6. Drafts for Unreviewed Proposals

Agent proposals and unconfirmed `task` ideas are staged as drafts, not created on the board.

- A draft carries a title and description; it is invisible to the task list, the board, and the
  digest.
- Promote it only when the implementation plan and the acceptance criteria exist; promotion mints
  the task ID in `To Do`.
- `backlog-use` owns which fields a draft can carry and how a richer draft is staged.
- A Case's `## Tasks` links a ticket only after promotion.
- Discard a draft by archiving it; archived drafts are read-only.

## 7. Strict Write-Ownership & Move Coexistence

| Operation | Owner | Rule |
|---|---|---|
| Create, edit, reprioritize, change status, add or check a criterion, rename, or archive anything in `<wiki_root_prefix>backlog/` | Backlog CLI only | Never call TurboVault `write_note`, `edit_note`, `update_frontmatter`, or `move_note` on a file inside `backlog/`. The CLI owns filenames and the section and criterion markers. |
| Move or rename a vault note (`cases/`, `domains/`, `knowledge/`, `sources/`) | TurboVault `move_note` | Safe across `backlog/`: it rewrites only `[[Wikilink]]` spans in bodies and leaves Backlog YAML and filenames intact. |
| A moved note referenced by a path field | Backlog CLI follow-up | Repair the affected tickets through the CLI; `backlog-use` covers the reference, documentation, and modified-file fields, including their list replacement. |

## 8. Decisions & Docs → Readiness & Compile

- `backlog/decisions/` holds ADRs and option comparisons; `backlog/docs/` holds optional
  unreviewed scratch. Both are CLI-owned.
- A normative decision that reaches `decided` (or user acceptance) becomes a compile candidate for
  `project-wiki`. Realized behaviour becomes a candidate only when its implementing ticket reaches
  `Done` (`case-and-product-workflow.md` §5).
- When a decision is later `superseded`, `rejected`, or `deprecated`, Check 2b in
  `verify-and-lint.md` hands the hit path to `project-wiki`'s External Supersession Hook.

## 9. Live Task Surface: `Tasks <X>.base` (Default)

`Tasks <X>.base` (from `assets/template-tasks.base`) replaces `Tasks <X>.md` as the default task
surface in Obsidian and TurboVault (`query_base`), querying `<wiki_root_prefix>backlog/tasks/*.md`
YAML frontmatter directly (`id`, `title`, `status`, `priority`, `type`, `labels`, `assignee`,
`due_date`, `milestone`, `ordinal`, `updated_date`) with zero manual re-rendering.

- **Views:** `Open` (all non-`Done` tasks sorted by `ordinal`), `Human / My Tasks` (`status != "Done"`
  and `assignee.length > 0`; projects may narrow this to a specific handle such as
  `assignee.contains("@<handle>")`), `Review` (`status == "Review"`), and `Done` (`status == "Done"`).
- **`milestone: m-N` display trade-off:** `Backlog.md` stores opaque `milestone: m-N` IDs in task
  frontmatter (while human-readable titles live in `backlog/milestones/`). `Tasks <X>.base`
  therefore filters and groups primarily by `status`, `priority`, `assignee`, `due_date`, `labels`
  (`step:*`), and `title` prefix (`<CASE-ID>`), displaying `milestone` as a secondary column.
  Resolve human-readable milestone titles via `backlog milestone list` or `backlog browser`.
- Link `[[Tasks <X>.base]]` (alongside `[[Cases <X>.base]]`, `[[Sources <X>.base]]`, and
  `[[Knowledge <X>.base]]`) under `## Views` in `+<X>.md`.

## 10. Opt-In Read-Only Markdown Digest: `Tasks <X>.md` / `Aufgaben <X>.md` (Deprecated)

`render_tasks_digest.py` and `Tasks <X>.md` are **deprecated as the default** and retained strictly
as an **opt-in** for non-Obsidian Git-only viewers (do not invest further in extending the script).
When opted in, render with the bundled script from the skill directory:

```bash
python3 "<skill_dir>/scripts/render_tasks_digest.py" \
  --backlog-dir "<vault_root>/<wiki_root_prefix>" \
  --project-name "<X>" \
  --project-slug "<x>" \
  --moc "+<X>" \
  --language en
```

- Add `--case-prefix "<CASE_PREFIX>"` only for CLI parity. It does not affect grouping. Use
  `--language de` for `Aufgaben <X>.md`. Pass `--include-done` whenever the current note has a
  `## Completed` table or done tickets must stay listed: a render without it silently drops the
  whole Completed section. Match the note's existing table shape on every re-render.
- Read the current `Tasks <X>.md` through TurboVault `read_note` to get `expected_hash`, then write
  the stdout through `write_note`.
- Grouping: an open ticket whose milestone title is an Epic in `dossiers/` renders under
  `## [[<Epic Title>]]`. Everything else (no milestone, unresolved ID, non-Epic milestone such as a
  legacy `<PREFIX>-<N>` Case milestone) renders under `## Maintenance / Unassigned` (DE
  `## Wartung / Sonstige`).
- Columns: `ID | Task | Type | Step | Status | Priority | Due | Ready` (DE:
  `ID | Aufgabe | Typ | Phase | Status | Priorität | Fällig | Bereit`). `Review` tickets stay in the
  open count and show `Review` in Status.
- `--input-json` carries no milestone map, so all its tickets land in Maintenance. Use
  `--backlog-dir` for Epic grouping.
- Refresh in the same change as any ticket change that alters a rendered column (status, type,
  step label, priority, milestone, title) or the ticket set — the digest never auto-refreshes and
  silently drifts. Also after an Epic is created, renamed, or archived, and on request. Verify zero
  `- [ ]` or `- [x]` in the rendered note (`verify-and-lint.md`, Check P8).
- Tests: `python3 scripts/test_render_tasks_digest.py` from the skill directory.
