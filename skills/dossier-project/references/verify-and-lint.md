# Dossier Workflow Lint (TurboVault-Native)

Use this reference to verify a dossier-project's workflow layer: `cases/`, `dossiers/`, Case ↔ Child links, `sources/communication/` Case link-on-ingest, Case ↔ Dossier symmetry, the backlog boundary, and the checkbox sweep.

**Not in this file:** the Core Wiki Lint for `inbox/`, `sources/` (including `sources/communication/` schema and zero `case_id:`), `knowledge/`, and `Knowledge <X>.base`, the HeadingRef and basename checks, and the Tier-1/Tier-2 grounding protocol. Those belong to `project-wiki`'s `verify-and-lint.md`. Run both and report them separately.

## 0. Rules for every query

1. **Scope:** `WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND path NOT LIKE '<wiki_root_prefix>backlog/%'`, where `<wiki_root_prefix>` is the vault-relative project root: empty at a `standalone` or `embedded` vault root, `projects/<x>/` for a legacy shared vault. Check W5 is the exception, because it reads `backlog/decisions/`.
2. **Flat single-table SQL only.** Never write nested `NOT IN (SELECT … FROM files)` subqueries; GlueSQL times out on medium vaults. Fetch small flat sets and compare them in context.
3. **COALESCE for optional columns:** `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0`. In GlueSQL, `TRUE OR NULL` collapses to falsy.
4. **Link graph in bulk:** `SELECT source, target, link_type, is_valid FROM links WHERE source LIKE '<wiki_root_prefix>%' ORDER BY source, target`, paged with `LIMIT`/`OFFSET`. Use per-note `get_links` only when one note's chain is the question.

## 1. Checks

### W1 — YAML parse guard
```sql
SELECT path, type FROM files
WHERE (path LIKE '<wiki_root_prefix>cases/%'
    OR path LIKE '<wiki_root_prefix>dossiers/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND COALESCE(type, '') = ''
```
Expect 0 rows. A hit usually means an unquoted `: ` in a scalar, so TurboVault dropped the frontmatter.

### W2 — Folder ↔ `type:` ↔ filename, `sources IS NULL`
```sql
SELECT path, type, status, case_id, sources FROM files
WHERE (path LIKE '<wiki_root_prefix>cases/%'
    OR path LIKE '<wiki_root_prefix>dossiers/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
ORDER BY path
```
Expect the following, and **zero** rows where `sources IS NOT NULL`:
- `cases/*.md` root hubs → `type: case`, `<CASE-ID> <Title>.md`.
- `cases/activities/` → `analysis | research | extract | digest | note`, `<CASE-ID> <Type> <Title>.md` (Title Case `<Type>`: `Analysis`, `Research`, `Extract`, `Digest`, `Note`; legacy `<CASE-ID> YYYY-MM-DD <Title>.md` filenames remain tolerated).
- `cases/artifacts/` → `artifact`, `<CASE-ID> <Title>.md`, with no `Draft`, `Entwurf`, `WIP`, or `Final` tokens in the filename.
- `dossiers/` → `dossier`, `<Title>.md` with no ID prefix.

### W3 — Identifiers
```sql
SELECT path, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix>backlog/%'
  AND (dossier_id IS NOT NULL
    OR (path LIKE '<wiki_root_prefix>dossiers/%' AND case_id IS NOT NULL))
```
Expect 0 rows (`dossier_id:` is absent everywhere, `case_id:` is absent in `dossiers/`). Then:
- `COALESCE(case_id, '') = ''` on `cases/` → 0 rows.
- Duplicate `case_id` among `type = 'case'` hubs → 0 rows (`GROUP BY case_id HAVING COUNT(*) > 1`).

### W4 — Completeness, backlinks, communication links & N:M symmetry
For every hub from `SELECT path, case_id, status, dossiers FROM files WHERE path LIKE '<wiki_root_prefix>cases/%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND type = 'case'`:
- **Case → Child (outgoing):** Children = `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>cases/%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND case_id = '<ID>' AND type != 'case'`. Assert `children ⊆ get_links(case_path, direction="outgoing")`.
- **Child → Case (incoming):** Assert `children ⊆ get_links(case_path, direction="incoming")`. Inspect each missing child's `Case:` pointer under H1.
- **N:M Case ↔ Dossier:** `case_dossiers` (dossier wikilinks in `dossiers:`) must be non-empty, and must equal `in_dossiers` = incoming links from `<wiki_root_prefix>dossiers/`. Confirm each dossier lists the case under `## Cases` / `## Fälle` with a section-scoped `read_note(heading_equals=...)`. (Legacy unmigrated vaults may still use `topics:` until migrated.)
- **Communication link-on-ingest:** Query `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>sources/communication/%' AND path NOT LIKE '<wiki_root_prefix>archive/%'`. Whenever this returns ≥ 1 row (else `not applicable`), assert via `links` / `get_links(path, direction="incoming")` that each note has ≥ 1 active incoming link with `source LIKE '<wiki_root_prefix>cases/%'` OR `source = '<wiki_root_prefix><entry_hub>.md'` (default `INDEX.md`).

Report the outgoing check, the incoming check, the N:M check, and the communication link check as separate results.

### W5 — Enums, gates, cascades & Check 2b

- **Enums:**
  - Case: `draft | open | active | blocked | closed | rejected`.
  - Activity: `current | superseded`.
  - Artifact: `draft | reviewed | final | superseded`.
  - Dossier: `active | archived`.

  Query each `type` for `COALESCE(status, '')` outside its enum. Expect 0 rows.
- **Gates:** `COALESCE(status, '') = 'reviewed' AND COALESCE(reviewed_on, '') = ''` → 0 rows. `COALESCE(status, '') = 'superseded' AND COALESCE(superseded_by, '') = ''` on activities and artifacts → 0 rows. `case_kind IS NOT NULL` → 0 rows.
- **Blocked cases:** `SELECT path FROM files WHERE … AND type = 'case' AND status = 'blocked'`. Confirm `## Status` / `## Stand` names the blocker.
- **Check 2b — `backlog/decisions/` & empirical `cases/activities/` supersession:**
  ```sql
  SELECT path, status FROM files
  WHERE path LIKE '<wiki_root_prefix>backlog/decisions/%'
    AND LOWER(COALESCE(status, '')) IN ('superseded', 'rejected', 'deprecated')
  ```
  ```sql
  SELECT path, status, superseded_by FROM files
  WHERE path LIKE '<wiki_root_prefix>cases/activities/%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND LOWER(COALESCE(status, '')) = 'superseded'
  ```
  Hand each hit path from either query directly to `project-wiki`'s Check 7 / External Supersession Hook, which resolves incoming wiki links and applies its dependent-note flags. This skill runs detection on excluded subpaths; `project-wiki` owns all state updates inside `knowledge/`.

### W6 — Checkbox sweep, Base views & backlog boundary
1. Run `query_tasks(path="<wiki_root_prefix>")` (omit `path` at a vault root) and page through all results. Every returned task path must sit under `<wiki_root_prefix>backlog/`. Any hit elsewhere is a **failure**, except a legacy exception (below).
2. Confirm that the Obsidian Tasks Global Query includes `path does not include /backlog/`. This is a configuration check, reported as **not run** unless verified.
3. Verify `query_base` evaluates `Tasks <X>.base` (DE: `Aufgaben <X>.base`) and `Cases <X>.base` cleanly, and confirm `Chronologie <X>.md` holds no tasks. If the project opted into the deprecated `Tasks <X>.md` / `Aufgaben <X>.md` digest, confirm it has zero `- [ ]`.

### W7 — Archive boundary for the workflow layer
- `closed` and `rejected` cases are **not** under `archive/`: `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>archive/%' AND type = 'case'` → 0 rows.
- Every `status: archived` dossier with closed or rejected case links remains in `dossiers/`.
- Non-archival of `sources/` (including `sources/communication/`) and archive isolation for the rest of the project (zero active inbound links into `archive/`) are enforced by `project-wiki` Hard Rule 5 and Core Check 10.

### W8 — Graph (workflow subset)
Page through `graph_report(kind="broken_links")` and keep the rows whose source sits in `cases/`, `dossiers/`, or `Tasks`/`Chronologie`. The full report (including `sources/`) belongs to `project-wiki` Core Check 12.

### W9 — Constraint check (`mode: constraints`, on demand)
Verifies a case's numbered `## Goal & Acceptance Criteria` item by item. Default: a Tier-1 table in chat (`Item | Verdict | Evidence`). Tier-2 verifier subagent only when the user asks for it. Verdicts are strictly `true`, `false`, or `null`, and `null` is never turned into `false` by absence of search hits. Persist the result as a compact `## Verification` table directly after `## Goal & Acceptance Criteria` in the case hub, only if asked.

## 2. Grounding delegation

Tier-2 grounding for `cases/artifacts/` before `draft → reviewed` or dispatch, and for decision-bearing `cases/activities/`, is run per `project-wiki`'s `verify-and-lint.md`. Do not restate its protocol here.

## 3. Legacy exceptions

For a `v3.0.x` project without `project-wiki` under `Mandatory skills` (see `references/init-project.md` §1), in-vault `- [ ]` tasks in `cases/`, the `Aufgaben <X>.md` task hub, the absence of `backlog/`, and legacy source/knowledge layouts covered by `project-wiki`'s Legacy Guard pass-through are **known legacy exceptions** across both Host and Core Wiki Lint — reported as `not applicable (legacy v3.0.x guard)` / `known legacy exceptions`, never as `failed`, until an approved migration to the current standalone/embedded + `project-wiki` baseline runs. W1, W2, W3, W4, W7, and W8 still apply. In W5 the enum, gate, and blocked-case checks still apply, but Check 2b `backlog/decisions/` scanning is not applicable without `backlog/` (`cases/activities/` supersession checks still apply). W6 (checkbox sweep & backlog boundary) and W9 (on demand) are suspended.

## 4. Completion reporting

Report each check as **passed**, **failed**, **not run**, or **not applicable**, with the exact scope tested. A partial predicate is not the full lint cycle. For checkbox sweeps, say "zero checkboxes outside `backlog/`", not "zero in the project", and count only after the paged results are filtered. Keep schema integrity separate from grounding and from human approval. Treat an unverified Obsidian Tasks configuration as an outstanding check, not as a pass.
