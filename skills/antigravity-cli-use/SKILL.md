---
name: antigravity-cli-use
description: "Antigravity CLI (agy): delegate, review, plugins, auth."
version: "1.2.0"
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
- **Large context must go into files, never into the prompt** — an inline
  prompt is truncated at roughly 191 KB, and stdin is ignored in text print
  mode. See "Context handover" below.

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

The rule that governs every delegation: **context goes into files, not into the
prompt.** Measured on this install:

| Route | Verdict |
| --- | --- |
| `workdir=<repo>`, agy reads files itself | works, any size (a 258 KB file was read completely and answered correctly) |
| `--add-dir <path>` (repeatable) for roots outside the workspace | works |
| Context written to a file in the workspace, prompt references the path | works at full size |
| Inline prompt text | **truncated at ~191 KB** (258 KB prompt lost 67 KB) |
| `git diff \| agy -p ...` | **stdin ignored** in text print mode |

Practical shape for review or delegation: write `diff.patch` / `CONTEXT.md` /
`TASK.md` into the workspace, name it by relative path in the prompt, and tell
agy to read it *first* and to consult the repo for call sites. Reading files
needs no permission flag; writes and terminal commands do
(`--dangerously-skip-permissions` or `--mode accept-edits`).

Prompt skeleton that works:

```
Der zu prüfende Diff liegt vollständig in `diff.patch`. Lies diese Datei ZUERST
und vollständig. Nutze das Arbeitsverzeichnis als Kontext: schlage Call-Sites und
Definitionen im Originalcode nach, damit Findings belegt sind.
```

## Integration: canonical skills + MCP servers

`agy` can be wired permanently into a machine's personal skill corpus and
TurboVault MCP server — no flags on each call. `scripts/setup-agy.sh` does it
idempotently and requires the canonical personal skills directory and TurboVault
executable explicitly; do not infer either from a host-specific checkout layout.
The interface is intended for macOS and Linux; verify execution on each target
OS before claiming cross-platform runtime support:

```bash
bash scripts/setup-agy.sh \
  --skills-dir /path/to/personal/skills/skills \
  --turbovault-bin /path/to/turbovault \
  --turbovault-config /path/to/personal-turbovault.yaml
```

Optional flags: `--turbovault-profile <P>` (default `production`),
`--cache-dir <DIR>` (default `$HOME/.cache/agy-turbovault` for isolated
`XDG_CACHE_HOME`), `--no-confirm-destructive`. Re-running updates both the
symlink and the `turbovault` MCP entry in place.

**Skills.** A plugin is the only way `agy` loads skills (`--add-dir` merely makes
files readable). The install step **copies** the plugin and rejects symlinks
that point outside it, so a plain `agy plugin install <canonical skills dir>`
fails with "symlink … points outside". Workaround, verified working:

1. `agy plugin install "${HERMES_HOME:-$HOME/.hermes}/agy-plugins/hermes-skills"`
   (manifest + a placeholder skill — install needs ≥1 component)
2. replace the copied `skills/` with a symlink to the canonical personal skills
   directory

Layout ends up as:

```
${HERMES_HOME:-$HOME/.hermes}/agy-plugins/hermes-skills/  # source: plugin.json only
~/.gemini/config/plugins/hermes-skills/                   # installed
└── skills -> <canonical personal skills dir>             # passed via --skills-dir
```

The loader follows the symlink at load time, so **new and edited skills appear
without reinstalling** (verified by dropping in a throwaway skill). Skill bodies
over 24000 bytes are truncated by the loader — `agy plugin validate --json`
lists which ones.

**MCP (TurboVault only — isolate work/external MCPs).** Do **not** blindly copy
every server from Hermes's `mcp_servers` into `agy`: `~/.gemini/config/mcp_config.json`
is global per OS user, and `agy` often runs under a personal Google account.
Register **only** `turbovault`, bind it to a non-sensitive personal YAML via
`--turbovault-config` on mixed work/personal hosts, and isolate `XDG_CACHE_HOME`
so its project cache never collides with Hermes profiles:

```bash
agy mcp add --env "XDG_CACHE_HOME=$HOME/.cache/agy-turbovault" \
  turbovault -- /path/to/turbovault --profile production --config /path/to/personal.yaml
```

Discover the current tool inventory rather than hardcoding a tool count; tools
are callable in print mode. The verified smoke-test route uses
`--dangerously-skip-permissions`; use it only after checking the global MCP
allowlist and a non-sensitive working directory, because it bypasses permission
checks for the whole run. Note the config lives in the
*global* Gemini dir (`~/.gemini/config/plugins`, `agy mcp list`), not under
`~/.gemini/antigravity-cli` — a plugin dropped into `antigravity-cli/plugins/`
is invisible to `agy plugin list`.

## Reviewing work (dynamic, no baked prompts)

Do **not** wrap reviews in a script with a fixed rubric. A frozen prompt checks
every change against the same criteria and misses what makes *this* change
risky. The rubric must come from the subject and from the skills `agy` has
loaded; the Hermes agent's job is to hand over the subject and to verify the
findings afterwards.

Two steps, one conversation:

**1 — Subject materialized, then let `agy` brief itself.**

```
git diff --no-color --find-renames <base> > .agy-review/diff.patch
git log -1 --format='%H%n%s%n%b' > .agy-review/commit.txt

agy -p 'Der Change liegt in .agy-review/diff.patch, die Commit-Nachricht in
.agy-review/commit.txt. Schreibe .agy-review/BRIEF.md: was geändert wurde und
mit welcher Absicht, was fachlich zu prüfen ist, und welche Risiken dieser
Change konkret mitbringt. Kriterien aus dem geladenen Skill <passender Skill>.
Keine Bewertung, nur Scope. Antworte nur mit dem Pfad.'
```

The briefing is the deliverable of step 1: it names the affected areas, the
cross-references that must still hold, and the specific risks. It is far more
targeted than any static list because the model just read the change.

**2 — Review against that briefing, in the same conversation.**

```
agy --continue -p 'Reviewe jetzt diesen Change gegen dein eigenes BRIEF.md.
Arbeite die Prüfpunkte ab, belege jeden Befund an der Datei (im Repo suchen,
Stellen lesen). Nur verifizierte Befunde, keine Vermutungen, keine
Stil-Nitpicks. Schreibe das Ergebnis nach .agy-review/FINDINGS.md mit je
Datei:Zeile, Schweregrad, Problem, Fix.'
```

- `--continue` (or better, `--conversation <id>` captured from step 1's `--output-format json` envelope, which stays safe if parallel `agy` runs occur) reuses the conversation, so a large diff is not read twice.
- Ask for the findings **in a file**: long prose in stdout is unreadable, and
  the file survives.
- Budget `(High)`-model structural reviews generously: step 1 + step 2 on a ~36-file diff with `'Gemini 4 Neon (High)'` took ~3.5m + ~10.2m, so use `timeout=900` (or `background=true`) rather than a 600s default; use `(Medium)` for routine diffs.
- Static parsing is not a runtime check: when a change introduces or modifies schema, SQL, or `.base` query artifacts, instruct step 2 to run a live runtime smoke test against the target tool/MCP (e.g. TurboVault `query_base`), or run it in the calling agent — `yaml.safe_load` misses semantic errors.
- Always verify: spot-check two or three findings against the repo before
  forwarding them. Self-reported findings are claims, not facts. A finding that
  does not reproduce is deleted, not softened.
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
