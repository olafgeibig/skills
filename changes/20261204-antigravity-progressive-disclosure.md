---
change_id: 20261204-antigravity-progressive-disclosure
date: 2026-12-04
branch: edit/20261104-chores-and-bugs
status: draft
affected_skills:
  - antigravity-cli-use (1.6.0 -> 1.7.0)
---

# Change: Progressive Disclosure and Direct Context Access for `agy`

**Ticket:** none. No Backlog ticket owns this refactor; the change doc stays `draft` until one is
assigned.

## Goal Statement

Reduce the always-loaded `antigravity-cli-use` body and correct the context-handover guidance for the configured Antigravity installation. Detailed review and ACP procedures belong in focused references. `agy` already has the TurboVault MCP server and canonical skills, so prompts must name those resources directly instead of exporting their contents into workaround files.

## Summary

- **`SKILL.md` reduced from 488 (committed baseline) to 350 lines.** The dynamic two-step review procedure moved to `references/reviewing-work.md`; the ACP provider, host-bridge, and `agentapi` details moved to `references/acp-integration.md`; the command/path/settings catalog moved to `references/cli-reference.md`; known failure modes moved to `references/troubleshooting.md`; measured multi-turn behavior moved to `references/session-mode.md`.
- **Review guidance stays dynamic.** The main skill retains the three core steps and links the full scope-boundary checks, prompts, runtime-verification rules, and finding dispositions.
- **Direct vault and skill access is explicit.** On the configured installation, `agy` has TurboVault and the canonical skills through the `hermes-skills` plugin. Vault notes/MoCs and skills are named directly; no file-export workaround is needed.
- **Path requirements are explicit.** Project files require the repository/workdir plus exact directory or file paths. Inspecting or editing skill/project source also requires its path, including installed/canonical skills; a skill name is sufficient only for using the skill.
- **ACP guidance matches the current §6 boundary.** The provider route is marked prohibited; the CLI-as-tool and ACP-host routes remain the permitted shapes.
- **Package metadata updated.** Version `1.6.0` → `1.7.0`; support-file links and `UPSTREAM.md` file classes include the new references.

## Conceptual Deltas

### 1. Progressive disclosure for a large operator skill

The main skill keeps triggers, decisions, core procedures, pitfalls, and verification. Long review and ACP procedures load only when their task is active, reducing the context cost of every `agy` invocation without dropping the detailed guidance.

### 2. Names for accessible capabilities, paths for source files

TurboVault and the canonical skill plugin are part of `agy`'s configured capability surface. A prompt can therefore say “read vault note X” or “load skill Y” without materializing those resources. File paths remain necessary for arbitrary project files and for inspecting or editing the source of a project or installed skill. This replaces the earlier file-handover default for accessible vault and skill context.