---
change_id: 20261203-antigravity-setup
date: 2026-12-03
branch: edit/antigravity-setup
status: draft
affected_skills:
  - antigravity-cli-use (1.0.0 -> 1.1.0)
---

# Change: Make `setup-agy.sh` Explicit, Portable, and MCP-Isolated

## Goal Statement

Make `antigravity-cli-use/scripts/setup-agy.sh` work cleanly across macOS (`bosch`) and Linux without hardcoded machine paths, and prevent accidental exposure of work-specific MCP servers or vaults when wiring `agy`.

## Summary

- **Required explicit flags:** replaced the hidden `SKILLS_DIR` default (`~/work/agent-skills/...`) and hardcoded `MCP_BIN` (`$HOME/.local/bin/turbovault`) with mandatory `--skills-dir <DIR>` and `--turbovault-bin <BIN>` flags.
- **Per-host TurboVault isolation:** added optional `--turbovault-config <YAML>`, `--turbovault-profile <P>` (default `production`), `--cache-dir <DIR>` (default `$HOME/.cache/agy-turbovault` passed as `XDG_CACHE_HOME`), and `--no-confirm-destructive`.
- **Idempotent MCP updates:** `agy mcp add` now runs on every invocation so updated paths/configs actually overwrite existing entries instead of being skipped.
- **Selective MCP policy documented:** `SKILL.md` explicitly states to register only `turbovault` (with a personal YAML on mixed work/personal hosts) rather than copying all Hermes `mcp_servers`.
- **Package version bumped:** `1.0.0` → `1.1.0` (`UPSTREAM.md` updated to match).

## Conceptual Deltas (Input for Concept Documentation Update)

### 1. Explicit host-path injection over convention defaults

Machine-neutral setup scripts in canonical skills must not assume a fixed checkout path or binary location across hosts (`bosch` macOS vs Linux). Requiring `--skills-dir` and `--turbovault-bin` turns missing host knowledge into an immediate, explicit CLI error instead of silent path drift.

### 2. Selective MCP boundary for external coding CLIs

Even when Hermes runs with multiple MCP servers (including work-specific ones), wiring an external CLI like `agy` (consumer Google OAuth, global `~/.gemini/config/mcp_config.json`) requires an explicit allowlist (`turbovault` only) and a dedicated `--turbovault-config` plus isolated `XDG_CACHE_HOME` rather than mirroring `mcp_servers`.
