# TurboVault Configuration Reference

Declarative reference for TurboVault 4.x configuration, startup/cache mechanics, multi-vault registration, write backends, and tool visibility.

- For step-by-step setup, config audits, post-update checks, or default diagnosis/repair, follow `references/wf-turbovault-config.md`.
- For binary upgrades and isolated upgrade testing, follow `references/wf-upgrading.md`.
- For runtime failures (parked spawns, `env` typing, missing session tools, `mcporter`), follow `references/troubleshooting.md`.

## 1. Config file schema (`config.yaml`)

TurboVault reads `--config <PATH>` (`TURBOVAULT_CONFIG`), or automatically falls back to `~/.turbovault/config.yaml` when it exists. Always pass an explicit `--config <PATH>` in client launch `args` so each profile is bound to one known file instead of sharing `~/.turbovault/config.yaml`.

```yaml
vaults:
  - name: main                     # fallback active_vault when no --vault, is_default, or cached selection (see §2)
    path: /abs/path/to/vault       # ~ and $VAR are expanded from config/--vault
    is_default: true               # optional since 4.2.0: selects the startup active vault; --vault overrides it
    write_backend: direct          # direct (default) or git
    reconcile_external_changes: true
    # optional per-vault overrides:
    # max_file_size: 10485760      # bytes (default 10 MiB)
    # allowed_extensions: [.md, .txt, .canvas, .base]
    # excluded_paths: [.trash]     # added to server defaults (.obsidian, .git, .DS_Store, node_modules); .turbovault is separately hard-protected
    # allowed_operations: all      # read | write | delete | move | all (string or list)
    # git:                         # only when write_backend: git
    #   branch: main               # optional guard: omit to use the checked-out branch
    #   merge_strategy: merge-commit   # merge-commit | fast-forward (fanout merges)
    #   include_ignored: true
    #   require_commit_message: false
    #   author: { name: "...", email: "..." }

tool_visibility:
  show_advanced_tools: true        # false hides 22 advanced tools from tools/list (still callable by name)
  # Optional hard block for Direct-only servers or when fanout is not authorized:
  # disabled: [fanout, list_orphan_fanouts]

security:
  # allowed_vault_roots: [~/Vaults]   # CLI/env: --allowed-vault-roots / TURBOVAULT_ALLOWED_VAULT_ROOTS
  allow_unauthenticated_network: false
```

Schema quirks verified against TurboVault 4.x source (`turbovault-core/src/config.rs`, `multi_vault.rs`, `cli.rs`):

- **`is_default` changed in 4.2.0:** On 4.0.x–4.1.0 it was a required boolean on every `vaults:` entry but did not control `active_vault`; the first registered vault did. Since 4.2.0 it is optional and selects the startup active vault: `--vault` first, then the entry marked `is_default: true`, then the registry's remembered active vault if still registered, then the first entry. Marking two vaults stops startup. Configured vaults (`--vault` or config file) take their configured settings on every start; only runtime-added vaults are saved in the registry.
- **Distinguish `list_vaults` fields:** Top-level `data.vaults[].is_default` reflects the **active vault pointer**, not the YAML key; the YAML value lives at `data.vaults[].config.is_default`.
- **Silent vs. loud unknown keys:** Unknown keys inside `vaults:` entries are silently ignored (legacy pre-4.0 keys like `enable_caching`, `cache_ttl`, `template_dirs`, `watch_for_changes` are dead/ignored; `watch_for_changes` deserializes only as a serde alias for `reconcile_external_changes`). Unknown keys under `security:` fail startup.
- **Profiles (`-p` / `--profile`):** `development` (debug), `production` (info — recommended baseline), `read-only` (warn, refuses all mutating tools), `high-performance` (warn), `minimal` (error, disables external-edit reconciliation), `multi-vault`, `collaboration`.

## 2. Startup order, project cache & search index

TurboVault stores both its per-project vault registry cache and per-vault search indexes under `$XDG_CACHE_HOME/turbovault/` (default `~/.cache/turbovault/`):

- **Project registry cache:** `$XDG_CACHE_HOME/turbovault/projects/<project-id>/` (`vaults.yaml` + metadata). The project ID is hashed from the nearest ancestor of the server's working directory containing `.git`, `.obsidian`, `Cargo.toml`, `package.json`, or `.project` — falling back to the working directory itself (`cache.rs`).
- **Search index:** `$XDG_CACHE_HOME/turbovault/search/<vault-hash>/` (set `TURBOVAULT_SEARCH_INDEX=memory` for in-memory only).
- **When the project cache is written:** On 4.2.0+, **only vaults added at runtime are saved** (plus the active pointer); configured vaults are re-read from `--vault` / `--config` on every start and are not persisted. On 4.0.x–4.1.x, `add_vault` or `set_active_vault` persisted *all* currently registered vaults, including YAML ones, which let cached settings mask the YAML.

Actual startup order (`crates/turbovault/src/cli.rs`):

1. **Cache recovery runs first:** Restores runtime-added vaults (re-checked against `allowed_vault_roots` and path confinement — paths under hidden home directories are silently skipped with a warning) and restores the cached active pointer.
2. **Configured vaults (`--vault` or `--config`) apply their configured settings on every start (4.2.0+):** A config-file or `--vault` entry is no longer skipped when the saved registry already holds the same name. Changed `path`, `allowed_operations`, `write_backend`, `excluded_paths`, and other settings take effect on the next start. On 4.0.x–4.1.x, a matching `(name, path)` could skip the YAML entry and keep stale cached settings — the old cache-beats-YAML trap.
3. **Active selection (4.2.0):** `--vault` wins, then `is_default: true`, then the cached active vault if still registered, then the first entry. On 4.0.x–4.1.x, the first registered vault became active when the cache had no pointer; `is_default` did not select it.

### Consequences & cache isolation

- **Verify applied per-vault settings via `data.vaults[].config` (or `list_vaults(name: "<vault>")`):** Seeing the expected `tools/list` count proves `tool_visibility` was read, **not** that every `vaults:` field took effect. Compare `config` fields against the YAML. On 4.0.x–4.1.x, a cached `(name, path)` could mask YAML edits — rename the project cache directory aside and re-verify. On 4.2.0+, configured vaults take their settings every start; only runtime-added vaults persist, so a stale runtime registration is removed with `remove_vault` or a cache reset instead.
- **Isolate `XDG_CACHE_HOME` per profile — even on single-profile hosts:** Set `XDG_CACHE_HOME` to a profile-local cache path string in the client's MCP `env`. This prevents runtime vault registrations and the active pointer from leaking across gateway, dashboard, CLI, and future profiles.
- **Isolate it per *client* on one host, not just per profile.** The project cache is keyed by the server's cwd, so two clients started from different directories never share `projects/` — but the **search index is keyed by the vault alone** (`search/<vault-hash>/`, carrying `.tantivy-writer.lock` / `.tantivy-meta.lock`). Two clients that both search the same vault (for example Hermes, a second CLI agent, or an `mcporter` bridge) contend for one Tantivy writer, and the cwd-based project id gives no protection. Give each client its own cache root — e.g. `~/.cache/<client-a>-turbovault` and `~/.cache/<client-b>-turbovault` — and mirror that `env` in every bridge config (`~/.mcporter/mcporter.json`); a bridge left on the default reintroduces the collision. Sharing one `--config` across those clients stays correct: 4.2.0+ re-reads configured vaults on every start, so only the cache needs separating. In Hermes the value goes in via `hermes config set mcp_servers.turbovault.env.XDG_CACHE_HOME <path>` — file tools refuse to write `config.yaml`, and the setting only reaches a running session after the MCP binding restarts.
- **A missing vault folder stops startup.** `4.2.0` no longer creates a mistyped `--vault` or config path; create the folder first, or use `add_vault(create: true)` for a new or empty folder.
- **Prove isolation from startup logs (log strings verified on 4.2.1):** A clean isolated startup logs `MCP Server created (vault-agnostic mode)`, then `Vault registry for project <id> at <cache-root>/turbovault/projects/<id>`, then one `Registering configured vault '<name>' at <path> with write_backend=<backend>` per YAML entry, and finally `Active vault: '<name>', because it is the configured startup vault`. Read the `Vault registry … at` path first — it names the cache root actually in use, which is the one thing `tools/list` cannot show. Any `Restored vault from cache` line indicates a runtime registration from that profile's own cache; investigate before assuming a leak.

## 3. Registering existing vaults & Obsidian discovery

When adding an existing vault at runtime:

1. Inspect `list_vaults` (`data.vaults` and `data.active_vault`).
2. Call `add_vault(name, path)` (`create: false` default). Runtime paths expand `~` only (not `$VAR`). Registration is confined — filesystem roots, home directories, hidden/app-data directories under home, and system directories are refused; `security.allowed_vault_roots` / `--allowed-vault-roots` narrows it further (and is required on network transports). Since 4.2.0, `add_vault` also refuses a folder that overlaps a registered vault by real path, a protected folder (`.git`, `.obsidian`, `.turbovault`, `node_modules`), or a folder inside a vault that has a `.turbovault.yaml`; `create: true` requires a new or empty folder.
3. Registration does **not** switch `active_vault` (unless it is the very first vault). Prefer passing `vault: "<name>"` on scoped calls; call `set_active_vault(name)` only when a global pointer switch is intentional (remembering it persists the project cache).
4. Verify with `get_vault_context(vault: "<name>")` — confirm name, registered path, and ready state.

If the user has not supplied a vault path, local Obsidian registrations live in `obsidian.json`:

- macOS: `~/Library/Application Support/obsidian/obsidian.json`
- Linux: `~/.config/obsidian/obsidian.json` (Flatpak: `~/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json`)
- Windows: `%APPDATA%\obsidian\obsidian.json`

Register only the vaults needed for the task; ask if none are discoverable.

## 4. Write backend & tool visibility policy

- **Default backend is `direct`.** Atomic temp-file renames with `expected_hash` guards and `.turbovault/audit/` snapshots. Works alongside Obsidian Sync, iCloud, Dropbox, or Syncthing.
- **Git backend (`write_backend: git`) is opt-in per vault:** Requires an initialized Git repo (`git init`) and makes every write/batch one commit. Staged changes refuse every write. On 4.2.0+, a write whose `expected_hash` matches the file as it is now first commits the person's uncommitted edit to that one note (`Outside edit to <path>`) and then lands on top; set `git.commit_outside_edits: false` to keep 4.1's refusal of any uncommitted change. Since 4.2.0, `audit_log`, `rollback_preview`, `rollback_note`, and `diff_notes(operation_id)` work against the branch's commits. Enable it **only** with explicit user authorization for that named vault, after confirming no competing sync layer writes to the same directory and after testing on a copy.
- **Branching and isolation:** Without `git.branch`, commits follow the checked-out branch (current HEAD). Set `git.branch` only as a guard for a canonical branch; writes are refused while any other branch is checked out. Branch-per-task work therefore omits `git.branch` and merges through ordinary Git. Use `fanout` when long-running or parallel agents need isolated worktrees; `git.merge_strategy` controls how a fanout merges back.
- **Tool visibility (`tool_visibility`):**
  - `show_advanced_tools: false` (server default) hides 22 advanced tools from `tools/list`, **but leaves them callable by name** — hiding is not access control.
  - Use `disabled` (or `--disabled-tools` / `allowed`) to enforce real blocks. On Direct-only servers, keep `fanout` and `list_orphan_fanouts` disabled. On Git-capable servers, enable them only when isolated-worktree workflows are explicitly authorized; the Git backend itself does not require them.

## 5. Vault knowledge-base policy (`.turbovault.yaml`)

This is a **per-vault policy file at the vault root**, not the server `--config` YAML. It is owner-created: TurboVault protects it like `.turbovault/`, and an agent must not create or edit it without the owner's explicit instruction.

```yaml
immutable:
  - sources/raw
  - raw
conventions: AGENTS.md
```

- `immutable` lists folders where files may be added but never changed, moved, or deleted, on both backends and through symlinks.
- `conventions` names the note that tells agents how the vault is organized (default `AGENTS.md`, then `CLAUDE.md`). Once `.turbovault.yaml` exists, `get_vault_context` returns that note and the immutable folders, and agents cannot write, move, or delete the conventions note. Without `.turbovault.yaml`, `AGENTS.md` is not served as the conventions note.
- `get_vault_context` reports `rules_error` when the policy cannot be used. A folder inside a policy-governed vault cannot be registered as its own vault.
- The 4.2.0 MCP prompts `start_knowledge_base`, `ingest_source`, `ask_vault`, and `lint_vault` build on this policy; they are prompts, not tools, and do not replace project-specific workflows.
