---
name: backlog-use
description: "Use when working on Backlog.md tickets through the CLI."
version: "0.5.1"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  scope: standalone
  hermes:
    category: personal
    tags:
      - backlog
      - tasks
      - cli
    related_skills:
      - product-project
      - dossier-project
      - knowledge-project
      - skill-governance
---

# Backlog Use

Operate a Backlog.md project through the `backlog` CLI: create, plan, implement, review, and finish
tickets. This skill owns the CLI mechanics and the usage model for vault-hosted backlogs. The
project-type skills (`product-project`, `dossier-project`, `knowledge-project`) own the workflow around
it: ticket types, Case coupling, labels, decisions, digest. Verified against Backlog.md 1.57.4
(2026-12-05); re-verify after an upgrade.

## When to Use

- Create, plan, pick up, implement, review, or finish a ticket.
- Read or search tickets, drafts, milestones, decisions, or docs, including `--json` reads for scripts.
- Any `backlog` command whose flags or side effects are not yet known.

## Start Here

Run every command from the directory that holds `backlog/` (or set `BACKLOG_CWD`). Before unfamiliar work:

1. `backlog instructions overview` is the required first read.
2. `backlog instructions task-creation`, `task-execution`, or `task-finalization` is the guide for the phase at hand.
3. `backlog <command> --help` lists flags, accepted values, and examples.

The guides ship with the binary and are the source of truth for general CLI mechanics. This skill
adds what they leave open and documents the deliberate vault deviations that override them where
they collide. The command catalog derived from 1.57.4 is `references/cli-reference.md`.

## Deviations From The Guides

- Planning happens in the draft: the implementation plan, the acceptance criteria, and the
definition of done are written before `backlog draft promote`. The guides place the plan after
pickup.
- A ticket passes a `Review` status before `Done`, so a human or agent reviewer decides on the
verified work.
- `Done` requires checked criteria and verification, not a final summary; the guides ask for one.
- The description carries the sections `### Goal`, `### Details`, and `### Case`; these headings are
intended formatting, not literal text.
- Vault notes are linked as wikilinks in the description and in `--ref`/`--doc`; file paths are used
only for targets outside the vault.
- Progress goes into implementation notes. `--comment` is a narrow channel for a message that must
be communicated between implementor and reviewer, never a progress log; the guides invite agents to
comment freely.
- The milestone model is not fixed here. The project-type skill decides whether a ticket carries no
milestone, a dossier or Epic milestone, or another one; this skill documents only the CLI that
assigns it.

## Lifecycle

| Phase | Status | What the agent writes |
|---|---|---|
| Draft | draft (`task create --draft` or `draft create`) | Description only: the sections `### Goal`, `### Details`, `### Case`. Plan and notes come later. |
| Planning | draft | Implementation plan (`--plan`), acceptance criteria (`--ac`), and definition of done (`--dod`). |
| Ready | `To Do` after `backlog draft promote <DRAFT-ID>` | Nothing further; the ticket waits for pickup. |
| Implementation | `In Progress` with `-s "In Progress" -a @<agent>` | Progress in implementation notes (`--append-notes`); plan changes with `--plan` or `--append-plan`. |
| Review | `Review` once every acceptance criterion is checked | No progress log; a message that must be communicated between implementor and reviewer goes into a comment. |
| Done | `Done` once every acceptance criterion is checked and the work is verified | A final summary is optional; use it for substantive closures. |

Promote a draft only when its plan and its acceptance criteria exist. Move a ticket to `Review` only
when every criterion is checked with evidence.

## Field Semantics

| Field | Carries | Written in |
|---|---|---|
| Title | An action phrase; the project-type skill decides on a `<CASE-ID>` prefix | Draft, refined in Planning |
| Description (`-d`) | Why and what: `### Goal` (one sentence), `### Details`, `### Case` (wikilink). Criteria and plan live in their own fields. | Draft |
| Acceptance criteria (`--ac`) | One line each, stating what is true once the work is done, so it can be checked off against evidence | Planning |
| Implementation plan (`--plan`) | Numbered steps; the plan of record | Planning, revised during implementation |
| Definition of done (`--dod`) | The closing checklist; project defaults come from the configuration | Planning |
| Implementation notes (`--append-notes`) | Dated progress log, one entry per line: `YYYY-MM-DD HH:MM - what happened, was decided, or blocked` | Implementation |
| Comments (`--comment`) | A message that must be communicated between implementor and reviewer; never a progress log | When such a message is needed |
| Final summary (`--final-summary`) | Optional completion note: what changed, why, how it was verified, open risks | Before or at `Done`, when useful |
| References (`--ref`) | Wikilinks to vault notes; file paths only for targets outside the vault | Planning |
| Documentation (`--doc`) | Wikilink to the governing artifact, such as the CON or SPEC | Planning |
| Modified files (`--modified-file`) | Project-relative outputs the ticket changed; the flag replaces the whole list | Implementation |
| Milestone (`-m`) | Model owned by the project-type skill; `-m` assigns by ID or title | Planning |
| Labels, priority, assignee, due date | Set by the project-type skill; `-l` on create, `--label` on edit | Planning and pickup |

Implementation notes are the progress log. Comments carry only a message that must be communicated
between implementor and reviewer.

## Acceptance Criteria

A criterion states an outcome a reviewer can verify, not a step to perform. The criteria decide
whether the ticket is finished, so each line must be checkable on its own.

- One line per criterion, one `--ac` flag per criterion; line breaks are rejected.
- Name the observable result and what proves it: an artifact, a command output, a field value.
- Keep criteria independent of each other.
- Cover edge cases and the documentation a change requires.

## Link Rules

- A vault note is linked as a wikilink, `[[<Note name>]]`, in the description or as a `--ref` or `--doc` value. The CLI writes them single-quoted in the YAML frontmatter, so they round-trip through `--json`; Obsidian and TurboVault resolve them.
- A target outside the vault, such as a code repository, is linked as a file path.
- The description's `### Case` section links the Case. Whether the Case is also the milestone is
the project-type skill's decision; when a milestone is used, create it on first use with
`backlog milestone add "<Title>" --description "<text>"` and assign it with `-m "<Title>"`.
- A wikilink that contains a comma belongs in the description only, because list flags split values on commas.

## Writing Text

- Wrap every token with Markdown control characters (`<`, `>`, `*`, `_`, `[`, `]`, `|`, `#`) in backticks, for example `` `Tasks <X>.md` `` or `` `backlog/tasks/*.md` ``. The exceptions are the description's `### Goal`, `### Details`, and `### Case` headings and `[[...]]` wikilinks: they are intended live syntax and stay unquoted.
- Single-quote shell arguments that contain backticks; inside double quotes an unescaped backtick runs as a command.
- Pass multi-line text with real newlines inside double quotes (`-d "$(cat file)"`) or repeat `--append-*` once per line. A literal `\n` is stored as text, and `$'...'` quoting may be rejected in agent sandboxes.
- `--ac` and `--acceptance-criteria` preserve commas inside a criterion; only the flags named in List Flags split values.
- When one edit rewrites several fields whose values carry backticks, commas, or quotes, drive the CLI from Python with an argv list (`subprocess.run(["backlog", "task", "edit", ID, ...])`) instead of shell quoting. That prevents backtick execution, but list-flag values still split on commas inside the CLI, so keep commas out of those values.

## List Flags

`--ref`, `--add-ref`, `--remove-ref`, `--doc`, `--add-doc`, `--remove-doc`, `--modified-file`, `--label`, `--add-label`, `--remove-label`, `-a`, and `--dep` accept comma-separated or repeated values. Every value is split on every comma with no escape, so pass one value per flag and keep commas out of values.

`--ref`, `--doc`, `--label`, `-a`, and `--dep` replace the whole list. Only `--ref`, `--doc`, and `--label` have `--add-*`/`--remove-*` variants for single entries; `--modified-file`, `-a`, and `--dep` have none, so pass every value that should remain.

## Reading

- `backlog task <ID> --plain` for context; `backlog task <ID> --json` for fields under `.task`.
- Before a ticket is called finished, read its state as data: `status` and
  `acceptanceCriteria[].checked` under `.task`; a final summary, when present, must match them.
  Disagreements (e.g. `Done` with unchecked criteria) are reported to the user first. A repair
  reopens the flow — status back to `In Progress` or `Review` — and checks only criteria with
  evidence; never backfill checks or a final summary to make the record look consistent.
- A ticket missing from `task list` is not necessarily gone: demoted ideas live in `backlog/drafts/`
  and only `draft list` / `draft view` show them.
- `backlog task list --json` for the board: filter with `-s`, `--type`, `--labels`, `-m`, `--search`, `--ready`; count with `--count`; page with `--max-count` and `--skip`.
- `backlog search "<query>" --plain` across tasks, docs, and decisions; `backlog search --modified-file <path> --plain` finds the tickets that changed a file.
- `--plain` and `--json` are mutually exclusive.

## Hard Rules

- Every write goes through the CLI. Task, draft, decision, doc, and milestone files are never edited by hand.
- When a replacement is refused because a section has no markers, stop and ask the user to add the BEGIN and END markers named in the error, then retry.
- When work exceeds the acceptance criteria, ask whether to extend the criteria or to open a follow-up ticket.
- Create a follow-up ticket only on request.
- Archived tickets are read-only: restore with `backlog task restore <ID>` before editing. Delete means archive first, then `backlog task delete <ID>`.
- A title edit renames the file; wikilinks outside `backlog/` that name the old file need a follow-up edit through TurboVault.

## Pitfalls

- `task create` has no `--comment`; comments are appended with `task edit` to an existing ticket.
- `-p` is the parent task; the priority flag is `--priority`.
- `--plan` on a `To Do` ticket leaves the status unchanged.
- Index flags such as `--check-ac` and `--remove-ac` take one index per flag: a comma list like `2,3` is accepted without error and applies only the first index, silently dropping the rest.
- Milestone subcommands take no `--plain`: both `backlog milestone add "<Title>" --description "<text>"` and `backlog milestone rename "<old>" "<new>"` reject the flag.

## Boundary

Workflow rules stay in the project-type skills: ticket prefix and types, Case hubs and their `## Tasks` links, the milestone model, step labels, drafts policy, decisions to readiness, and the digest. This skill carries no project facts. CLI semantics are single-source here: a project-type skill must not restate flag behavior or field mechanics, and where one contradicts this skill on CLI semantics, this skill wins.

## Verification

- Probe an unverified write shape — a new flag, a wikilink value, multi-line text — in a scratch backlog before touching live data.
- `backlog task <ID> --json` shows the intended field and status after every write.
- A draft is promoted only with plan and criteria; a ticket reaches `Review` only with every criterion checked.
- `get_links(direction="incoming")` on a referenced note lists the ticket when the reference is a wikilink.
- Closing a ticket or a change set is preceded by a `--json` read that shows status and checked criteria agreeing; an existing final summary matches them.
