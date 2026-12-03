# Canonical skills and TurboVault integration

Use this recipe when installing or changing Antigravity's permanent skill/MCP integration. Re-check version-sensitive behavior after updating the CLI.

## Configure explicitly

Run the bundled setup with explicit canonical skill and executable paths; do not infer them from a host-specific checkout layout:

```bash
bash scripts/setup-agy.sh \
  --skills-dir /path/to/personal/skills/skills \
  --turbovault-bin /path/to/turbovault \
  --turbovault-config /path/to/personal-turbovault.yaml
```

Optional flags: `--turbovault-profile <P>` (default `production`), `--cache-dir <DIR>` (default `$HOME/.cache/agy-turbovault`), `--no-confirm-destructive`. Re-running updates the symlink and MCP entry in place. The interface targets macOS and Linux; verify execution on each OS before claiming runtime support.

## Load canonical skills through a plugin

A plugin loads skills; `--add-dir` only grants file access. Installation copies the plugin and rejects symlinks pointing outside it. Use the verified sequence:

1. Install a staging plugin containing a manifest and at least one placeholder skill:
   `agy plugin install "${HERMES_HOME:-$HOME/.hermes}/agy-plugins/hermes-skills"`.
2. Replace the installed plugin's copied `skills/` with a symlink to the canonical personal skill directory supplied through `--skills-dir`.
3. Verify that the installed symlink resolves to the intended canonical directory.

The installed plugin lives at `~/.gemini/config/plugins/hermes-skills/`; staging lives under `${HERMES_HOME:-$HOME/.hermes}/agy-plugins/hermes-skills/`. The loader follows the installed symlink at load time, so edited and new canonical skills need no reinstall. Bodies over 24000 bytes are truncated; `agy plugin validate --json` identifies affected skills.

## Isolate MCP data access

Do not copy all Hermes MCP servers into Antigravity: `~/.gemini/config/mcp_config.json` is global per OS user, and the CLI may use a personal Google account. Register only the intended TurboVault backend, bind it to a personal-only YAML on mixed work/personal hosts, and isolate its cache:

```bash
agy mcp add --env "XDG_CACHE_HOME=$HOME/.cache/agy-turbovault" \
  turbovault -- /path/to/turbovault --profile production --config /path/to/personal.yaml
```

Discover the current inventory rather than hardcoding tool counts. Tools are callable in print mode. The verified smoke-test route uses `--dangerously-skip-permissions`; authorize it only after checking the MCP allowlist and a non-sensitive workspace because it bypasses checks for the entire run.

Use the global Gemini config location for installed plugins and MCP entries; a plugin placed only in `~/.gemini/antigravity-cli/plugins/` is not visible to `agy plugin list`.

## Verify the integration

Follow the ordered setup verification in `SKILL.md`: syntax/help and invalid-argument checks, two setup runs, exact config/symlink read-back, then a live JSON print call that loads a canonical skill and calls TurboVault `list_vaults`. Report the actual OS tested and keep structural validation separate from the live integration result.
