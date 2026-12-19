# CLI Reference (Backlog.md 1.57.4)

Derived on 2026-12-04 and corrected on 2026-12-05 from `backlog --help`, the `backlog instructions` guides, and CLI-INSTRUCTIONS.md at tag v1.57.4. Re-derive this file after an upgrade; `backlog <command> --help` is always current.

## Project setup

| Action | Command |
|---|---|
| Initialize | `backlog init "<Name>" --no-git --defaults --task-prefix <PREFIX> --zero-padded-ids 3 --integration-mode none` |
| Configuration wizard | `backlog config` |
| Workflow guides | `backlog instructions [overview \| task-creation \| task-execution \| task-finalization \| init-required]` |
| Diagnostics | `backlog doctor [--fix]` (duplicate IDs, cycles, legacy `completed` folders) |

## Tasks

| Action | Command |
|---|---|
| Create | `backlog task create "<Title>" -d "<why>" --ac "<criterion>" --type <type> -l <labels> --priority <p> -a @<name> -s "<status>" --ref <ref> --doc <doc> --dep <ID> -p <parent> -m "<milestone>" --plan "<text>" --notes "<text>" --dod "<item>" --final-summary "<text>" --due-date <date> --modified-file <path> [--no-dod-defaults] [--draft] [--plain]` |
| Edit | `backlog task edit <ID> [-t <title>] [-d <text>] [-s <status>] [-a @<name>] [-m <milestone>] [--clear-milestone] [--label <l>] [--add-label <l>] [--remove-label <l>] [--clear-labels] [--priority <p>] [--type <t>] [--due-date <date>] [--clear-due-date] [--ac <c>] [--acceptance-criteria <c>] [--check-ac <n>] [--uncheck-ac <n>] [--remove-ac <n>] [--clear-ac] [--dod <item>] [--check-dod <n>] [--uncheck-dod <n>] [--remove-dod <n>] [--plan <text>] [--append-plan <text>] [--notes <text>] [--append-notes <text>] [--comment <text> [--comment-author @<name>]] [--final-summary <text>] [--append-final-summary <text>] [--clear-final-summary] [--dep <ID>] [--clear-deps] [--ref <r>] [--add-ref <r>] [--remove-ref <r>] [--clear-refs] [--doc <d>] [--add-doc <d>] [--remove-doc <d>] [--clear-docs] [--modified-file <path>] [--plain]` |
| List | `backlog task list [-s <status>] [--exclude-status <s>] [--type <t>] [--labels <l>] [--assignee @<n>] [--unassigned] [--parent <ID>] [-m <milestone>] [--priority <p>] [--search <text>] [--ready] [--limit <n>] [--max-count <n>] [--skip <n>] [--count] [--sort priority\|id\|ordinal] [--plain \| --json [--watch]]` |
| View | `backlog task <ID> [--plain \| --json]` (interactive view without a flag; `E` opens the editor) |
| Archive / restore / delete | `backlog task archive <ID>`, `backlog task restore <ID>`, `backlog task delete <ID>` (archived only) |
| Demote to draft | `backlog task demote <ID>` |

Create refuses `--comment`. `--plan`, `--notes`, and `--final-summary` on create are meant for work created directly in an active or terminal status. `-p` is the parent task, never the priority.

### Acceptance criteria and DoD

`--ac` adds a criterion; `--acceptance-criteria` replaces the whole list and keeps the check state of unchanged text. `--check-ac`, `--uncheck-ac`, and `--remove-ac` take one 1-based index per flag; a comma list is not rejected and silently applies only the first index. `--acceptance-criteria` cannot be combined with `--check-ac` in one command. DoD flags mirror these: `--dod`, `--check-dod`, `--uncheck-dod`, `--remove-dod`; project defaults come from `definition_of_done` in the config.

## Drafts

| Action | Command |
|---|---|
| Create draft with all task fields | `backlog task create "<Title>" --draft ...` |
| Create draft (title, description, assignee, status, labels only) | `backlog draft create "<Title>" -d "<text>"` |
| List / view / edit | `backlog draft list [--plain \| --json]`, `backlog draft view <DRAFT-ID>`, `backlog draft edit <DRAFT-ID> ...` |
| Promote / archive | `backlog draft promote <DRAFT-ID>` (mints `<PREFIX>-xxx`; a `T` in the prefix comes from the configured `--task-prefix`, not the CLI), `backlog draft archive <DRAFT-ID>` |

Promote by the `DRAFT-xxx` ID; the task ID does not exist before promotion.

## Milestones

| Action | Command |
|---|---|
| List | `backlog milestone list [--show-completed] --plain` |
| Add | `backlog milestone add "<Title>" [--description <text>] [--due-date <date>]` |
| Rename | `backlog milestone rename "<old>" "<new>" [--no-update-tasks] [--due-date <date>] [--clear-due-date]` |
| Remove | `backlog milestone remove "<Title>" [--task-handling clear \| keep \| reassign] [--reassign-to "<Title>"]` |
| Archive | `backlog milestone archive <m-N | Title>` |

Milestone IDs (`m-N`) are auto-assigned. `rename` updates the tasks that name the milestone. Only `list` takes `--plain`; `add`, `rename`, `remove`, and `archive` reject it.

## Decisions

`backlog decision create "<Title>" --context "<why>" --decision "<choice>" [--consequences <text>] [--alternatives <text>]`, `decision list --plain`, `decision view decision-1 --plain`, `decision edit decision-1 [-t <title>] [--context <text>] [--decision <text>] [--superseded-by decision-2]`, `decision archive`, `decision restore`, `decision delete` (archived only). Each edit flag replaces one section; an empty value clears it.

## Docs

`backlog doc create "<Title>" [-p <subfolder>] [-t <type>]`, `doc update doc-1 --content "<markdown>" [--title <t>] [--tags <l>] [-p <path>]`, `doc list`, `doc view doc-1`, `doc search "<query>"`, `doc archive doc-1`, `doc restore doc-1`, `doc delete doc-1` (archived only). Paths are relative to `backlog/docs/`; `..` is rejected.

## Search

`backlog search "<query>" [--status <s>] [--priority <p>] [--type task] [--plain \| --json] [--max-count <n>] [--skip <n>]`; `backlog search --modified-file <path> --plain` matches `modified_files` by path substring.

## Board, browser, export

`backlog board` (interactive), `backlog board export [<file>] [--force] [--readme] [--export-version <v>]`, `backlog overview`, `backlog browser [--port <n>] [--no-open]` (web UI on 127.0.0.1), `backlog cleanup` (archives finished tasks; interactive).

## JSON output

- Envelopes: `{ "schemaVersion": 1, "kind": "task-list", "tasks": [...] }`, `task-view` with `.task`, `draft-list`, `decision-list`, `decision-view` with `.decision`, `search`.
- Task list fields: `id`, `title`, `status`, `archived`, `type`, `priority`, `project`, `assignees`, `reporter`, `labels`, `milestone`, `parentTaskId`, `acceptanceCriteriaCompleted`, `acceptanceCriteriaCount`, `dependencies`, `references`, `modifiedFiles`, `ordinal`, `createdAt`, `updatedAt`, `dueDate`, `isReady`.
- Task view adds `path`, `description`, `dependencyGraph`, `readiness`, `documentation`, `subtasks`, `acceptanceCriteria` (`index`, `text`, `checked`), `definitionOfDone`, `implementationPlan`, `implementationNotes`, `comments`, `finalSummary`.
- Absent scalars are `null`, absent collections `[]`. Cut lists carry `total` and `nextSkip`.
- `--json` is noninteractive and excludes `--plain`. Errors leave stdout empty and exit non-zero.

## Text and quoting

- Multi-line values need real newlines; a literal `\n` is stored as text. Portable forms: repeated `--append-*` per line, or double quotes with real newlines. `$'...'` may be rejected in agent sandboxes.
- Backticks in values: single-quote the argument.
- Section markers (`<!-- SECTION:DESCRIPTION:BEGIN -->` and friends, `AC:BEGIN/END`, `COMMENTS:BEGIN/END`): a replacement that cannot find a boundary is refused; the user adds markers, the agent retries.
