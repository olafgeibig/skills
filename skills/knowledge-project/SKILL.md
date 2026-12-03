---
name: knowledge-project
description: "Use when running a knowledge-project: KB, cases, tasks."
version: "1.2.1"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  hermes:
    category: personal
    tags:
      - projects
      - knowledge-base
      - cases
      - backlog
      - vault
    related_skills:
      - hermes-projects
      - vault-ops
      - turbovault-use
---

# Knowledge Project *(Deprecated — migrate to `project-wiki` + a workflow skill)*

> **Deprecated:** the shared epistemic core now lives in **`project-wiki`** (always companion: `sources/`, `knowledge/`, two-gate promotion, grounding, core wiki lint) and the diverging project-management layer lives in **`dossier-project`** (`v4.0.0`, Dossier Flow) and **`product-project`** (`v2.0.0`, Product Flow). Do not start new projects on `knowledge-project`. This package stays installed and fully functional for unmigrated projects (`erbe-dieter`, `whv`) until they complete their downstream migration on the combined `EKB-012 + EKB-007` baseline.

A unified vault project kind for epistemic knowledge-work projects (both focused technical/research projects and long-running real-world affairs). It separates **Sources** (`sources/raw/{documents, articles, papers, communication}` + `sources/derived/`), **Knowledge** (`knowledge/facts/` + `knowledge/masterdata/`), and **Cases** (`cases/` with `activities/` and `artifacts/`) from operative task/decision execution in a vault-hosted per-project **`Backlog.md`** (`backlog/`, prefix `<CASE_PREFIX>T`) — with opt-in `dossiers/`, `correspondence`, and `document-review` modules, a two-gate KB promotion protocol, root `Knowledge <X>.base` views, read-only `Tasks <X>.md` digests, two-tier epistemic verification, and 100% TurboVault-native lint.

Project setup and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. **Projekttyp `knowledge-project`, Containertyp `vault`** under `projects/<x>/` (applies to both `Projektform: vault` and `Projektform: hybrid`). Always read the project's `AGENTS.md` on entry (`case_prefix`, language, enabled opt-in modules, original storage root per machine, optional gate/KB-log overrides).

## When to Use

- Initialize or adopt a `knowledge-project`, migrate from `flat` / `product-project` / `dossier-project`, or onboard sparse Knowledge (`grill-me`)
- Triage `inbox/`, maintain `knowledge/masterdata/`, or compile `sources/raw → derived → knowledge/facts` (`fact`)
- Open, log, promote via Gate A/B, block, close, or reopen a `case` (`<CASE-ID>`), plus opt-in N:M `dossiers/`
- Manage operative tasks, subtasks, `backlog/docs/`, `backlog/decisions/`, and read-only `Tasks <X>.md` digests via `Backlog.md`
- Run opt-in `.eml`/letter correspondence (`scripts/eml_to_md.py`) or counterparty document reviews
- Run Tier-1/Tier-2 epistemic verification, TurboVault-native lint (incl. Check 2b `backlog/decisions/` supersession), or archive retired items

Not for standalone deliverable authoring (`authoring-project`), multi-domain wikis (`vault-wiki`), or pure code-only team repositories without an epistemic vault.

## Directory Structure

```text
projects/<x>/
├── +<X>.md                # type: moc — entry hub (opt-in Dossiers, Knowledge, Cases)
├── AGENTS.md              # project manual (Projekttyp: knowledge-project, Containertyp: vault, case_prefix, modules)
├── Tasks <X>.md           # type: utility — read-only Markdown table from backlog/ (0 `- [ ]`; DE: Aufgaben <X>.md)
├── Chronology <X>.md      # type: utility — project milestones (DE: Chronologie <X>.md)
├── Knowledge <X>.base     # Obsidian Base — Review Queue, Facts, Masterdata (no scope column)
├── Bookmarks <X>.md       # type: bookmarks — curated external links (optional)
├── inbox/                 # unclassified drops (no frontmatter)
├── sources/               # Pillar 1: Primary & derived evidence (raw/ except communication/ has NO case_id)
│   ├── raw/               # immutable baseline inputs (YYYY-MM-DD <Title>.md, status: raw | incomplete)
│   │   ├── documents/     # DMS-backed docs, contracts, notices, internal specs (NO case_id)
│   │   ├── articles/      # web articles, online docs, converted GitHub READMEs (NO case_id)
│   │   ├── papers/        # scientific papers, studies, e-books (outside DMS; NO case_id)
│   │   └── communication/ # case-bound comms: email threads, transcripts, chats, faxes (scalar case_id required)
│   └── derived/           # timeless extracts, research & analyses (only when needed; NO case_id)
├── knowledge/             # Pillar 2: High-trust curated knowledge (NO case_id, NO dossier_id, NO scope)
│   ├── facts/             # atomic curated facts + plain type: fact synthesis hubs (NO type: moc here)
│   └── masterdata/        # user-owned lookup data (type: masterdata; no status, zero checkboxes)
├── dossiers/              # Opt-in N:M subject grouping hubs (<Title>.md; enabled in AGENTS.md)
├── cases/                 # Pillar 3: Case Knowledge — scalar case_id required, zero `- [ ]` checkboxes
│   ├── <CASE-ID> <Title>.md   # slim case aggregation hub (type: case)
│   ├── activities/        # case extracts, research, analyses, oral notes (<CASE-ID> YYYY-MM-DD <Title>.md)
│   └── artifacts/         # deliverables (<CASE-ID> <Title>.md; clean H1, no Draft/Entwurf in filename)
├── backlog/               # Vault-hosted Backlog.md (--no-git, prefix <CASE_PREFIX>T; CLI-owned writes)
│   ├── config.yml
│   ├── tasks/
│   ├── milestones/
│   ├── docs/
│   └── decisions/
└── archive/               # retired items carrying tag `archived`; excluded from normal retrieval
```

## Folders, Types, and Status Matrix

All managed vault notes carry `description`, `type`, `updated`, `tags` (`project/<x>`), and `topics:`. **Strict YAML rule:** quote **every** YAML scalar containing `: ` (including `description:`, `source:`, `attachment:`). YAML schema keys and values (`type`, `status`, `class`) stay **English**; titles, headings, and prose follow `AGENTS.md`. Provenance lives in body `## Citations` / `## Quellen` (never frontmatter `sources:`); only `sources/raw/` keeps scalar `source:`.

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
| `knowledge/masterdata/` | `masterdata` | `<Title>.md` | `class` (`contact` \| `asset` \| `system` \| `schedule` \| `glossary`) | *(omit `status:`)* |

### Opt-in Dossiers (`dossiers/` — enabled in `AGENTS.md`; NO `case_id`, NO `dossier_id`; `topics: ["[[+<X>]]"]`)

| Folder | `type:` | Filename pattern | Additional properties | Allowed `status:` |
|---|---|---|---|---|
| `dossiers/` | `dossier` | `<Title>.md` *(no ID prefix)* | *(none — identified by `[[<Title>]]`)* | `active`, `archived` *(stays in `dossiers/` while closed cases link it)* |

### Case Knowledge (`cases/` — scalar `case_id` required; NO `case_kind`, NO `dossier_id`, zero `- [ ]` checkboxes)

| Folder | `type:` | Filename pattern | Additional properties | `topics:` | Allowed `status:` |
|---|---|---|---|---|---|
| `cases/` *(root files)* | `case` | `<CASE-ID> <Title>.md` | scalar `case_id` | `["[[+<X>]]"]` *(or `["[[<Dossier 1>]]", ...]` when `dossiers/` enabled)* | `draft`, `open`, `active`, `blocked`, `closed`, `rejected` |
| `cases/activities/` | `extract`, `research`, `analysis`, `note` | `<CASE-ID> YYYY-MM-DD <Title>.md` | scalar `case_id`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `current`, `superseded` |
| `cases/artifacts/` | `artifact` | `<CASE-ID> <Title>.md` *(no `Draft`/`Entwurf`/`WIP`/`Final`)* | scalar `case_id`, `reviewed_on`, opt `superseded_by` | `["[[<CASE-ID> <Case Title>]]"]` | `draft`, `reviewed`, `final`, `superseded` |

## Hard Rules

1. **Two-gate KB promotion & calibrated review gate:** Promotion into `knowledge/facts/` follows **Gate A** (explicit blocker criteria, SQL-first absorb check, primary-evidence carry-over, `decided` vs. `implemented` for `backlog/decisions/`, Case-Close checklist) → `status: draft`; canonical verification follows **Gate B** (Tier-2 grounding check + horizontal links + explicit user approval → `status: reviewed` + `reviewed_on:`). `status: reviewed` certifies *source faithfulness* (properly caveated provisional facts from evolving documents should pass Gate B to keep the Review Queue clean). **Exception:** pure additive citation confirmation (`## Citations`/`## Quellen` + `as_of:` bump) or a non-substantive see-also link under `## Related` preserves `reviewed`.
2. **Current-state in-place updates vs. conflict handling:** Cut `knowledge/facts/` by topic/concept/component (never 1:1 source summaries; synthesis hubs stay plain `type: fact` with no `type: moc` in `knowledge/facts/`). Same-source temporal updates (e.g., draft appraisal v1 → final v2) use **in-place edits** resetting `status: draft` (no inline claim ledger; history stays in `sources/` + Case `## Log`). Never silently overwrite a `reviewed` fact on simultaneous multi-source contradiction — set `status: disputed` (or add `### CTR-xx` + increment `open_contradictions:` on opt-in `### CLM-xx` notes) and surface to the user.
3. **Unified `## Citations` / `## Quellen` provenance:** List sources in body `## Citations` / `## Quellen` via `[[Wikilinks]]` (or `[Title](url)` for external URLs); never add frontmatter `sources:` arrays. Large/multi-section raw sources require section, page, timestamp, or short verbatim quote anchors.
4. **Primary-evidence verification:** Trace critical facts, figures, dates, and legal/compliance citations back to `sources/raw/` or authoritative primary text (`sources/derived/` is secondary), and recompute numeric claims/criticisms programmatically. Run Tier-2 grounding checks before `draft → reviewed`. Never apply an Exhaustion Rule (`null` stays `null`, never `false`).
5. **Originals stay put & selective mail intake:** Never edit `sources/raw/` originals (only exception: extending a growing email thread from a complete newer `.eml` export) and never move `sources/raw/communication/` on case close. Routine two-line emails stay in the mailbox and earn one bullet in `cases/<ID>.md` `## Log`.
6. **Master data belong to the user:** Cite `knowledge/masterdata/` (`contact | asset | system | schedule | glossary`) by `[[Wikilink]]`; never copy lookup values into prose or overwrite them unasked. Keep zero `status:` and zero checkboxes in `masterdata/`.
7. **Slim case hubs & zero in-vault `- [ ]` tasks:** Keep `cases/<CASE-ID> <Title>.md` concise (2–4 sentence status, numbered criteria `1.`/`2.`, hand-maintained `## Log`, `## Deliverables`; no `cases/product/`). Operative tasks live exclusively in vault-hosted `projects/<x>/backlog/` (`<CASE_PREFIX>T`); `Tasks <X>.md` is a generated read-only Markdown table with zero `- [ ]` checkboxes. Keep the completion reply concise too: link the case and requested artifact, state their lifecycle/review status and the next decision; leave file inventories, architecture detail, and check-by-check output in the notes unless requested. Distinguish structural checks actually performed from grounding and human approval; creating a draft neither approves its recommendations nor authorizes implementation.
8. **Vault-hosted `backlog/` ownership & Case anchor:** All active writes in `projects/<x>/backlog/` run 100% through the `backlog` CLI (never TurboVault `write_note`/`edit_note`/`update_frontmatter`/`move_note` targeting backlog files); passive `[[Wikilink]]` updates triggered by TurboVault `move_note` on a vault note are permitted and safe. Every active/open vault `case` maps 1:1 to a Backlog milestone (`<CASE-ID> <Title>`, archived on case close), and every substantive task links via `-m "<CASE-ID> <Title>"`, `--doc`, and `[[<CASE-ID> <Title>]]` (no duplicate `<CASE-ID>` label; labels hold workflow, GTD context, and dossier tags); milestone IDs stay auto-assigned (`m-N`) — the readable case anchor is the milestone `title:`, never a hand-edited `id:`; only small housekeeping fixes without evidence/artifact need may use the `-l maintenance` escape hatch without a case/milestone.
9. **Migration preserves epistemic state and tracks rollout separately:** Treat a structural migration as a schema/path change, not a new review or acceptance. Preserve documented approval dates and artifact maturity; never infer `reviewed`/`final` from age, a closed parent case, or migration approval. Record uncertain mappings for user review instead of inventing approval history. Before closing a skill-design case, separate verified skill delivery from outstanding live-project migrations: retain rollout tasks, name their target baseline, and link successor work explicitly; a released skill does not prove adoption. Follow the per-note migration mapping in `references/init-project.md`.
   **Minimal project labels:** Choose labels by actual action constraints and durable workstreams, not by copying another project's locations, dossiers, or tool boundaries. Leave ordinary vault/desk work unlabelled; register only applicable workflow labels and project contexts (such as `@review`) in the project's allowed list. See `references/backlog.md`.
10. **Closed cases & archived dossiers stay link-safe:** Never archive `closed`/`rejected` cases or `sources/raw/communication/`. Keep `status: archived` dossiers inside `dossiers/` while closed cases link them (move to `archive/` only at 0 inbound links).
11. **Archive & backlog isolation:** Exclude `archive/` (`exclude_paths: ["archive/"]` + `AND path NOT LIKE 'projects/<x>/archive/%'`) and `backlog/` (`AND path NOT LIKE 'projects/<x>/backlog/%'`) from standard epistemic SQL queries — **except** Check 2b, which explicitly queries `projects/<x>/backlog/decisions/%` for supersession cascades (`→ stale`). Zero active notes may link into `archive/`.

## Workflows

| Task | Reference |
|---|---|
| Set up, adopt `flat`, migrate from `product-project`/`dossier-project`, or onboard Knowledge (`grill-me`) | `references/init-project.md` |
| Triage `inbox/`, ingest `sources/raw/`, derive `sources/derived/`, 4-way Delta-Compile, Gate A/B promotion & plain `type: fact` hubs | `references/ingest-and-compile.md` |
| Classify, route, and edit `knowledge/masterdata/` (`contact \| asset \| system \| schedule \| glossary`) | `references/masterdata.md` |
| Maintain `cases/` (`activities/`, `artifacts/`), Case-Close Gate-A checklist, and opt-in N:M `dossiers/` | `references/case-and-dossier-workflow.md` |
| Initialize & operate vault-hosted `Backlog.md` (`<CASE_PREFIX>T`), write-ownership, Case↔Task linking, draft review staging, custom statuses, GTD context labels, `backlog/decisions/` → KB compile, and read-only `Tasks <X>.md` digest | `references/backlog.md` |
| *(Opt-in)* File mail (`.eml` via `scripts/eml_to_md.py`), draft letters, verify authority channels | `references/correspondence.md` |
| *(Opt-in)* Analyze a counterparty document for defects/open points and produce a clarification list | `references/document-review.md` |
| Manage transition phase (`superseded`), archive retired notes, protect KB-cited raw files | `references/archive-and-revise.md` |
| Run Tier-1/Tier-2 epistemic verification & 100% TurboVault-native Lint (incl. Check 2b `backlog/decisions/` cascade) | `references/verify-and-lint.md` |

Templates live in `assets/`. Read the matching template before creating a note. Scripts live in `scripts/`: `eml_to_md.py` (`python3 scripts/test_eml_to_md.py`) and `render_tasks_digest.py` (`python3 scripts/test_render_tasks_digest.py`).

## Validation (TurboVault First)

Every standard active-note `query_frontmatter_sql` query MUST be **flat single-table SQL**, use **`COALESCE(<col>, '') = ''` / `COALESCE(<col>, 0) > 0`**, and scope to `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND path NOT LIKE 'projects/<x>/backlog/%'` (full checklist in `references/verify-and-lint.md`):

- **Strict YAML, enums & identifiers:** Check `COALESCE(type, '') = ''` on non-inbox notes; zero `Draft`/`Entwurf`/`WIP`/`Final` in `cases/artifacts/`; `case_id` required in `cases/` & `sources/raw/communication/` and absent elsewhere; unconditional `dossier_id IS NULL` and `scope IS NULL` on `knowledge/facts/`; validate harmonized `case.status` and `masterdata.class`.
- **Zero in-vault tasks & backlog checks:** `query_tasks(path="projects/<x>")` returns zero checkboxes outside `projects/<x>/backlog/%`; Obsidian Tasks Global Query includes `path does not include /backlog/`; Check 2b scans `projects/<x>/backlog/decisions/%` for `superseded`/`rejected`/`deprecated` decisions and cascades `→ stale` to citing `knowledge/facts/`.
- **Gates, epistemic queue & optional dossiers:** Check `reviewed_on` & `superseded_by` via `COALESCE`, open queue (`status IN ('draft', 'stale', 'disputed') OR COALESCE(open_contradictions, 0) > 0` + `query_base` on `Knowledge <X>.base`), conditional N:M Case↔Dossier symmetry (when `dossiers/` is enabled), MoC indexing, and horizontal `fact` links.
- **Graph, anchors & archive:** Consume all pages of `graph_report(kind="broken_links")` (covering `backlog/` cross-links) & `graph_report(kind="isolated_clusters")`, verify `HeadingRef` anchors & basename clashes, and confirm zero active links into `archive/`.

## Pitfalls

- Do not leave unquoted `: ` in YAML scalars (`description:`, `source:`, `attachment:`) — TurboVault silently drops the entire frontmatter block.
- Do not write nested `NOT IN (SELECT ... FROM files)` GlueSQL subqueries or bare `OR <optional_col> > 0` predicates — use flat single-table SQL with `COALESCE(...)` and filter `AND type = 'case'` when querying `cases/` for case hubs.
- Do not write to `projects/<x>/backlog/` via TurboVault (`write_note`, `edit_note`, `update_frontmatter`, `move_note` targeting backlog files); only passive `move_note` backlink updates triggered by moving a vault note are safe.
- Do not leave `- [ ]` checkboxes in `cases/`, `Tasks <X>.md`, `knowledge/`, `dossiers/`, or `sources/`; render `Tasks <X>.md` as a read-only Markdown table via `scripts/render_tasks_digest.py`.
- Do not put `type: moc` inside `knowledge/facts/`, do not reintroduce `fact.scope` or `cases/product/`, and do not keep an inline claim ledger inside `fact` bodies (use in-place updates for same-source evolution and `disputed`/`### CTR-xx` for multi-source conflicts).
- Do not let `AND path NOT LIKE '%/backlog/%'` hide superseded `backlog/decisions/` records — always run Check 2b.

## Verification

- Project `AGENTS.md` read (`Projekttyp: knowledge-project`, `Containertyp: vault`, `case_prefix`, language, enabled opt-in modules).
- `projects/<x>/backlog/` uses `<CASE_PREFIX>T` (`--no-git`); `Tasks <X>.md` is rendered via `scripts/render_tasks_digest.py` + TurboVault `write_note` with zero `- [ ]` checkboxes.
- `python3 scripts/test_render_tasks_digest.py` and `python3 scripts/test_eml_to_md.py` pass; TurboVault-native lint (incl. Check 2b) and `graph_report(kind="broken_links")` pass with zero archive leakage.
