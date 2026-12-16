# Integration

`project-ledger` is a companion skill parallel to `project-wiki`. It declares no Containertyp and is bound per project in `AGENTS.md`.

## Project `AGENTS.md` (config only)

```markdown
### Mandatory skills
- `hermes-projects`
- `dossier-project`          # or product-project
- `project-wiki`
- `project-ledger` (`<version>`)
- `vault-ops`
- `turbovault-use`

## Regeln / Rules
- **Ledger (`project-ledger`):** {{Optional: Archiv-Projektkey/-Pfad (z. B. `archive/<project>/`), Pfadabweichungen; generische Ledger-Konventionen stehen im Skill, nicht hier.}}
```

Generic conventions (journal committed, `ledger.db` gitignored, writes only through the CLI, archive subfolder and filename rules, IDs, lint) live in this skill, not in any project `AGENTS.md`. Invoke the CLI through `scripts/ledger-run`, which resolves a Python ≥ 3.9 automatically (preferring the Hermes-bundled interpreter, then `python3`); use `LEDGER_PYTHON` only as an optional machine-specific override, never a hardcoded absolute path in `AGENTS.md`.

## Inbox and Layer-3 Custom Sinks

`inbox/` drops follow the `project-wiki` 3-layer Triage → Sinks contract. A money document is first triaged into `sources/documents/` (immutable source note, no `case_id`); the voucher is then recorded in the ledger and references that note:

```text
sources/documents/<slug>.md  ←  voucher.source_path + voucher.source_sha256 (SHA-256 of the note file)
archive/<project>/<slug>.pdf ←  the note's source: frontmatter + sha256 (PDF hash)
```

Bank exports are the exception: they have no Markdown source note; archive them directly under `archive/<project>/ledger/` and reference them from `statement.original_path` + `statement.original_sha256`.

## Links to Markdown documents

The ledger is not an Obsidian note graph; links are IDs and paths:

| From → to | Mechanism |
|---|---|
| `voucher` → source note | `source_path` (vault-relative) + `source_sha256` |
| `voucher` → case | optional `case_id` (e.g. `ERBDI-009`) |
| Markdown (Case, task, note) → ledger | voucher/statement/match ID as plain text or backtick |
| source note → ledger | none (raw notes stay immutable) |
| ledger → task | none |

Resolve a voucher through the CLI or SQL views (`v_voucher`, `v_match`, or `match propose --voucher`).

## Host skills

`dossier-project` and `product-project` list `project-ledger` as an optional companion and extend their Layer-3 Custom Sink sentence with ledger records; their `project-AGENTS.md` templates carry the config-only binding snippet above. Minor version bumps per `skill-builder`.

## Publishing and change records

New skill releases ship in the canonical skills repository with a change record `changes/YYYYMMDD-<slug>.md` carrying `ticket: <EKBT-ID>` and explicit version transitions (e.g. `project-ledger (none -> 1.0.0)`). Live-project rollouts remain separate tickets from the skill release.
