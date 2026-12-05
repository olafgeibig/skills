# Antigravity CLI reference

Load this reference for command, path, settings, permission, authentication, and
plugin details. The core operating procedure and verification stay in
`SKILL.md`.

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

## Wrapper commands

- `agy changelog`
- `agy help`
- `agy install`
- `agy plugin` / `agy plugins`
- `agy update`

## Useful flags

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

## Plugin subcommands (`agy plugin --help`)

- `list`, `import [source]`, `install <target>`, `uninstall <name>`,
  `enable <name>`, `disable <name>`, `validate [path]`, `link <mp> <target>`,
  `help`

## Install flags (`agy install --help`)

- `--dir`, `--skip-aliases`, `--skip-path`

## In-session slash commands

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