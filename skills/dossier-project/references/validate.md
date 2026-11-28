# Validate (`check.py` & TurboVault SQL)

Deterministic offline checks (`scripts/check.py`) paired with live TurboVault SQL and graph checks. Nothing auto-rewrites notes — both Case `## Log` and Dossier `## Fälle` are hand-maintained and completeness-checked.

## When to Load

- After creating, moving, reclassifying, closing, or archiving a note
- Before a release, handover, or migration milestone
- When a case or dossier looks out of sync

## The Three Verification Layers

| Layer | Question | Tool |
|---|---|---|
| **Links** | Does every wikilink resolve across the vault? | TurboVault `graph_report(kind="broken_links")` + raw-text sweep after renames/moves |
| **Shape & cohesion** | Valid folder/type/status/class, `case_id` & prefixes, review/superseded gates, export-ready `artifacts/`, Case `## Log` & Dossier `## Fälle` completeness, `archive/` isolation, unique basenames | `python3 scripts/check.py --report <vault>/projects/<x>` |
| **Attention items** | `blocked` cases, `fact` notes awaiting review (`draft`/`stale`/`disputed`), orphans, task hub scope, `case_prefix` in `AGENTS.md` | `python3 scripts/check.py --audit <vault>/projects/<x>` |

## Running `check.py`

```bash
python3 scripts/check.py --report <vault>/projects/<x>
python3 scripts/check.py --audit  <vault>/projects/<x>
```

`check.py` is strictly read-only and uses only Python's standard library.

### What `--report` fails on (exit 1)

- Note in `inbox/` carrying frontmatter, or note outside `inbox/` missing `type:` / using an unknown `type:` / sitting in a folder that does not allow its `type:`.
- Missing required headings:
  - `case`: `## Stand`, `## Kontext & Grundlagen`, `## Log`, `## Ziel & Abschlusskriterien`, `## Aufgaben`
  - `dossier`: `## Fälle`, `## Grundlagenwissen`, `## Dokumente`
  - `fact`, `extract`: `## Kurzfassung`, `## Fakten`
  - `research`: `## Kurzfassung`, `## Befunde`
  - `analysis`: `## Kurzfassung`, `## Analyse`, `## Ergebnis`
- Invalid `status:` for the note's `type:`.
- Missing `reviewed_on:` when `status: reviewed` (on `fact`).
- `masterdata` missing valid `class:` (`contact | asset | schedule`).
- Checkboxes (`- [ ]`, etc.) in `masterdata`, `dossier`, or inside a case's `## Ziel & Abschlusskriterien`; or `## Aufgaben` / `## Verlauf` / `## Erledigt` in `masterdata` or `dossier`.
- `dossier_id` & `case_id` filename/relation rules:
  - `dossiers/`: unique scalar `dossier_id` matching `<PREFIX>-D<NN>` (readable filename without ID prefix).
  - `cases/`: unique scalar `case_id` matching `<PREFIX>-<NNN>`, filename starts with `<case_id> `, scalar `dossier_id:` required and resolves to an existing dossier.
  - `activities/raw/`: scalar `case_id` required, date prefix (`YYYY-MM-DD` or `YYYYMMDD`) required, filename must **not** start with `<case_id>`.
  - `activities/`: scalar `case_id` required, filename starts with `<case_id> ` followed by a date prefix.
  - `artifacts/`: scalar `case_id` required, filename starts with `<case_id> `, body contains no `[[...]]` wikilinks, H1 does not contain `<case_id>`.
  - `knowledge/*`: must **not** carry `case_id`; `knowledge/raw/` requires a date prefix.
- Cohesion & completeness:
  - Every active note with `case_id = X` (in `activities/`, `activities/raw/`, `artifacts/`) has an existing case `X` and is linked from that case's body.
  - Every active `case` with `dossier_id = D` is linked from dossier `D`'s `## Fälle` section.
- Evidence footer (`Quellen:`): required and non-empty on `fact`, `extract` (in `knowledge/distilled/`), and `knowledge/distilled/` `analysis` (no `sources:` array in frontmatter on `fact`/`distilled/`).
- `archive/` isolation: every note inside `archive/` carries tag `archived`, and zero active notes outside `archive/` wikilink into `archive/`.
- Vault-wide duplicate basename (case-insensitive NFC).

### What `--audit` surfaces (always exits 0)

- `case` with `status: blocked` → confirm `## Stand` names the blocker.
- `fact` with `status: draft` or `disputed` → needs user review or resolution.
- Active non-raw notes with zero incoming links inside the project.
- Missing, duplicate, or mis-scoped root task hub (`Aufgaben <X>.md` must scope its `tasks` block to `^projects/<x>/cases/`).
- Missing `case_prefix:` declaration in `projects/<x>/AGENTS.md`.
- Empty project (no dossier-project notes yet).

## Complementary TurboVault SQL Queries

Use `mcp__turbovault__query_frontmatter_sql` scoped to `WHERE path LIKE 'projects/<x>/%'`:

- **Next sequential `case_id`:**
  ```sql
  SELECT case_id, path FROM files WHERE path LIKE 'projects/<x>/cases/%' ORDER BY case_id
  ```
- **All files for one case (completeness check):**
  ```sql
  SELECT path, type, status FROM files WHERE path LIKE 'projects/<x>/%' AND case_id = 'ERBDI-001' ORDER BY path
  ```
- **All cases of one dossier:**
  ```sql
  SELECT case_id, status, path FROM files WHERE path LIKE 'projects/<x>/cases/%' AND dossier_id = 'ERBDI-D01' ORDER BY case_id
  ```
- **Unreviewed or disputed KB facts:**
  ```sql
  SELECT path, status, as_of FROM files WHERE path LIKE 'projects/<x>/knowledge/kb/%' AND type = 'fact' AND status != 'reviewed'
  ```

## Pitfalls

- Treating a clean `--report` as vault-wide link health — always pair it with `graph_report(kind="broken_links")` after moves or renames.
- Adding a checkbox under `## Ziel & Abschlusskriterien` — use a numbered list (`1.`, `2.`, …) so the Obsidian Tasks plugin does not pick up criteria as open tasks.
