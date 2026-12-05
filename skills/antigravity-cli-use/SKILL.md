---
name: antigravity-cli-use
description: "Antigravity CLI (agy): delegate, review, plugins, auth."
version: "1.7.1"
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
  auth via the OS keyring / browser sign-in (see `references/cli-reference.md`).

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

To inspect Antigravity's own files, use `read_file` on the paths in
`references/cli-reference.md` — do not read them through the terminal.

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

### Session mode — the default for multi-turn work

`agy --conversation <id>` keeps one conversation across process invocations.
Capture the ID from the first `--output-format json` envelope and reuse it;
`--continue` is unsafe when parallel runs are possible. Reads inside the session
cwd need no allow-rule; writes, edits, and `run_command` do.

Load [Session mode](references/session-mode.md) for the measured turn behavior,
permission details, and token/caching notes.

### Orchestration boundary

Antigravity is a **worker execution backend or third-opinion reviewer** — an
execution detail owned by the agent/profile running a task, NOT a first-class
orchestration primitive. Do not put `agy` on a kanban board as its own card or
treat it as a coordination layer; route work through the normal task graph and
let the assigned worker choose `agy` (vs. codex/claude-code/direct tools) as its
method. Reach for it explicitly only when the user asks, when a worker is
configured to wrap it, or when you want a Gemini-family cross-check against
another agent's plan or diff.

## ACP integration (`agy acp`)

`agy acp` starts an Agent Client Protocol stdio server. Use `agy -p` when you
need Antigravity's harness, or host `agy acp` from a third-party UI when you
want a persistent session with its own tools and permissions. The provider
route (Antigravity supplying turns for Hermes' loop) is **not** a permitted
shape under §6 — do not recommend it.

Load [ACP integration](references/acp-integration.md) for the verified
handshake, installed provider, host bridge, MCP/skill behavior, and the
`agentapi` boundary.

## Terms boundary (read before wiring agy into anything)

Antigravity Terms §6 were **rewritten on 2026-12-04** (page `last-modified`
06:07 UTC). The older text — "using third party software … is a breach" — is
still served by caches and by `web_extract`; always `curl` the page and check
`last-modified` before reasoning about policy.

Current §6 prohibits (a) using entitlements/credentials such as OAuth tokens
**directly** inside third-party software outside the official runtime,
(b) modifying or bypassing the runtime, **or repurposing the harness as a raw
model proxy for an external agent loop or inference backend**, or (c) sharing,
pooling, or reselling entitlements. It then permits, verbatim:

> "running the unmodified Antigravity harness through its supported
> interfaces—such as wrapping it with a third-party user interface (e.g., via
> agent client protocol), calling it as a tool or subagent from another
> harness, using the Antigravity CLI in headless mode, or configuring it through
> supported customization and extension mechanisms (such as custom agents, MCP
> servers, skills, rules, hooks, plugins, or supported prompt extensions)—is
> permitted."

The FAQ says the same twice: `agy -p` "including calling it as a tool or
subagent from another harness" is permitted; only the raw-model-proxy and
entitlement-pooling cases are not. Remedy for violations is suspension of
Antigravity access with an appeal path, not the Google account.

Mapping for this skill:

| Use | Status |
| --- | --- |
| `agy -p` / `agy --conversation` driven by Hermes | **permitted** (tool or subagent from another harness) |
| `agy acp` hosted by Hermes as a third-party UI (ACP host bridge) | **permitted** (wrapping via agent client protocol) |
| Antigravity as model backend for Hermes' loop (`antigravity-acp-provider`, `antigravity-oauth`, `…-directsdk`) | **prohibited** — that is exactly "repurposing the harness as a raw model proxy for an external agent loop" |

Unchanged and still the sharper risk for work data: §5 — Interactions may be
viewed by Google staff and should not carry confidential material.

## Context handover (measured, agy 1.5.21)

Prefer **locators over copies**. On this configured installation, `agy` has the
TurboVault MCP server and the canonical skills through the `hermes-skills`
plugin. It can retrieve vault notes and load skills itself; do not build
file-export workarounds for context it can access directly.

| Context | What to pass |
| --- | --- |
| Vault notes and MoCs | Vault name plus note/MoC name or vault-relative path; tell it to load `turbovault-use` (and `vault-ops` when needed). Do not export the note content. |
| Skills to use | Skill name(s), e.g. `vault-ops` or `turbovault-use`. There is no need to enumerate their files. |
| Project files | Repository/workdir plus the exact directory or file path, including specs and plans. Use `--add-dir` for roots outside the workspace; a project name alone is not a locator. |
| Skill or project source to inspect/edit | The directory or file path. This also applies to installed/canonical skills: a name is enough to *use* a skill, not to locate its editable source. |
| Inaccessible or frozen context | A materialized file path plus its provenance. |

Check the actual skill and MCP availability before relying on it. `--add-dir`
grants file access, not skill installation.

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
inaccessible source, or selected baseline that the worker cannot obtain itself
— including an uncommitted working tree that concurrent writers may change
mid-review; review the frozen copy so line references stay attributable to the
captured baseline.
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

Use `agy` as a dynamic reviewer, not a wrapper with a baked rubric. Load
[Reviewing work](references/reviewing-work.md) for the complete two-step
procedure, scope-boundary checks, prompts, and finding-disposition rules.

1. In a unique scratch workspace, define the review boundary and let `agy`
   write `BRIEF.md` from the actual sources.
2. Resume the captured conversation and review against that brief into
   `FINDINGS.md`.
3. Verify every accepted finding against current sources or runtime; a fixed
   revision is not re-reviewed until another review covers the changed bytes.

Name vault notes and skills directly; give exact paths for project files and
for skill/project source that must be inspected or edited (see **Context
handover**).

## CLI reference and troubleshooting

Load [CLI reference](references/cli-reference.md) for core paths, wrapper
commands, flags, slash commands, settings, permissions, authentication, and
plugins. Load [Troubleshooting](references/troubleshooting.md) for known failure
modes and permission pitfalls.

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
- `references/skills-and-mcp-integration.md` — canonical skill plugin and
  isolated TurboVault setup.
- `references/reviewing-work.md` — dynamic two-step review procedure,
  scope-boundary checks, prompts, and finding-disposition rules.
- `references/acp-integration.md` — ACP provider/host-bridge details and
  verified integration boundaries.
- `references/cli-reference.md` — core paths, commands, flags, settings,
  permissions, authentication, and plugins.
- `references/troubleshooting.md` — known failure modes and permission
  pitfalls.
- `references/session-mode.md` — measured multi-turn conversation behavior,
  permissions, and token/caching notes.
