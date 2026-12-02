---
name: dossier-project
description: "Use when running a dossier-project: dossiers and cases."
version: "3.0.1"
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
      - knowledge-project
      - vault-ops
      - turbovault-use
---

# Dossier Project *(Deprecated — migrate to `knowledge-project`)*

> **Deprecated:** `dossier-project` is superseded by **`knowledge-project`** (`v1.0.0`), which unifies `dossier-project` and `product-project` (with opt-in `dossiers/`, `correspondence`, and `document-review` modules) and replaces in-vault `- [ ]` tasks with vault-hosted `Backlog.md`. Do not start new projects on `dossier-project`; keep this skill only for unmigrated projects (`whv`, `erbe-dieter`) until migration completes (`knowledge-project/references/init-project.md` §3).

A vault project kind for real-world affairs administered over years (care, health, contracts, estates, an authority's file, a house). It organizes projects into three pillars — **Sources** (`sources/raw/{documents, articles, papers, communication}` + `sources/derived/`), **Knowledge** (`knowledge/facts/` + `knowledge/masterdata/`), and **Cases** (`cases/` with `activities/` and `artifacts/`) — linked via **N:M Dossiers** (`dossiers/`), guarded by calibrated review gates, root `Knowledge <X>.base` views, unified body `## Citations` / `## Quellen`, two-tier epistemic verification, and 100% TurboVault-native lint (plus standalone `scripts/eml_to_md.py` for `.eml` MIME conversion).

Project setup and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. **Projekttyp `dossier-project`, Containertyp `vault`** under `projects/<x>/`. Always read the project's `AGENTS.md` on entry (`case_prefix`, language, original storage root per machine, optional promotion/verification/KB-log overrides).

## When to Use

- Set up, adopt `flat`, assess version migration (`0.x`/`1.0.0`/`2.x` → `3.0.0`), or onboard Knowledge (`grill-me`)
- Triage `inbox/`, maintain `knowledge/masterdata/`, or compile `sources/raw → derived → knowledge/facts` (`fact`)
- Maintain N:M `dossiers/` and open, log, promote mid-case, block, close, or reopen a `case` (`<CASE-ID>`)
- File `.eml`/letter correspondence (`scripts/eml_to_md.py`), draft letters, or verify authority channels
- Run Tier-1/Tier-2 epistemic verification, TurboVault-native lint, `Knowledge <X>.base` queries, or archive retired items

Not for software/product delivery chains (`product-project`), standalone deliverable authoring (`authoring-project`), or multi-domain wikis (`vault-wiki`).

## Directory Structure

```text
projects/<x>/
├── +<X>.md                # type: moc — entry hub (Dossiers, Knowledge, Cases)
├── AGENTS.md              # project manual (Projekttyp, Containertyp, case_prefix, language, gates)
├── conventions.md         # project-specific standing facts & deviations (optional)
├── Tasks <X>.md           # type: utility — single tasks query scoped strictly to ^projects/<x>/cases/[^/]+$ (DE: Aufgaben <X>.md)
├── Chronology <X>.md      # type: utility — project milestones (DE: Chronologie <X>.md)
├── Knowledge <X>.base     # Obsidian Base — Review Queue, Facts, Masterdata (replaces default KB Log)
├── Bookmarks <X>.md       # type: bookmarks — curated external links (optional)
├── inbox/                 # unclassified drops (no frontmatter)
├── sources/               # Pillar 1: Primary & derived evidence (raw/ except communication/ has NO case_id)
│   ├── raw/               # immutable baseline inputs (YYYY-MM-DD <Title>.md, status: raw | incomplete)
│   │   ├── documents/     # DMS-backed docs (contracts, notices, invoices, appraisals, reports)
│   │   ├── articles/      # web articles, online docs, converted webpages
│   │   ├── papers/        # scientific papers, studies, e-books (research PDFs/URLs, outside DMS)
│   │   └── communication/ # case-bound comms (email threads, transcripts, chats, faxes; scalar case_id required)
│   └── derived/           # timeless extracts, research & analyses (only when needed; NO case_id)
├── knowledge/             # Pillar 2: High-trust curated project knowledge (NO case_id, NO dossier_id, NO scope)
│   ├── facts/             # atomic curated facts (type: fact) + optional KB Log <X>.md
│   └── masterdata/        # user-owned lookup data (type: masterdata; no status, zero checkboxes)
├── dossiers/              # N:M subject grouping hubs (<Title>.md; NO case_id, NO dossier_id, zero checkboxes)
├── cases/                 # Pillar 3: Case Knowledge — all case-bound work (scalar case_id required)
│   ├── <CASE-ID> <Title>.md   # slim case aggregation hub (≥1 dossier in topics:)
│   ├── activities/        # case extracts, research, analyses, oral notes (<CASE-ID> YYYY-MM-DD <Title>.md)
│   └── artifacts/         # deliverables (<CASE-ID> <Title>.md; clean H1, no Draft/Entwurf in filename)
└── archive/               # retired items carrying tag `archived`; excluded from normal retrieval
```

## Folders, Types, and Status Matrix

All managed notes carry `description`, `type`, `updated`, `tags` (`project/<x>`), and `topics:`. **Strict YAML rule:** quote **every** YAML scalar containing `: ` (including `description:`, `source:`, `attachment:`). YAML schema keys and values (`type`, `status`, `class`) stay **English**; titles, headings, and prose follow `AGENTS.md`. Provenance lives in body `## Citations` / `## Quellen` (never frontmatter `sources:`); only `sources/raw/` keeps scalar `source:`.

### Sources (`sources/` — NO `dossier_id`, NO `scope`)

| Folder | `type:` | Filename pattern | Additional properties | `case_id` / `topics:` | Allowed `status:` |
|---|---|---|---|---|---|
| `sources/raw/documents/`, `articles/`, `papers/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` | `created`, scalar `source`, opt `sha256`, `document_type`, `attachment`, `retrieved` | **NO `case_id`**; `["[[+<X>]]"]` | `raw`, `incomplete` |
| `sources/raw/communication/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` *(NO `<CASE-ID>` prefix)* | scalar `case_id` required, `created`, scalar `source`, opt `sha256`, `document_type`, `attachment`, `messages`, `retrieved` | **scalar `case_id` required**; `["[[<CASE-ID> <Case Title>]]"]` | `raw`, `incomplete` |
| `sources/derived/` | `extract`, `research`, `analysis` | `YYYY-MM-DD <Title>.md` *(or `<Title>.md`)* | `as_of`, opt `superseded_by` | **NO `case_id`**; `["[[+<X>]]"]` | `current`, `superseded` |

### Knowledge (`knowledge/` — NO `case_id`, NO `dossier_id`, NO `scope`; `topics: ["[[+<X>]]"]`)

| Folder | `type:` | Filename pattern | Additional properties | Allowed `status:` |
|---|---|---|---|---|
| `knowledge/facts/` | `fact` *(opt `KB Log <X>.md` as `utility`)* | `<Title>.md` | `as_of`, `reviewed_on`, opt `superseded_by`, opt integer `open_contradictions` | `draft`, `reviewed`, `stale`, `disputed`, `superseded` |
| `knowledge/masterdata/` | `masterdata` | `<Title>.md` | `class` (`contact` \| `asset` \| `schedule`) | *(omit `status:`)* |

### Dossiers (`dossiers/` — N:M subject grouping hubs; NO `case_id`, NO `dossier_id`; `topics: ["[[+<X>]]"]`)

| Folder | `type:` | Filename pattern | Additional properties | Allowed `status:` |
|---|---|---|---|---|
| `dossiers/` | `dossier` | `<Title>.md` *(no ID prefix)* | *(none — identified by `[[<Title>]]`)* | `active`, `archived` *(stays in `dossiers/` while closed cases link it)* |

### Case Knowledge (`cases/` — scalar `case_id` required; NO `dossier_id`)

| Folder | `type:` | Filename pattern | Additional properties | `topics:` | Allowed `status:` |
|---|---|---|---|---|---|
| `cases/` *(root files)* | `case` | `<CASE-ID> <Title>.md` | scalar `case_id` | `["[[<Dossier 1>]]", ...]` *(≥1 dossier)* | `draft`, `open`, `active`, `blocked`, `closed` |
| `cases/activities/` | `extract`, `research`, `analysis`, `note` | `<CASE-ID> YYYY-MM-DD <Title>.md` | scalar `case_id`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `current`, `superseded` |
| `cases/artifacts/` | `artifact` | `<CASE-ID> <Title>.md` *(no `Draft`/`Entwurf`/`WIP`/`Final`)* | scalar `case_id`, `reviewed_on`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `draft`, `reviewed`, `final`, `superseded` |

## Hard Rules

1. **Calibrated review gate:** Substantive agent edits to `fact` notes set `status: draft` and clear `reviewed_on:`; only explicit user approval sets `reviewed` + `reviewed_on:`. **Exception:** pure additive citation confirmation (appending to `## Citations`/`## Quellen` + bumping `as_of:`) or adding a non-substantive see-also link under `## Related`/`## Verwandte Fakten` with zero claim/body substance change preserves `reviewed` and `reviewed_on:`. `artifact` → `reviewed` requires Tier-2 grounding check + human check.
2. **Topic-first current-state body & conflict handling:** Cut `knowledge/facts/` notes by topic/concept/rule/property (never 1:1 source summaries), cross-link related `fact` and `masterdata/` notes horizontally, and keep `fact` at current state only. Track open/reviewed facts in root `Knowledge <X>.base` (and optional `KB Log <X>.md` only if declared in `AGENTS.md`). Never silently overwrite a `reviewed` fact on contradiction — for non-anchored or core-thesis conflicts set `status: disputed` with the conflict callout; for scoped disputes on opt-in `### CLM-xx <Short Title>` anchors, add `### CTR-xx <Short Title>` under `## Contradictions` / `## Widersprüche` and increment integer `open_contradictions:` while preserving `reviewed` on unaffected claims. Surface all disputes to the user.
3. **Unified `## Citations` / `## Quellen` provenance:** List sources in body `## Citations` / `## Quellen` via `[[Wikilinks]]` (or `[Title](url)` for external URLs); never duplicate `sources:` arrays in frontmatter. Large/multi-section raw sources require section, page, timestamp, or short verbatim quote anchors.
4. **Primary-evidence verification:** Trace critical facts, document-existence claims, figures, dates, and statutory/legal citations back to `sources/raw/` or the current primary text (e.g., `gesetze-im-internet` for German federal law) — `sources/derived/` is secondary; recompute numeric criticisms programmatically before sending — including criticisms inherited from earlier draft artifacts, which are unverified work product to re-derive from the source, never to reuse as findings. Run Tier-2 grounding checks before `draft → reviewed`. Never apply an Exhaustion Rule (`null` stays `null`, never `false`).
5. **Originals stay put & selective mail intake:** Never edit `sources/raw/` originals (only exception: extending a growing email thread from a complete newer `.eml` export) and never move `sources/raw/communication/` on case close. Never add processing flags to raw frontmatter. Routine two-line emails stay in the mailbox and earn a single bullet in `cases/<ID>.md` `## Log` — create a `sources/raw/communication/` note only when a thread carries deadlines, legal/delivery proof, commitments, key attachments, or durable facts/signatures.
6. **Master data belong to the user:** Cite `knowledge/masterdata/` by `[[Wikilink]]`; never copy lookup values into prose or overwrite them unasked. Keep zero checkboxes and no history in `masterdata/`.
7. **Slim case hubs & zero tasks outside `cases/` root files:** Keep `cases/<CASE-ID> <Title>.md` concise as an aggregation/MoC hub (2–4 sentence status, numbered criteria, links in `## Log`/`## Deliverables`; put deep detail in `cases/activities/`). `dossiers/`, `sources/`, `knowledge/`, `cases/activities/`, `cases/artifacts/`, and `## Goal & Acceptance Criteria` (`## Ziel & Abschlusskriterien`) carry zero Markdown checkboxes (`- [ ]`); scope `Tasks`/`Aufgaben <X>.md` strictly to `^projects/<x>/cases/[^/]+$`. Never auto-overwrite Case `## Log` or Dossier `## Cases`/`## Fälle`; verify via flat SQL + `get_links`.
8. **Single identifier system, draft-free artifacts & strict YAML:** `case_id:` is the sole identifier (required in `cases/` including `cases/activities/` & `cases/artifacts/` and in `sources/raw/communication/`; forbidden in `sources/raw/{documents, articles, papers}/`, `sources/derived/`, `knowledge/`, `dossiers/`). Never embed `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/` filenames (`status:` holds lifecycle state). Case ↔ Dossier is an N:M wikilink relation (`topics:` ↔ `## Cases`/`## Fälle`, zero `dossier_id:` anywhere). Quote **every** YAML scalar containing `: `.
9. **Closed cases & archived dossiers stay link-safe:** Never archive `closed` cases or `sources/raw/communication/`. Keep `status: archived` dossiers inside `dossiers/` while closed cases link them (move to `archive/` only at 0 inbound links).
10. **Archive isolation:** Pass `exclude_paths: ["archive/"]` to TurboVault `search` AND `AND path NOT LIKE 'projects/<x>/archive/%'` in every active-note flat SQL query. Zero active notes may link into `archive/`.

## Workflows

| Task | Reference |
|---|---|
| Set up, adopt `flat`, assess version migration (`0.x`/`1.0.0`/`2.x` → `3.0.0`), or onboard Knowledge (`grill-me`) | `references/init-project.md` |
| Triage `inbox/`, ingest immutable `sources/raw/`, derive `sources/derived/`, 4-way Delta-Compile into `knowledge/facts/` | `references/ingest-and-compile.md` |
| Classify, route, and edit `knowledge/masterdata/` (`contact \| asset \| schedule`; authority → asset → service; assemble contact entries from vault + mailbox) | `references/masterdata.md` |
| Maintain `dossiers/` and `cases/`, log `cases/activities/` & `cases/artifacts/`, mid-case `Promote to KB`, close/reopen cases | `references/case-and-dossier-workflow.md` |
| File mail (`.eml` via `scripts/eml_to_md.py`, pasted text, mailbox), draft letters, verify authority channels | `references/correspondence.md` |
| Analyze a counterparty document (contract, amendment, notice, invoice) for defects and open points and produce a clarification list | `references/document-review.md` |
| Manage transition phase (`superseded`), archive retired notes, protect KB-cited raw files, verify isolation | `references/archive-and-revise.md` |
| Run Tier-1/Tier-2 epistemic verification, 13-check TurboVault-native Lint, Semantic Pass, and Retrieval Playbook | `references/verify-and-lint.md` |

Templates live in `assets/`. Read the matching template before creating a note. For `.eml` MIME conversion run `scripts/eml_to_md.py` (tested via `python3 scripts/test_eml_to_md.py`).

## Validation (TurboVault First)

Every active-note `query_frontmatter_sql` query MUST be **flat single-table SQL** (no nested `SELECT ... FROM files` subqueries), use **`COALESCE(<col>, '') = ''` / `COALESCE(<col>, 0) > 0`** for optional columns (GlueSQL collapses `TRUE OR NULL` to falsy), and scope to `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'` (full 13-check checklist in `references/verify-and-lint.md`):

- **Strict YAML & matrix:** Check `COALESCE(type, '') = ''` on non-inbox notes (catches unquoted `: ` YAML drops), `inbox/` zero frontmatter, folder↔`type:` (exempting optional `KB Log <X>.md` as `utility`), zero `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/` filenames, zero frontmatter `sources:`, and unconditional `dossier_id IS NULL`.
- **Identifiers & N:M completeness:** Verify `case_id` absence in `sources/raw/{documents, articles, papers}/`, `sources/derived/`, `knowledge/`, `dossiers/`; `case_id` presence/uniqueness/prefixes across `cases/` (filtering `AND type = 'case'` for case hubs!) and `sources/raw/communication/`; Child→Case (`type != 'case'` ⊆ `get_links(case, "outgoing")`); and N:M Case↔Dossier symmetry (`topics:` dossiers non-empty and `== incoming` dossiers) across all non-archived cases (`draft`, `open`, `active`, `blocked`, `closed`).
- **Gates, tasks & cascades:** Check `reviewed_on`, `superseded_by` via `COALESCE`, `status` & `masterdata.class` enums, `masterdata` `status IS NULL`, single-call `query_tasks(path="projects/<x>")` (all tasks strictly in non-`draft` `cases/` root `type: case` files), `superseded → stale` cascades, open epistemic queue (`OR COALESCE(open_contradictions, 0) > 0` + `query_base` on `Knowledge <X>.base`) & `blocked` cases, MoC/Dossier KB indexing, horizontal `fact` linkage, and unprocessed `sources/raw/{documents, articles, papers}/` (excluding `communication/`).
- **Graph, anchors & archive:** Consume all pages of `graph_report(kind="broken_links")` & `graph_report(kind="isolated_clusters")`, verify `HeadingRef` anchor integrity & vault-wide basename clashes (Check 13), verify `archived` tag via flat SQL, and confirm zero active inbound links into `archive/`.

## Pitfalls

- Do not leave unquoted `: ` in YAML scalars (`description:`, `source:`, `attachment:`) — TurboVault's strict YAML parser silently drops the entire frontmatter block.
- Do not write nested `NOT IN (SELECT ... FROM files)` GlueSQL subqueries or bare `OR <optional_col> > 0` / `IS NULL OR = ''` predicates — use flat single-table SQL with `COALESCE(...)` (GlueSQL collapses `TRUE OR NULL` to falsy), and filter `AND type = 'case'` when querying `cases/` for case hubs.
- Do not add `dossier_id:`, `scope:`, frontmatter `sources:`, `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/` filenames, or vault-lint/search Python scripts (`check.py`/`search.py`).
- Do not archive `closed` cases, `sources/raw/communication/`, or `status: archived` dossiers still linked by closed cases.
- Do not pre-create empty class folders or put `- [ ]` checkboxes anywhere outside non-`draft` `cases/` root files `## Tasks` / `## Aufgaben`.
- Do not file agent-authored letters as `document` in `sources/raw/` — they are deliverables (`artifact` in `cases/artifacts/`), carrying no `source:`; only external originals and dispatch evidence belong in `sources/raw/`.

## Verification

- Project `AGENTS.md` read (`Projekttyp: dossier-project`, `Containertyp: vault`, `case_prefix`, language, optional overrides).
- `sources/raw/{documents, articles, papers}/`, `sources/derived/`, `knowledge/`, and `dossiers/` carry no `case_id`; zero notes carry `dossier_id:`; `cases/` (including `cases/activities/`, `cases/artifacts/`) and `sources/raw/communication/` carry scalar `case_id:` and link symmetrically via `topics:` ↔ `## Cases`/`## Fälle`.
- Substantive agent edits to `fact` notes stay `status: draft` until approved; root `Knowledge <X>.base` surfaces the Review Queue cleanly (and optional `KB Log <X>.md` is updated only if configured).
- TurboVault-native 13-check lint, grounding checks, all pages of `graph_report(kind="broken_links")`, and (after script edits) `python3 scripts/test_eml_to_md.py` pass with zero archive leakage.
