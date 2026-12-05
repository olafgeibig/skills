# Upstream provenance

Fork of the official Hermes optional skill `autonomous-ai-agents/antigravity-cli` → `antigravity-cli-use`,
adopted 2026-12-03. Upstream is MIT licensed (the license notice stays in the upstream repository);
attribution is kept in the frontmatter (`metadata.attribution`).

The package name differs from upstream on purpose: the library's tool-operation convention is
`<tool>-use` (cf. `turbovault-use`), so a sync reads the upstream path below and writes into
`skills/antigravity-cli-use/`.

- Upstream repo: https://github.com/NousResearch/hermes-agent
- Upstream path: `optional-skills/autonomous-ai-agents/antigravity-cli`
- Base commit (last synced): `c25002c03cbe66f4aabde39c1118e640c0847089`
- Base state date: 2026-12-03
- Upstream content version at base: `0.2.0`
- Last upstream commit touching the package: `fa2069124f1efa983a7812c50b2ed4a8da7ea510` (2026-12-02)
- Adopted from the hub install `official/autonomous-ai-agents/antigravity-cli`,
  bundle hash `sha256:7c5c9609254e7d2f` — its `SKILL.md` is byte-identical to upstream at the base
  commit, so the base is the true starting point of the fork.

## Reference checkout (read-only, never mounted)

    ~/work/agent-skills/adopted/hermes-agent-skills    # blobless sparse checkout

Sparse cone contains only `optional-skills/autonomous-ai-agents/antigravity-cli`. This directory
must never be added to `skills.external_dirs`: this repository holds the only Hermes-visible copy of
the skill. The reference is never edited; a dirty `git status` there means the diff below cannot be
trusted.

Do not use `~/.hermes/hermes-agent` as the reference: it is the runtime install managed by
`hermes update`, so its revision moves for reasons unrelated to this skill.

## Sync procedure

```bash
R=~/work/agent-skills/adopted/hermes-agent-skills
git -C "$R" status --short          # must be empty
git -C "$R" pull --ff-only          # new upstream state, files materialised (sparse stays sparse)
git -C "$R" log  --oneline c25002c03cbe66f4aabde39c1118e640c0847089..HEAD -- optional-skills/autonomous-ai-agents/antigravity-cli   # empty = nothing to do
git -C "$R" diff --stat c25002c03cbe66f4aabde39c1118e640c0847089..HEAD -- optional-skills/autonomous-ai-agents/antigravity-cli      # the report
```

Integrate per file class, then replace the base commit above with `git -C "$R" rev-parse HEAD`.
An upstream version bump (`0.2.0` → higher) means the CLI moved: re-verify the version-specific
claims in `SKILL.md` (`--print-timeout` default, `--output-format`, `--json-schema` coupling,
the effort-suffix model rule) against a real `agy --version` before shipping the sync.

Never `git pull` or `git merge` the upstream repository into this one; upstream is reached only
through the separate reference checkout.

## File classes

- **verbatim** — unchanged from upstream. An upstream change may be copied over directly.
- **rewritten** — Hermes execution layer. Read the upstream diff and port only what is not
  provider- or version-specific.
- **own** — no upstream counterpart; upstream sync never touches it.

### verbatim at the base commit

| File | sha256 |
| --- | --- |
| `references/cli-docs.md` | `baba40a7357d75240880457df1a152db0023087167889358da437f187db1c3cd` |

### rewritten (never copy over)

- `SKILL.md` — upstream hash at base `d697957e832c0c17c807464d106a471b8be15f573049b1f008c700ff89506e4a`.
  The fork corrects two wrong upstream claims (`--output-format json` does exist; `--print-timeout`
  defaults to `0`, not `5m`), and adds the measured context-handover limits, the skills/MCP
  integration workaround, the dynamic two-step review, the expanded flag surface and the
  effort-suffix pitfall. Porting upstream diffs file-by-file is only safe for the verbatim file;
  for `SKILL.md` read the upstream diff and decide per hunk.

### own

- `scripts/setup-agy.sh` — wires `agy` to the canonical personal skills directory
  (plugin + symlink) and registers the TurboVault MCP server only.
  Machine-neutral via required `--skills-dir` and `--turbovault-bin` flags
  (plus optional `--turbovault-config`, `--turbovault-profile`, `--cache-dir`).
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
- `UPSTREAM.md` — this file.
