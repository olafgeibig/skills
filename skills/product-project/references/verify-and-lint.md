# Product Workflow Lint & Verification

This file covers the **Product Workflow Lint**: Case, Domain, artifact, communication link-on-ingest, and backlog checks owned by `product-project`. Core Wiki Lint, Tier-1 and Tier-2 grounding (`mode: grounding`), and Checks 12–14 belong to `project-wiki/references/verify-and-lint.md`. Run that file first; this one only adds the product-specific checks.

## 1. Modes & Triggers

- **Grounding** (`project-wiki`): Tier-2 before any artifact `draft → reviewed` and before external dispatch.
- **Constraints** (`mode: constraints`, this file §5): checks the numbered Acceptance Criteria of one Case. On demand, or when `AGENTS.md` requires it (for example at Case close).
- **Product Workflow Lint** (this file §3): deterministic. Run after structural changes and before a Case closes.

## 2. SQL Rules

- Scope standard queries with `WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND path NOT LIKE '<wiki_root_prefix>backlog/%'`, where `<wiki_root_prefix>` is empty at a `standalone` or `embedded` vault root (`projects/<x>/` only in legacy shared vaults). Check P10 is the one exception: it reads `backlog/decisions/`.
- Flat single-table SQL only. Never nest `NOT IN (SELECT … FROM files)`. Fetch small flat sets and compare them in context.
- Wrap optional columns in `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0`. Do not use bare `OR <col> > 0` or `IS NULL OR = ''`.
- For link checks, use the `links` table in one paged query (`SELECT source, target, link_type, is_valid FROM links WHERE source LIKE '<wiki_root_prefix>%' ORDER BY source, target`, paged with `LIMIT`/`OFFSET`). Compare `target` against note basenames after stripping any `#heading`. Keep per-note `get_links` for a single chain.
- Paginated `graph_report` results are vault-wide. Consume every page before filtering to `<wiki_root_prefix>`. An empty project slice on one page proves nothing.

## 3. Product Workflow Lint (deterministic)

Run only the sections that match the enabled modules. `domains/` checks are skipped when disabled.

**P1 — Strict YAML guard (parse failures).** Any active note under `cases/` or `domains/` (if enabled) with a missing type is a parse failure, usually an unquoted `: ` in a scalar. Expect zero rows.

```sql
SELECT path, type FROM files
WHERE (path LIKE '<wiki_root_prefix>cases/%'
       OR path LIKE '<wiki_root_prefix>domains/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND COALESCE(type, '') = ''
```

**P2 — Folder ↔ `type:` matrix, `sources IS NULL`, filenames.** One inventory query, then compare in context:

```sql
SELECT path, type, status, case_id, sources FROM files
WHERE (path LIKE '<wiki_root_prefix>cases/%'
       OR path LIKE '<wiki_root_prefix>domains/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
ORDER BY path
```

- `cases/<CASE-ID> <Title>.md` → `type: case`. `cases/activities/` → `analysis | research | extract | digest | note`. `cases/artifacts/` → `artifact`. `domains/` → `domain`.
- `sources IS NULL` for every row (`sources:` arrays are forbidden).
- Filenames: no `Draft`, `Entwurf`, `WIP`, or `Final` in `cases/artifacts/`. `cases/activities/` files match `<CASE-ID> <Type> <Title>.md` (Title Case `<Type>`: `Analysis`, `Research`, `Extract`, `Note`); legacy `<CASE-ID> YYYY-MM-DD <Title>.md` filenames remain tolerated.

**P3 — Domain/workflow identifier isolation.** The wiki-side rule (no `case_id`/`dossier_id` in `sources/` — including `sources/communication/` — and `knowledge/`) belongs to `project-wiki` Core Check 3 and is not repeated here. This check covers only the workflow layer:

```sql
SELECT path, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix>backlog/%'
  AND (dossier_id IS NOT NULL
       OR (path LIKE '<wiki_root_prefix>domains/%' AND case_id IS NOT NULL))
```

Expect zero rows. In `cases/`, `COALESCE(case_id, '') = ''` is a defect. `case_id` must be unique on `type = 'case'` hubs (`GROUP BY case_id HAVING COUNT(*) > 1` with `AND type = 'case'`).

**P4 — Case hub integrity, status enum & communication link-on-ingest.** Load every case hub:

```sql
SELECT path, case_id, status, domains FROM files
WHERE path LIKE '<wiki_root_prefix>cases/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND type = 'case'
ORDER BY case_id
```

- `status` ∈ `draft | open | active | blocked | closed | rejected`. `case_kind` must be absent.
- **Case → Child** (`outgoing`): for each Case, the child set `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>cases/%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND case_id = '<ID>' AND type != 'case'` must be a subset of `get_links(case_path, direction="outgoing")`.
- **Child → Case** (`incoming`): each child's `Case:` link under H1 must link the Case; verify it through the bulk `links` rows or `get_links(child, direction="outgoing")` pointing to the Case. Report P4a (outgoing) and P4b (incoming) as separate results.
- **Communication link-on-ingest:** query `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>sources/communication/%' AND path NOT LIKE '<wiki_root_prefix>archive/%'`. Whenever this returns ≥ 1 row (else `not applicable`), assert via `links` / `get_links(path, direction="incoming")` that each note has ≥ 1 active incoming link with `source LIKE '<wiki_root_prefix>cases/%'` OR `source = '<wiki_root_prefix><entry_hub>.md'` (default `INDEX.md`).
- `blocked` Cases name the blocker and its date in the latest Log entry.

**P5 — Artifact → Domain backlinks (when `domains` is enabled).** For each active artifact in `cases/artifacts/` (status not `superseded`), `domains:` must include every Domain link present in its parent Case's `domains:`. Cases without Domains pass automatically. CON, EVA, and SPEC files also carry the `Case: … · Domain: …` line directly under H1; confirm it with a small `read_note` per file.

**P6 — Case ↔ Domain N:M symmetry (when `domains` is enabled).** For each Case, the Domain wikilinks in `domains:` must equal the set of Domains whose `## Cases` section lists it (`read_note` with `heading_equals` on `Cases`, then the case must sit under exactly one of `### Active`, `### Draft`, `### Closed`). `get_links` alone is not enough: a Case cited in Domain prose passes the link check while the section stays incomplete. (Legacy unmigrated vaults still using `dossiers/` and `topics:` report as known legacy until migrated.)

**P7 — Gates, enums & retired keys.** One query, then compare in context:

```sql
SELECT path, type, status, reviewed_on, superseded_by FROM files
WHERE path LIKE '<wiki_root_prefix>cases/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND ((COALESCE(status, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
    OR (COALESCE(status, '') = 'superseded' AND COALESCE(superseded_by, '') = ''))
```

- Enums: `artifact` ∈ `draft | reviewed | final | superseded`; `extract/research/analysis/note` ∈ `current | superseded`; `domain` ∈ `active | archived`.
- Retired product-chain keys (`requirement`, `concept`, `evaluation`, `implementation_status`, `ticket`, `origin`, `case_kind`) must be absent from migrated notes. The P2 inventory columns do not include them; check them with their own flat query:

  ```sql
  SELECT path FROM files
  WHERE path LIKE '<wiki_root_prefix>%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND path NOT LIKE '<wiki_root_prefix>backlog/%'
    AND (requirement IS NOT NULL OR concept IS NOT NULL OR evaluation IS NOT NULL
      OR implementation_status IS NOT NULL OR ticket IS NOT NULL
      OR origin IS NOT NULL OR case_kind IS NOT NULL)
  ```

  Expect zero rows. `IS NOT NULL` works on a column no note declares (verified against GlueSQL), so this query needs no schema guard.

**P8 — Zero checkboxes outside `backlog/` & Base views.** Run `query_tasks(path="<wiki_root_prefix>")` (omit `path` at a vault root) and assert that no returned task path sits outside `<wiki_root_prefix>backlog/%`. Verify `query_base` evaluates `Tasks <X>.base` and `Cases <X>.base` cleanly. If the project opted into the deprecated `Tasks <X>.md` digest, confirm it has zero `- [ ]` and `- [x]`. Confirm the Obsidian Tasks Global Query contains `path does not include /backlog/`. Hits inside immutable `sources/` are reported but not edited.

**P9 — Backlog integrity (CLI).** From the project root (`<vault_root>/<wiki_root_prefix>`), read the JSON task list through the Backlog CLI (`backlog-use`) and check every non-archived ticket:

- `type` ∈ `feature | enhancement | chore | bug | task`; a missing type is a defect.
- At most one `step:*` label. A ticket in `Review` carries exactly one (`fact-review` task tickets are exempt from `step:*` requirements and do not route through the `Review` column).
- `feature` and `enhancement` tickets have a governing artifact in the Documentation field that exists, and their description links the Case.
- Active Cases map `1 Case = 1 Milestone` (`<CASE-ID> <Title>`, archived when the Case closes). `chore`, `bug`, and `task` tickets carry no Case and no milestone. When `domains` is enabled, Domain filtering uses 1 registered Backlog label per Domain.
- Modified-file entries are project-relative paths inside the project root (for example `cases/artifacts/...md` or `domains/...md`) and exist. No absolute, `~`, or `..` paths.
- Documentation and References entries resolve: vault notes as `[[Wikilinks]]`, file paths only for targets outside the vault.
- Every `Done` ticket has checked acceptance criteria; a final summary is optional.
- Archived milestones belong to closed/rejected Cases whose tickets are all `Done` (via `backlog milestone archive`, preserving `milestone: m-N` on completed tasks).

**P10 — Check 2b: `backlog/decisions/` & empirical `cases/activities/` supersession.** This is the one check that reads `backlog/decisions/` alongside `cases/activities/`:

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

Hand each returned hit path directly to Check 7 / the External Supersession Hook in `project-wiki/references/verify-and-lint.md`, which resolves incoming wiki links and applies its dependent-note flags. This skill runs detection on excluded subpaths; `project-wiki` owns all state updates inside `knowledge/`. Optionally cross-check decisions through the Backlog CLI (`backlog-use`).

**P11 — Domain archive & closed-Case safety (Rule 10).**
- A `status: archived` Domain with zero incoming links may move to `archive/`. An archived Domain with incoming links from any Case stays in `domains/`.
- Any item under `archive/` whose `type` is `case` or whose `status` is `closed` or `rejected` is a defect. Closed and rejected Cases never move to `archive/`. Non-archival of `sources/` (including `sources/communication/`) is enforced by `project-wiki` Hard Rule 5 and Core Check 10.

**P12 — Graph & anchors.** Consume all pages of `graph_report(kind="broken_links")` and filter to `<wiki_root_prefix>`. Expect zero broken links from touched notes. `graph_report(kind="isolated_clusters")` is advisory (and `.base`-navigated folders `sources/` and `knowledge/masterdata/` are not orphans). Archive isolation for active notes (zero links into `archive/`) is checked by `project-wiki`.

## 4. Completion Reporting

Report three distinct results, never merged:

1. **Structural checks performed** (P1–P12, with the rows returned).
2. **Grounding status** (`project-wiki` Tier-2 results, per note).
3. **Human approval status** (`reviewed` and `reviewed_on:` as recorded, per note).

A passing lint proves structure only. It does not prove the claims are grounded, and it does not prove a draft was approved.

## 5. Constraint Satisfaction (`mode: constraints`)

On demand, or when `AGENTS.md` requires it, verify one Case against its numbered `## Acceptance Criteria`:

- Read the Case hub and every linked artifact and ticket once.
- For each criterion, report `true`, `false`, or `null` with a citation. `null` stays `null` when evidence is missing; never coerce it to `false`.
- Render the result as a Verification table in the Case (only when the project asks for it). Otherwise report it in the reply only.
- A criterion met by an unapproved draft is reported as met-but-unapproved, not as accepted.
