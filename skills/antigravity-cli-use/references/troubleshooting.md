# Antigravity troubleshooting

Load this reference when an `agy` invocation fails or behaves unexpectedly.
For basic installation diagnostics, follow **Verification** in `SKILL.md`.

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
- **Headless runs auto-deny permissions outside the curated allowlist**, and
  the failure is quiet in prose but explicit in the JSON envelope: `status:
  SUCCESS` with an empty `response` plus `denied_actions: [{action, display_name}]`
  (agy 1.5.21), and stderr names the missing rule. Reads inside the session cwd
  are allowed; writes/edits/`run_command` are not. Add explicit
  `mcp(<server>/<tool>)` or tool rules to `settings.json` before a review needs
  them, and verify the promised output file exists — not just the exit code or
  `status`.
- **`-p` swallows the next argument as its prompt.** `agy -p --output-format json 'x'`
  fails with "took --output-format as its prompt". Put flags before `-p` or
  attach the prompt: `agy --output-format json -p='x'`.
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