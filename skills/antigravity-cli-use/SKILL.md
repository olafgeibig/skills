---
name: antigravity-cli-use
description: "Antigravity CLI (agy): delegate, review, plugins, auth."
version: "1.6.0"
author: Olaf Geibig
license: MIT
platforms:
  - linux
  - macos
  - windows
metadata:
  source: https://github.com/olafgeibig/skills
  adapted_from: NousResearch/hermes-agent@c25002c optional-skills/autonomous-ai-agents/antigravity-cli (v0.2.0)
  attribution: Tony Simons (asimons81), Hermes Agent
  hermes:
    category: personal
    tags:
      - coding-agent
      - antigravity
      - cli
      - auth
      - plugins
      - sandbox
    related_skills:
      - coding-agent-delegation
      - skill-governance
---

# Antigravity CLI (`agy`)

Operator guide for the Antigravity CLI, invoked as `agy`. Run all `agy`
commands through the Hermes `terminal` tool; inspect its config and logs with
`read_file`. This skill is reference + procedure — it does not wrap a network
API, so there is nothing to authenticate from Hermes itself.

Maintained fork of the official Hermes optional skill. Upstream sync, the
read-only reference checkout and the per-file classes live in `UPSTREAM.md`;
never copy an upstream file over this one without reading that table. The
`agy` behaviour below was verified against agy 1.5.21 — re-verify before
trusting a version-specific claim after an `agy update`.

## When to Use

- Installing, updating, or smoke-testing the `agy` binary
- Driving non-interactive `agy --print` / `agy -p` one-shots
- Debugging Antigravity auth, sandbox, permissions, or plugin state
- Reading Antigravity settings, keybindings, conversations, or logs

## Mental model

Antigravity has two layers — keep them distinct or the guidance will be wrong:

1. **Shell wrapper commands** — `agy help`, `agy install`, `agy plugin`,
   `agy update`, `agy changelog`. Run these through the `terminal` tool.
2. **Interactive in-session slash commands** — `/config`, `/permissions`,
   `/skills`, `/agents`, etc. These only exist inside a running `agy` TUI
   session, not on the shell wrapper.

`agy help` shows the shell wrapper surface, NOT the in-session slash commands.

## Prerequisites

- The `agy` binary on PATH. Verify through the `terminal` tool:
  `command -v agy && agy --version`.
- No env vars or API keys required by this skill — Antigravity manages its own
  auth via the OS keyring / browser sign-in (see Authentication below).

## How to Run

Invoke every `agy` command through the `terminal` tool. Examples:

```
terminal(command="agy --version")
terminal(command="agy help")
terminal(command="agy plugin list")
terminal(command="agy --print 'Summarize the repo in 3 bullets'", workdir="/path/to/project")
```

For an interactive multi-turn TUI session, launch `agy` with `pty=true` (and
tmux for capture/monitoring), the same pattern the `codex` / `claude-code`
skills use. For one-shot smoke tests and scripted prompts, prefer
`agy --print` (non-interactive).

To inspect Antigravity's own files, use `read_file` on the paths under Core
paths below — do not read them through the terminal.

## Delegation patterns

`agy` is a coding-agent backend in the same family as `codex` / `claude-code`,
so the same delegation shapes apply. Use these when handing real work (features,
fixes, reviews, second opinions) to Antigravity rather than just smoke-testing.

### One-shot (preferred for scripted prompts and second opinions)

```
terminal(command="agy -p 'Review this diff for bugs and security issues' --model 'Gemini 3.1 Pro (High)'", workdir="/path/to/repo", timeout=300)
```

`-p` is non-interactive: it runs the prompt and exits. Pick the engine with
`--model` (run `agy models` for the exact display strings, e.g.
`'Gemini 3.1 Pro (High)'`, `'Claude Opus 4.6 (Thinking)'`). Add extra context
roots with repeatable `--add-dir`.

### Long / bounded runs (tests, builds, multi-file changes)

Background it and get notified on completion, the same as the `codex` skill:

```
terminal(command="agy -p 'Implement the change described in TASK.md and run the tests' --dangerously-skip-permissions", workdir="/path/to/repo", background=true, notify_on_complete=true)
# then: process(action="poll"/"log"/"wait", session_id=<id>)
```

### Interactive multi-turn (PTY + tmux)

For a conversational session, launch `agy -i` (or bare `agy`) under `pty=true`
with tmux for `capture-pane` / `send-keys`, exactly the pattern documented in
the `codex` / `claude-code` skills. Resume later with `--continue` / `-c` or a
specific `--conversation <id>`.

### Parallel instances (batch sub-issue / worktree fan-out)

Create one git worktree per task and launch an independent `agy -p` in each
(background), then collect results — same worktree fan-out the `codex` skill
uses for batch issue fixing. Bound concurrency to what the machine and your
review capacity can absorb.

### Output, bounding and context (agy 1.5.21, verified)

- `-p` defaults to **plain text**, but `--output-format json|stream-json`
  exists and prints a JSON envelope: `conversation_id`, `status`,
  `response`, optional `structured_output`, `usage` (`input_tokens`,
  `output_tokens`, `thinking_tokens`), `num_turns`, `duration_seconds`.
  Resume a review conversation with `--conversation <id>`.
- `--json-schema <file|json>` enforces structured output — but it **only works
  together with `--output-format json`** (or `stream-json`); otherwise agy
  exits 1 with "can only be used when --output-format is 'json' or
  'stream-json'".
- There is **no `--max-turns`**. A print run is bounded by `--print-timeout`,
  whose default is **`0` = wait until the turn completes** (not 5m). Pass an
  explicit value (`--print-timeout 10m`) only when you want a hard ceiling,
  and pair it with the `terminal` `timeout=`.
- Reasoning depth is `--effort low|medium|high|xhigh|max`; the engine is
  `--model '<display string>'` from `agy models`; execution mode is
  `--mode accept-edits|auto|plan`.
- **Keep prompts short; let the worker retrieve authoritative context** from
  the repository and configured MCP backends. Materialize only context it cannot
  access directly; inline prompts truncate at roughly 191 KB, and stdin is
  ignored in text print mode. See "Context handover" below.

### Orchestration boundary

Antigravity is a **worker execution backend or third-opinion reviewer** — an
execution detail owned by the agent/profile running a task, NOT a first-class
orchestration primitive. Do not put `agy` on a kanban board as its own card or
treat it as a coordination layer; route work through the normal task graph and
let the assigned worker choose `agy` (vs. codex/claude-code/direct tools) as its
method. Reach for it explicitly only when the user asks, when a worker is
configured to wrap it, or when you want a Gemini-family cross-check against
another agent's plan or diff.

## Context handover (measured, agy 1.5.21)

Prefer **locators over copies**: name the repository roots, authoritative
specification, vault-relative paths, relevant skills, and review boundary in a
short prompt or scope file. Check installed skills and MCP access before
exporting anything. When TurboVault is configured, instruct `agy` to load
`turbovault-use` and read the named vault directly; use `--add-dir` for local
roots outside its workspace. Do not dump accessible notes and whole diffs into
a second context tree merely to hand them over.

For context that really must be materialized, use files rather than large
inline prompts. Measured on this install:

| Route | Verdict |
| --- | --- |
| `workdir=<repo>`, agy reads files itself | works, any size (a 258 KB file was read completely and answered correctly) |
| `--add-dir <path>` (repeatable) for roots outside the workspace | works |
| Context written to a file in the workspace, prompt references the path | works at full size |
| Inline prompt text | **truncated at ~191 KB** (258 KB prompt lost 67 KB) |
| `git diff \| agy -p ...` | **stdin ignored** in text print mode |

Use `diff.patch` / `CONTEXT.md` only for an intentional frozen snapshot,
inaccessible source, or selected baseline that the worker cannot obtain itself.
Name such files in the prompt and retain their provenance. Permission settings
are a separate decision: select them for the required reads, commands, and
artifact writes, not as a substitute for context discovery.

## Integration: canonical skills + MCP servers

For installation or integration changes, follow
[Skills and MCP integration](references/skills-and-mcp-integration.md):
explicit setup paths, plugin-backed canonical skills, and isolated TurboVault.
Keep the MCP allowlist personal-only on mixed-sensitivity hosts; never copy all
Hermes backends into Antigravity's global config. Check the actual account and
vault boundary before granting permission bypasses. `--add-dir` grants file
access, not skill installation. Verify live skill loading and MCP access using
the ordered checks under Verification below.

## Reviewing work (dynamic, no baked prompts)

Do **not** wrap reviews in a script with a fixed rubric. A frozen prompt checks
every change against the same criteria and misses what makes *this* change
risky. The rubric must come from the subject and from the skills `agy` has
loaded; the Hermes agent's job is to hand over the subject and to verify the
findings afterwards.

Two steps, one conversation:

**1 — Locate the subject, then let `agy` brief itself.**

Use a unique scratch workspace per review run for the brief, findings, and JSON
results; add the subject repository with `--add-dir` and identify vault content
through TurboVault. A scratch workspace separates output artifacts, but is not
a read-only sandbox. Do not reuse another run's output directory: matching
filenames do not establish which conversation produced an artifact.
Before a repeat review, retire the previous run's brief/findings from the active
workspace when cleanup is authorized; preserve needed evidence in an explicitly
named archive outside the next review's context. Match artifacts to the captured
conversation ID before moving or deleting them, because another writer may own
a similarly named report. Do not copy old findings into a fresh review by default.

Before launch, establish the review boundary:

1. Inspect status and tracked paths in each repository; name the intended packages,
   authoritative spec, and known pre-existing edits in a short scope file. Let the
   reviewer inspect these sources directly; if a snapshot is needed, export only
   relevant paths, not the entire dirty worktree or every untracked file.
2. Include new in-scope files explicitly: `git diff` omits untracked files. If the
   subject has no tracked baseline, label it a current-state/spec review; do not
   invent a before-state or attribute the full file to the implementation.
3. Separate independently executed checks from implementer self-reports. Preserve
   the actual commands and results, but keep suspect claims open for review. Count
   metadata constraints on parsed values, not serialized YAML quotes or whitespace.
4. Check the reviewer account, workspace sensitivity, and MCP allowlist before
   launch. Treat prompt-only write prohibitions as instructions, not enforced
   permissions—especially with `--dangerously-skip-permissions`. If read-only
   enforcement is required, establish it before granting access; a later snapshot
   comparison can detect changes but cannot prevent them or prove no writes occurred.

From that run's scratch workspace, use this shape (replace placeholders with
verified roots and the exact model name from `agy models`):

```
agy --add-dir <subject-repo> --model '<exact model display name>' --output-format json -p 'Lies zuerst ./SCOPE.md. Lade die dort genannten Skills. Prüfe den Repository-Stand direkt; lies die dort benannten Vault-Notizen über TurboVault. Schreibe ./BRIEF.md: Änderungsabsicht, konkrete Prüfkriterien und Risiken. Noch keine Bewertung und keine Änderungen am Prüfgegenstand. Antworte nur mit dem Pfad.'
```

Keep the JSON envelope and capture its `conversation_id` for step 2. Include
an explicit Git baseline in `SCOPE.md` when reviewing a diff, or state that the
review is current-state/spec-based when no tracked baseline exists.

The briefing is the deliverable of step 1: it names the affected areas, the
cross-references that must still hold, and the specific risks. It is far more
targeted than any static list because the model just read the change.

**2 — Review against that briefing, in the same conversation.**

```
agy --conversation <captured-conversation-id> --add-dir <subject-repo> --model '<exact model display name>' --output-format json -p 'Reviewe jetzt diesen Change gegen dein eigenes BRIEF.md.
Arbeite die Prüfpunkte ab, belege jeden Befund an den Originalquellen.
Nur verifizierte Befunde, keine Vermutungen, keine Stil-Nitpicks und keine
Änderungen am Prüfgegenstand. Schreibe ./FINDINGS.md mit je Datei:Zeile,
Schweregrad, Problem, Fix.'
```

- `--continue` (or better, `--conversation <id>` captured from step 1's `--output-format json` envelope, which stays safe if parallel `agy` runs occur) reuses the conversation, so a large diff is not read twice.
- Ask for the findings **in a file**: long prose in stdout is unreadable, and
  the file survives.
- Budget `(High)`-model structural reviews generously: step 1 + step 2 on a ~36-file diff with `'Gemini 4 Neon (High)'` took ~3.5m + ~10.2m, so use `timeout=900` (or `background=true`) rather than a 600s default; use `(Medium)` for routine diffs.
- Static parsing is not a runtime check: when a change introduces or modifies schema, SQL, or `.base` query artifacts, instruct step 2 to run a live runtime smoke test against the target tool/MCP (e.g. TurboVault `query_base`), or run it in the calling agent — `yaml.safe_load` misses semantic errors.
- Verify every finding you accept or fix against the current repository or runtime;
  spot-checking a few does not justify claiming all findings reproduce. Keep an
  unverified finding explicitly pending, and reject one that fails reproduction.
  If an artifact or script appears missing, resolve its path from the package or
  review workspace before rejecting the reviewer's claim.
- Classify each accepted discrepancy before editing: implementation defect,
  outdated specification, or internally contradictory specification. Read all clauses
  governing the disputed behavior and compare the baseline; do not silently choose
  one clause and call the other an implementation defect. If the user has already
  authorized that behavior, reconcile the specification; otherwise present the exact
  conflict and a recommendation before changing the contract. When the user chooses
  existing behavior, correct the specification and affected instructions rather than
  changing implementation to satisfy a superseded requirement. For stale consumer
  metadata, verify the consumer's current shape first; correct obsolete declarations
  rather than widening a shared compatibility contract to preserve them.
- **A pre/post snapshot difference proves that something changed, not who
  changed it.** Before reverting any file a snapshot comparison flags, identify
  the actor. A second authorized writer can share the working tree (a background
  self-improvement review, a parallel worker, the user's own editor), and its
  edits look exactly like a permission violation. Modification times and matching
  filenames do not establish authorship either. Reverting first and asking later
  destroys authorized work. Leave unknown attribution explicit; revert only when
  evidence establishes an unauthorized change.
- After applying findings, distinguish **reviewed original**, **fixes incorporated**, and
  **fixed revision re-reviewed**. Do not report the last state without another review of
  the changed bytes; a review's conditional approval does not verify its proposed fixes.
  Keep document approval status unchanged until the user explicitly approves it.
- When reviewing a package split or major skill upgrade, trace existing consumers before
  accepting a deferred migration: an in-place package replacement affects unmigrated
  projects immediately. Check template fields against the target lint, ownership of every
  retained rule/file, and coverage across excluded subtrees; manifests alone miss these seams.
- Track dispositions by finding ID: fixed, specification corrected, deferred, rejected,
  or unverified. Derive remaining counts and lists from those dispositions; a finding
  resolved by a specification correction is not still open. Keep executed test counts
  separate from earlier runs and reviewer self-reports, because stale totals misstate coverage.
- When asked to audit what happened or clarify review scope, inspect read-only first
  and report before making more fixes or deleting artifacts; an audit request is not
  permission to keep implementing. Separate implementation, consumer/config changes,
  review artifacts, and unrelated concurrent edits. Include changed specifications
  and consumers in integration review even when the primary deliverable is a package.
- Reconcile the finding dispositions with the change doc, task state, and case log
  before reporting; stale summaries obscure what was actually reviewed. Evaluate
  compatibility exceptions per subcheck and its prerequisites, not only by check ID,
  because a mixed check can combine schema validation with unavailable backlog checks.
- Report completion briefly: artifact, actual review verdict, incorporated fixes, remaining
  approval or verification boundary. Link the detailed report rather than repeating the spec.
  When the user asks what a check or finding means, explain its purpose, one concrete
  failure example, practical consequence, and proposed decision in plain language before
  using check numbers or severity labels; those identifiers are not explanations.
- `.agy-review/` belongs in `.gitignore`.
- For a machine-readable variant, add `--output-format json --json-schema
  <file>` to step 2 — but keep the *prompt* dynamic; the schema only fixes the
  shape, not the criteria.

## Core paths

- Binary / entrypoint: `agy`
- App data dir: `~/.gemini/antigravity-cli/`
- Settings file: `~/.gemini/antigravity-cli/settings.json`
- Keybindings file: `~/.gemini/antigravity-cli/keybindings.json`
- Logs: `~/.gemini/antigravity-cli/log/cli-*.log`
- Conversations: `~/.gemini/antigravity-cli/conversations/`
- Brain artifacts: `~/.gemini/antigravity-cli/brain/`
- History: `~/.gemini/antigravity-cli/history.jsonl`
- Plugin staging: `~/.gemini/antigravity-cli/plugins/<plugin_name>/`

## Quick Reference

### Wrapper commands
- `agy changelog`
- `agy help`
- `agy install`
- `agy plugin` / `agy plugins`
- `agy update`

### Useful flags
- `--add-dir` (repeatable)
- `--agent`
- `--continue` / `-c`
- `--conversation` / `--resume` / `-r`
- `--dangerously-skip-permissions`
- `--disable-slash-commands`
- `--effort low|medium|high|xhigh|max`
- `--input-format text|stream-json`
- `--json-schema <file|json>` (requires `--output-format json`)
- `--log-file`
- `--mode accept-edits|auto|plan`
- `--model`
- `--new-project` / `--project`
- `--output-format text|json|stream-json`
- `--print` / `-p` / `--prompt`
- `--print-timeout` (default `0` = wait for turn completion)
- `--prompt-interactive` / `-i`
- `--remote-agent` / `--remote-control`
- `--sandbox`
- `--settings <json|file>` (session-only overrides)
- `--version`

### Plugin subcommands (`agy plugin --help`)
- `list`, `import [source]`, `install <target>`, `uninstall <name>`,
  `enable <name>`, `disable <name>`, `validate [path]`, `link <mp> <target>`,
  `help`

### Install flags (`agy install --help`)
- `--dir`, `--skip-aliases`, `--skip-path`

### In-session slash commands
- **Conversation control:** `/resume` (`/switch`), `/rewind` (`/undo`),
  `/rename <name>`, `/clear`, `/fork`, `/reset`, `/new`
- **Settings & tools:** `/config`, `/settings`, `/permissions`, `/model`,
  `/keybindings`, `/statusline`, `/tasks`, `/skills`, `/mcp`, `/open <path>`,
  `/usage`, `/logout`, `/agents`
- **Prompt helpers:** `@` path autocomplete, `esc esc` clears the prompt (when
  not streaming), `!` runs a terminal command directly, `?` opens help

## Settings and permissions

### Common settings keys (`settings.json`)
- `allowNonWorkspaceAccess`
- `colorScheme`
- `permissions.allow`
- `trustedWorkspaces`

### Permission modes
`request-review`, `always-proceed`, `strict`, `proceed-in-sandbox`.

### Sandbox behavior
- `enableTerminalSandbox` is a boolean in `settings.json`; default `false`.
- Launch-time overrides (`--sandbox`, `--dangerously-skip-permissions`) can
  supersede persistent settings for the current session.

## Authentication behavior

- The CLI tries the OS secure keyring first.
- With no saved session, it falls back to browser-based Google sign-in.
- Locally it opens the default browser; over SSH it prints an authorization URL
  and expects the auth code pasted back.
- `/logout` removes saved credentials.

## Plugins

- Plugins stage under `~/.gemini/antigravity-cli/plugins/<plugin_name>/`.
- They can bundle skills, agents, rules, MCP servers, and hooks.
- `agy plugin list` returning no imported plugins is a valid empty state.

## Pitfalls

- `agy help` shows wrapper commands, not interactive slash commands.
- **Inline prompts are truncated at ~191 KB** (a 258 KB prompt arrived with a
  visible `<truncated 67244 bytes>` marker). Never paste a big diff or document
  into `-p`; write it to a file in the workspace and point the prompt at it.
- **stdin is not read** in text print mode — `git diff | agy -p ...` silently
  ignores the piped content (the model answers as if nothing was piped). Only
  `--input-format stream-json` consumes stdin.
- `--json-schema` without `--output-format json` fails immediately with exit 1.
- `agy --version` is the safe non-interactive version check; `agy version` is
  interactive and can fail without a real TTY.
- First place to look for failures: `~/.gemini/antigravity-cli/log/cli-*.log`
  (read with `read_file`).
- Don't confuse persistent JSON settings with launch-time overrides.
- `~/.gemini/antigravity-cli/bin/agentapi` is a thin wrapper to `agy agentapi`.
- On WSL, token storage is file-based, so auth issues are usually local-file /
  session-state problems, not browser-only problems.
- Workspace identity can depend on launch directory and the `.antigravitycli`
  project marker.
- `agy -p` prints plain text by default — but with `--output-format json` you
  get a real envelope to parse (`conversation_id`, `status`, `response`,
  `structured_output`, `usage`). Do not hand-roll prose parsing when the JSON
  mode is available.
- Bound print runs with `--print-timeout` (default `0` = unbounded, waits for
  the turn), not `--max-turns` (which does not exist on `agy`).
- Models whose display name already includes an effort suffix (e.g. `'Gemini 4 Neon (High)'`, `'Gemini 4 Hydrogen (High)'`) fail with exit 1 if `--effort` is also passed (`--effort is not supported for model ...`). Omit `--effort` for those model names.

## Verification

Distinguish **CLI ready** (authenticated print call works) from **integration
ready** (canonical skills load and the intended MCP backend responds). Report
readiness briefly in German with the tested boundary and any remaining blocker;
do not equate a successful setup exit with a working integration.

For setup changes, verify in this order:

1. Run `bash -n scripts/setup-agy.sh`, check `--help`, and confirm missing required
   flags fail before installation. Supply host paths explicitly when executing
   the setup; select a personal-only TurboVault config on mixed-sensitivity hosts.
2. Run setup twice with the same arguments; require the second run to retain the
   same plugin and skills symlink. Idempotency must also update changed MCP paths
   or config, not merely skip an existing server.
3. Read back `~/.gemini/config/mcp_config.json` and check the exact executable,
   arguments, enabled state, cache environment, and server allowlist. Check the
   installed `skills` symlink independently; listing a plugin alone does not prove
   it points at the canonical directory.
4. From a non-sensitive scratch directory, run `agy -p` with a model selected
   from `agy models`, `--output-format json`, and the authorized permission mode.
   Ask it to call `turbovault:list_vaults` and confirm `antigravity-cli-use` is
   available. Compare returned vault names with the intended config; a successful
   JSON envelope alone does not prove the correct data boundary.
5. Report the OS actually tested; parameterized paths alone do not establish a
   Linux runtime pass. Keep structural skill validation separate from this live
   integration test.

For basic installation diagnostics, use the `terminal` tool (read files with
`read_file`):

1. `terminal(command="command -v agy")`
2. `terminal(command="agy --version")`
3. `terminal(command="agy help")`
4. `terminal(command="agy plugin list")`
5. `read_file` on `~/.gemini/antigravity-cli/settings.json`
6. `read_file` on the latest `~/.gemini/antigravity-cli/log/cli-*.log`
7. If needed, `read_file` on `~/.gemini/antigravity-cli/keybindings.json`

## Support files

- `scripts/setup-agy.sh` — idempotent setup (`--skills-dir`, `--turbovault-bin`,
  optional `--turbovault-config`/`--cache-dir`): installs/updates `hermes-skills`
  symlink and registers TurboVault MCP only.
- `references/cli-docs.md` — condensed notes from the getting-started, usage,
  and features docs.
