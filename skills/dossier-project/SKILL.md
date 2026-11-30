---
name: dossier-project
description: "Use when running a dossier-project: dossiers and cases."
version: "2.2.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  hermes:
    category: personal
    tags:
      - projects
      - knowledge-work
      - dossier
      - knowledge-base
      - cases
    related_skills:
      - hermes-projects
      - vault-ops
      - turbovault-use
---

# Dossier Project

A vault project kind for real-world affairs administered over years (care, health, contracts, estates, an authority's file, a house). It separates **Project Knowledge** (`knowledge/raw → distilled → kb` + `masterdata/`) from **Case Knowledge** (`cases/`, `activities/`, `artifacts/`), organized by **N:M Dossiers** (`dossiers/`), guarded by calibrated review gates, unified body `## Citations` / `## Quellen`, two-tier epistemic verification, and 100% TurboVault-native lint (plus standalone `scripts/eml_to_md.py` for `.eml` MIME conversion).

Project setup and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. **Projekttyp `dossier-project`, Containertyp `vault`** under `projects/<x>/`. Always read the project's `AGENTS.md` on entry (`case_prefix`, language, original storage root per machine, optional promotion/verification gates).

## When to Use

- Set up, adopt, assess version migration (`0.x`/`1.0.0` → `2.0.0`), or onboard Project Knowledge (`grill-me`)
- Triage `inbox/`, maintain `knowledge/masterdata/`, or compile `raw → distilled → kb` (`fact`)
- Maintain N:M `dossiers/` and open, log, promote mid-case, block, close, or reopen a `case` (`<CASE-ID>`)
- File `.eml`/letter correspondence (`scripts/eml_to_md.py`), draft letters, or verify authority channels
- Run Tier-1/Tier-2 epistemic verification, TurboVault-native lint, or archive retired items

Not for software/product delivery chains (`product-project`), standalone deliverable authoring (`authoring-project`), or multi-domain wikis (`vault-wiki`).

## Directory Structure

```text
projects/<x>/
├── +<X>.md                # type: moc — entry hub (Dossiers, Project Knowledge, Master Data, Cases)
├── AGENTS.md              # project manual (Projekttyp, Containertyp, case_prefix, language, gates)
├── conventions.md         # project-specific standing facts & deviations (optional)
├── Tasks <X>.md           # type: utility — single tasks query scoped strictly to ^projects/<x>/cases/ (DE: Aufgaben <X>.md)
├── Chronology <X>.md      # type: utility — project milestones (DE: Chronologie <X>.md)
├── Bookmarks <X>.md       # type: bookmarks — curated external links (optional)
├── inbox/                 # unclassified drops (no frontmatter)
├── knowledge/             # Project Knowledge — general, timeless (NO case_id, NO dossier_id, NO scope)
│   ├── raw/               # immutable baseline originals (YYYY-MM-DD <Title>.md)
│   ├── distilled/         # timeless extracts, research & analyses (only when needed)
│   ├── kb/                # atomic curated facts (type: fact) + KB Log <X>.md (type: utility)
│   └── masterdata/        # user-owned lookup data (type: masterdata; no status, zero checkboxes)
├── dossiers/              # N:M subject grouping hubs (<Title>.md; NO case_id, NO dossier_id, zero checkboxes)
├── cases/                 # Case Knowledge — one flat file per case (<CASE-ID> <Title>.md; ≥1 dossier in topics:)
├── activities/            # Case Knowledge — case-bound operational work (scalar case_id required)
│   ├── raw/               # immutable case originals (YYYY-MM-DD <Title>.md, NO <CASE-ID> prefix)
│   └── ...                # case extracts, research, analyses, oral notes (<CASE-ID> YYYY-MM-DD <Title>.md)
├── artifacts/             # Case Knowledge — deliverables (<CASE-ID> <Title>.md, clean H1, bottom ## Citations)
└── archive/               # retired items carrying tag `archived`; excluded from normal retrieval
```

## Folders, Types, and Status Matrix

All managed notes carry `description`, `type`, `updated`, `tags` (`project/<x>`), and `topics:`. **Strict YAML rule:** quote **every** YAML scalar containing `: ` (including `description:`, `source:`, `attachment:`). YAML schema keys and values (`type`, `status`, `class`) stay **English**; titles, headings, and prose follow `AGENTS.md`. Provenance lives in body `## Citations` / `## Quellen` (never frontmatter `sources:`); only `raw/` keeps scalar `source:`.

### Project Knowledge (`knowledge/` — NO `case_id`, NO `dossier_id`, NO `scope`; `topics: ["[[+<X>]]"]`)

| Folder | `type:` | Filename pattern | Additional properties | Allowed `status:` |
|---|---|---|---|---|
| `knowledge/raw/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` | `created`, scalar `source`, opt `sha256`, `document_type`, `attachment`, `messages`, `retrieved` | `raw`, `incomplete` |
| `knowledge/distilled/` | `extract`, `research`, `analysis` | `YYYY-MM-DD <Title>.md` *(or `<Title>.md`)* | `as_of`, opt `superseded_by` | `current`, `superseded` |
| `knowledge/kb/` | `fact` *(+ `KB Log <X>.md` as `utility`)* | `<Title>.md` | `as_of`, `reviewed_on`, opt `superseded_by`, opt integer `open_contradictions` | `draft`, `reviewed`, `stale`, `disputed`, `superseded` |
| `knowledge/masterdata/` | `masterdata` | `<Title>.md` | `class` (`contact` \| `asset` \| `schedule`) | *(omit `status:`)* |

### Dossiers (`dossiers/` — N:M subject grouping hubs; NO `case_id`, NO `dossier_id`; `topics: ["[[+<X>]]"]`)

| Folder | `type:` | Filename pattern | Additional properties | Allowed `status:` |
|---|---|---|---|---|
| `dossiers/` | `dossier` | `<Title>.md` *(no ID prefix)* | *(none — identified by `[[<Title>]]`)* | `active`, `archived` *(stays in `dossiers/` while closed cases link it)* |

### Case Knowledge (`cases/`, `activities/`, `artifacts/` — scalar `case_id` required; NO `dossier_id`)

| Folder | `type:` | Filename pattern | Additional properties | `topics:` | Allowed `status:` |
|---|---|---|---|---|---|
| `cases/` | `case` | `<CASE-ID> <Title>.md` | scalar `case_id` | `["[[<Dossier 1>]]", ...]` *(≥1 dossier)* | `draft`, `open`, `active`, `blocked`, `closed` |
| `activities/raw/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` *(NO `<CASE-ID>` prefix)* | scalar `case_id`, `created`, scalar `source`, opt `sha256`, `document_type`, `attachment`, `messages`, `retrieved` | `["[[<CASE-ID> <Case Title>]]"]` | `raw`, `incomplete` |
| `activities/` | `extract`, `research`, `analysis`, `note` | `<CASE-ID> YYYY-MM-DD <Title>.md` | scalar `case_id`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `current`, `superseded` |
| `artifacts/` | `artifact` | `<CASE-ID> <Title>.md` | scalar `case_id`, `reviewed_on`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `draft`, `reviewed`, `final`, `superseded` |

## Hard Rules

1. **Calibrated review gate:** Substantive agent edits to `fact` notes set `status: draft` and clear `reviewed_on:`; only explicit user approval sets `reviewed` + `reviewed_on:`. **Exception:** pure additive citation confirmation (appending to `## Citations`/`## Quellen` + bumping `as_of:`) or adding a non-substantive see-also link under `## Related`/`## Verwandte Fakten` with zero claim/body substance change preserves `reviewed` and `reviewed_on:`. `artifact` → `reviewed` requires Tier-2 grounding check + human check.
2. **Topic-first current-state body & conflict handling:** Cut `kb/fact` notes by topic/concept/rule/property (never 1:1 source summaries), cross-link related `kb/fact` and `masterdata/` notes horizontally, keep `fact` at current state only, and log every `kb/` change in `KB Log <X>.md`. Never silently overwrite a `reviewed` fact on contradiction — for non-anchored or core-thesis conflicts set `status: disputed` with the conflict callout; for scoped disputes on opt-in `### CLM-xx <Short Title>` anchors, add `### CTR-xx <Short Title>` under `## Contradictions` / `## Widersprüche` and increment integer `open_contradictions:` while preserving `reviewed` on unaffected claims. Surface all disputes to the user.
3. **Unified `## Citations` / `## Quellen` provenance:** List sources in body `## Citations` / `## Quellen` via `[[Wikilinks]]` (or `[Title](url)` for external URLs); never duplicate `sources:` arrays in frontmatter. Large/multi-section raw sources require section, page, timestamp, or short verbatim quote anchors.
4. **Primary-evidence verification:** Trace critical facts, document-existence claims, figures, dates, and statutory/legal citations back to `raw/` or the current primary text (e.g., `gesetze-im-internet` for German federal law); recompute numeric criticisms programmatically before sending — including criticisms inherited from earlier draft artifacts, which are unverified work product to re-derive from the source, never to reuse as findings. Run Tier-2 grounding checks before `draft → reviewed`. Never apply an Exhaustion Rule (`null` stays `null`, never `false`).
5. **Originals stay put & brake on note inflation:** Never edit `raw/` originals (only exception: extending a growing email thread from a complete newer `.eml` export) and never move `activities/raw/` on case close. Never add processing flags to raw frontmatter. Routine two-line emails earn a single bullet in `cases/<ID>.md` `## Log`, not a separate `activities/` note.
6. **Master data belong to the user:** Cite `knowledge/masterdata/` by `[[Wikilink]]`; never copy lookup values into prose or overwrite them unasked. Keep zero checkboxes and no history in `masterdata/`.
7. **Zero tasks outside `cases/` & hand-maintained hubs:** Dossiers, `knowledge/`, `activities/`, `artifacts/`, and `## Goal & Acceptance Criteria` (`## Ziel & Abschlusskriterien`) carry zero Markdown checkboxes (`- [ ]`); scope `Tasks`/`Aufgaben <X>.md` strictly to `^projects/<x>/cases/`. Never auto-overwrite Case `## Log` or Dossier `## Cases`/`## Fälle`; verify via flat SQL + `get_links`.
8. **Single identifier system & strict YAML:** `case_id:` is the sole identifier (strictly in the 4 Case Knowledge folders); Case ↔ Dossier is an N:M wikilink relation (`topics:` ↔ `## Cases`/`## Fälle`, zero `dossier_id:` anywhere). Quote **every** YAML scalar containing `: `.
9. **Closed cases & archived dossiers stay link-safe:** Never archive `closed` cases or `activities/raw/`. Keep `status: archived` dossiers inside `dossiers/` while closed cases link them (move to `archive/` only at 0 inbound links).
10. **Archive isolation:** Pass `exclude_paths: ["archive/"]` to TurboVault `search` AND `AND path NOT LIKE 'projects/<x>/archive/%'` in every active-note flat SQL query. Zero active notes may link into `archive/`.

## Workflows

| Task | Reference |
|---|---|
| Set up, adopt `flat`, assess version migration (`0.x`/`1.0.0` → `2.0.0`), or onboard Project Knowledge (`grill-me`) | `references/init-project.md` |
| Triage `inbox/`, ingest immutable `raw/`, distill `raw → distilled`, 4-way Delta-Compile into `kb/` | `references/ingest-and-compile.md` |
| Classify, route, and edit `knowledge/masterdata/` (`contact \| asset \| schedule`; authority → asset → service; assemble contact entries from vault + mailbox) | `references/masterdata.md` |
| Maintain `dossiers/` and `cases/`, log `activities/` & `artifacts/`, mid-case `Promote to KB`, close/reopen cases | `references/case-and-dossier-workflow.md` |
| File mail (`.eml` via `scripts/eml_to_md.py`, pasted text, mailbox), draft letters, verify authority channels | `references/correspondence.md` |
| Analyze a counterparty document (contract, amendment, notice, invoice) for defects and open points and produce a clarification list | `references/document-review.md` |
| Manage transition phase (`superseded`), archive retired notes, protect KB-cited raw files, verify isolation | `references/archive-and-revise.md` |
| Run Tier-1/Tier-2 epistemic verification, 12-check TurboVault-native Lint, Semantic Pass, and Retrieval Playbook | `references/verify-and-lint.md` |

Templates live in `assets/`. Read the matching template before creating a note. For `.eml` MIME conversion run `scripts/eml_to_md.py` (tested via `python3 scripts/test_eml_to_md.py`).

## Validation (TurboVault First)

Every active-note `query_frontmatter_sql` query MUST be **flat single-table SQL** (no nested `SELECT ... FROM files` subqueries), use **`COALESCE(<col>, '') = ''` / `COALESCE(<col>, 0) > 0`** for optional columns (GlueSQL collapses `TRUE OR NULL` to falsy), and scope to `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'` (full 13-check checklist in `references/verify-and-lint.md`):

- **Strict YAML & matrix:** Check `COALESCE(type, '') = ''` on non-inbox notes (catches unquoted `: ` YAML drops), `inbox/` zero frontmatter, folder↔`type:` (exempting `KB Log <X>.md` as `utility`), zero frontmatter `sources:`, and unconditional `dossier_id IS NULL`.
- **Identifiers & N:M completeness:** Verify `case_id` absence in `knowledge/`/`dossiers/`, `case_id` presence/uniqueness/prefixes across all 4 Case Knowledge folders, Child→Case (`type != 'case'` ⊆ `get_links(case, "outgoing")`), and N:M Case↔Dossier symmetry (`topics:` dossiers non-empty and `== incoming` dossiers) across all non-archived cases (`draft`, `open`, `active`, `blocked`, `closed`).
- **Gates, tasks & cascades:** Check `reviewed_on`, `superseded_by` via `COALESCE`, `status` & `masterdata.class` enums, `masterdata` `status IS NULL`, single-call `query_tasks(path="projects/<x>")` (all tasks under non-`draft` `cases/`), `superseded → stale` cascades, open epistemic queue (`OR COALESCE(open_contradictions, 0) > 0`) & `blocked` cases, MoC/Dossier KB indexing, horizontal `kb/fact` linkage, and unprocessed `raw/`.
- **Graph, anchors & archive:** Consume all pages of `graph_report(kind="broken_links")` & `graph_report(kind="isolated_clusters")`, verify `HeadingRef` anchor integrity & vault-wide basename clashes (Check 13), verify `archived` tag via flat SQL, and confirm zero active inbound links into `archive/`.

## Pitfalls

- Do not leave unquoted `: ` in YAML scalars (`description:`, `source:`, `attachment:`) — TurboVault's strict YAML parser silently drops the entire frontmatter block.
- Do not write nested `NOT IN (SELECT ... FROM files)` GlueSQL subqueries or bare `OR <optional_col> > 0` / `IS NULL OR = ''` predicates — use flat single-table SQL with `COALESCE(...)` (GlueSQL collapses `TRUE OR NULL` to falsy).
- Do not add `dossier_id:`, `scope:`, frontmatter `sources:`, or vault-lint/search Python scripts (`check.py`/`search.py`).
- Do not archive `closed` cases, `activities/raw/` originals, or `status: archived` dossiers still linked by closed cases.
- Do not pre-create empty class folders or put `- [ ]` checkboxes anywhere outside non-`draft` `cases/` `## Tasks` / `## Aufgaben`.
- Do not file agent-authored letters as `document` in `raw/` — they are deliverables (`artifact` in `artifacts/`), carrying no `source:`; only external originals and dispatch evidence belong in `raw/`.

## Verification

- Project `AGENTS.md` read (`Projekttyp: dossier-project`, `Containertyp: vault`, `case_prefix`, language, optional overrides).
- Project Knowledge (`knowledge/`) and Dossiers (`dossiers/`) carry no `case_id`; zero notes carry `dossier_id:`; all 4 Case Knowledge folders carry scalar `case_id:` and link symmetrically via `topics:` ↔ `## Cases`/`## Fälle`.
- Substantive agent edits to `fact` notes stay `status: draft` until approved; `KB Log <X>.md` logs changes and Tier-2 verification.
- TurboVault-native 12-check lint, grounding checks, all pages of `graph_report(kind="broken_links")`, and (after script edits) `python3 scripts/test_eml_to_md.py` pass with zero archive leakage.
