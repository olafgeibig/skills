# ACP integration (`agy acp`)

Load this reference when wiring Antigravity into an ACP host or choosing between
the CLI harness and the provider route. Read the **Terms boundary** in
`SKILL.md` first: the provider route is the "raw model proxy for an external
agent loop" case that §6 forbids; the CLI-as-tool and the ACP-host routes are
the permitted ones. Read on for the verified handshake, host bridge, MCP and
skill behaviour.

`agy acp` starts the **Agent Client Protocol** stdio server. It is a subcommand,
not a `--acp` flag. Verified handshake, agy 1.5.21:

```json
{"agentInfo":{"name":"Antigravity ACP Server","version":"1.5.21"}}
```

`agentCapabilities`: `loadSession`, `resume`, `close`, `list`,
`additionalDirectories`. `authMethods`: `oauth-personal`, `oauth-business`,
`gemini-api-key`, `agent-platform`.

An ACP **host** owns the conversation and drives Antigravity as its agent — that
is what Zed does (its external-agent registry runs `agy_acp_server.par`).
Terminal auth: `agy acp --login`. `--process-per-session` isolates workers,
`--ide-mcp-port <n>` exposes host IDE tools over MCP.

Three separate things carry the name "ACP" around Hermes; the direction decides
which one applies. Only the server route below and the ACP host bridge are
permitted; the provider route is prohibited by §6:

| Direction | How | What you get |
| --- | --- | --- |
| Hermes as ACP **server** | `hermes acp` | An editor (Zed, VS Code, JetBrains) drives Hermes; Hermes keeps its tools, memory, skills |
| Hermes as ACP **client** (drives an ACP server) | model-provider plugin, `auth_type: external_process` | **Prohibited by §6**: agy would become Hermes' **model backend** — the raw-model-proxy shape |
| No generic "ACP subagent" | — | `delegate_task` routes to model providers; it does not speak foreign agent protocols |

## The installed provider (prohibited route; zeus profile, verified 2026-12-04)

> **Do not use this route.** It repurposes the Antigravity harness as a raw model
> proxy for an external agent loop, which §6 prohibits. The details below are
> retained as diagnostic evidence for the installed artifacts, not as a workflow.

`antigravity-acp-provider` v0.9.5 (rhgo1749, catalog tier `community`) drives
**Google's own** `agy_acp_server` over ACP and holds no credentials:

- Plugin: `~/.hermes/profiles/zeus/plugins/antigravity-acp-provider/`.
- Server binary is a **separate install**, not part of the plugin: the catalog
  path only installs the provider. Get the server from the pinned checkout
  (`python3 scripts/install_official.py`; 100 MB from `dl.google.com`,
  SHA-256-pinned), launcher at `~/.local/bin/antigravity-acp-official`, binary at
  `~/.local/opt/antigravity-acp/1.5.2/agy_acp_server.par`. `--status` / `--verify`
  / `--uninstall` are read-only respectively complete.
- The installed route was exercised with `hermes -z '…' --provider
  antigravity-acp` and with "Antigravity ACP" in the model selector. **Explicit
  model ids need the provider prefix**: `-m antigravity-acp/gemini-4-neon`
  works; a bare `-m gemini-4-neon` next to `--provider antigravity-acp` makes
  the Go server fail with `json: cannot unmarshal array into Go struct field
  .type of type string` (0.9.5 against server 1.5.2; v0.10.0 ships JSON-Schema
  union normalisation). This is diagnostic evidence only, not a supported
  workflow.
- Tools: Hermes' own (a `terminal` call answered a file count correctly); the
  server's native `run_command` is disabled at launch. Antigravity's harness —
  its skills, project context, planning — is **not** in play. For that shape
  (Google's agent, Hermes as panel) a host bridge is needed; see **Host bridge**
  below.

The client route works (handshake, `list_models` → `gemini-4-neon`,
`gemini-pro-orchestrator`, `claude-opus-5-5`, …; one trivial turn 5.5 s versus
7.4 s for `agy -p`, so latency is no argument). It is **not** a way to delegate
work into Antigravity's harness: `ACPClient` answers
`session/request_permission` with `cancelled`, so agy cannot run its own mutating
tools, and Hermes' tools reach it only as a prompt-level `<tool_call>` bridge.
The route is technically functional but prohibited by §6. Use `agy -p` for the
**harness**, or the host bridge below for a persistent harness session.

`agy agentapi` — and anything reading `ANTIGRAVITY_LS_ADDRESS` (default
`localhost:5387`, CSRF-token gated) — needs the running Antigravity IDE /
language server; headless it fails with "ANTIGRAVITY_LS_ADDRESS is not set".
`agy remote-control start` registers a daemon so Antigravity's web/app can drive
a CLI session on this machine. Neither is a programmatic API for Hermes.

## Host bridge — the Zed shape, verified 2026-12-04

A ~170-line host prototype (`agy_session`-style: spawn `agy acp`, `initialize`,
`session/new`, `session/prompt`, answer server requests) reproduces what Zed does,
and it delivers the three things the CLI route fumbles:

| Requirement | Verified result |
| --- | --- |
| Project context | agent read `AGENTS.md` from the session cwd itself — no file handover, no prompt bloat |
| MCP servers | `session/new` accepts `mcpServers: [{name, command, args, env: []}]`; a stdio MCP server supplied by the host was listed and called (`Run mcp_demo_echo` → `ECHO: HALLO-VON-MCP`). So Hermes can hand its own `mcp_servers` to the session instead of maintaining `~/.gemini/config/mcp_config.json` |
| Skills | the session listed the 30 Hermes skills from the hermes-skills plugin bridge (`vault-ops`, `turbovault-use`, `dossier-project`, …) |
| Permissions | `session/request_permission` arrives with real options (`allow_once`, `reject_once`); answering `{"outcome":{"outcome":"selected","optionId":…}}` lets agy execute. `ACPClient` answers `cancelled`, which is why the provider route can never write |

One process, one session, streamed `session/update` events (`tool_call`,
`agent_message_chunk`, `tool_call_update`). What it does **not** provide is
Hermes' own tools inside the session — that is the prohibited provider route.
Use the host bridge for a persistent harness session; do not route Antigravity
turns into Hermes' loop.