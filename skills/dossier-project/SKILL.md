---
name: dossier-project
description: "Use when running a dossier-project: dossiers and cases."
version: "1.0.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  hermes:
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

A project kind for real-world affairs administered over years: care, health, contracts, estates, an authority's file, a house. It separates **timeless project knowledge** (`knowledge/raw → distilled → kb` plus `masterdata`) from **case-bound operational work** (`cases/`, `activities/`, `artifacts/`), anchored by **dossiers** (`<PREFIX>-D<NN>`) and flat, SQL-friendly scalar **`case_id`** links (`<PREFIX>-<NNN>`).

Project setup, manual and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. This skill owns the folders, the `type:`/`status:`/`class:` vocabulary, the dossier and case anatomy, review gates, archive isolation, and `scripts/check.py`.

**Projekttyp `dossier-project`, Containertyp `vault`.** The project sits inside a vault at `projects/<x>/` and is governed inside that subtree only — it never owns a vault of its own. Always read the project's `AGENTS.md` on entry — it declares `case_prefix` (2–6 uppercase letters/digits, e.g. `ERBDI`), language, original storage root per machine, and any local deviations.

## When to Use

- Set up a `dossier-project` or adopt an existing project onto this kind
- Triage `inbox/` arrivals into `knowledge/` (timeless) or `activities/` (case-bound)
- Compile durable facts (`knowledge/kb/`) under the human review gate or maintain `knowledge/masterdata/`
- Open, log, update, block or close a `case` (`<CASE-ID>`) with `activities/` and export-ready `artifacts/`
- Validate a project via `scripts/check.py` and TurboVault SQL

Not for software/product delivery chains (`product-project`), standalone deliverable authoring (`authoring-project`), or multi-domain wikis (`vault-wiki`).

## Directory Structure

```text
projects/<x>/
├── +<X>.md                  # type: moc — entry hub (dossiers, KB pointers, active/closed cases)
├── AGENTS.md                # project manual (Projekttyp, Containertyp, case_prefix, language)
├── conventions.md           # project-specific standing facts & deviations (optional)
├── Aufgaben <X>.md          # type: utility — single Tasks query scoped to projects/<x>/cases/
├── Chronologie <X>.md       # type: utility — project-wide milestones
├── inbox/                   # unclassified drops (no frontmatter)
├── knowledge/               # timeless project knowledge (NO case_id prefix)
│   ├── raw/                 # baseline documents without a case (YYYY-MM-DD <Title>.md)
│   ├── distilled/           # extracts, research, analyses (Quellen: footer)
│   ├── kb/                  # atomic curated facts (type: fact, review gate) + KB Log <X>.md
│   └── masterdata/          # lookup values (type: masterdata, class: contact|asset|schedule)
├── dossiers/                # curated subject maps (epics; dossier_id: <PREFIX>-D<NN>, no filename prefix)
├── cases/                   # one flat file per case (<CASE-ID> <Title>.md; scalar dossier_id)
├── activities/              # case-bound operational work (scalar case_id required)
│   ├── raw/                 # case originals: mails, transcripts, reports (YYYY-MM-DD <Title>.md)
│   └── ...                  # case extracts, research, analyses, oral notes (<CASE-ID> YYYY-MM-DD <Title>.md)
├── artifacts/               # export-ready case work products (<CASE-ID> <Title>.md)
└── archive/                 # retired notes; excluded from normal retrieval
```

- **Timeless vs. case-bound:** Baseline documents and lasting knowledge live in `knowledge/` (never carrying `case_id`). Case emails, transcripts, appraisals arriving in a case, oral notes and case analyses live in `activities/` with scalar `case_id:`.
- **Originals stay where they arrived:** A report or key email that arrived inside a case stays in `activities/raw/` (never moved on close). Distill lasting insights into `knowledge/distilled/` or `knowledge/kb/` citing that original in the `Quellen:` footer.
- **Flat `cases/` with Jira-style IDs:** Dossiers carry `dossier_id: "<PREFIX>-D<NN>"` (readable filename without ID prefix); cases sit flat in `cases/<PREFIX>-<NNN> <Title>.md` with scalar `case_id:` and `dossier_id:`. Moving a case to another dossier changes `dossier_id:` + `topics:` and renames zero files.

## Folders, Types, and Status Matrix

All notes carry `description`, `type`, `updated`, `tags` (`project/<x>`), and `topics:`. Schema values are English; titles, headings and prose follow the language declared in `AGENTS.md`.

### Timeless Knowledge (`knowledge/`) & Dossiers (`dossiers/`) — no `case_id`

| Folder | `type:` | Filename | Additional core fields | Allowed `status:` | Care & trust |
|---|---|---|---|---|---|
| `knowledge/raw/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` | `created`, optional `source`/`sha256`/`dossier_id` | `raw` | immutable verbatim evidence |
| `knowledge/distilled/` | `extract`, `research`, `analysis` | `<Title>.md` *(or `YYYY-MM-DD` for repeated `analysis`)* | `as_of`, optional `dossier_id`; evidence in `Quellen:` footer | — | updated in place; obsolete analyses move to `archive/` |
| `knowledge/kb/` | `fact` | `<Title>.md` | `as_of`, `reviewed_on` (when `reviewed`), optional `dossier_id`; evidence in `Quellen:` footer | `draft`, `reviewed`, `disputed` | current state only (history in `KB Log <X>.md`); agent always writes `draft` |
| `knowledge/masterdata/` | `masterdata` | `<Title>.md` | `class` (`contact` \| `asset` \| `schedule`) | — | user-owned lookup values (`references/masterdata.md`); no tasks, no history |
| `dossiers/` | `dossier` | `<Title>.md` | `dossier_id` (`<PREFIX>-D<NN>`) | `active`, `archived` | curated subject map; no checkboxes, no history |

### Case Wrapper (`cases/`, `activities/`, `artifacts/`) — scalar `case_id` required

| Folder | `type:` | Filename | Additional core fields | Allowed `status:` | Notes |
|---|---|---|---|---|---|
| `cases/` | `case` | `<CASE-ID> <Title>.md` | `case_id`, scalar `dossier_id` | `open`, `active`, `blocked`, `closed` | `blocked` names blocker in `## Stand`; `closed` stays in `cases/` |
| `activities/raw/` | `document`, `transcript` | `YYYY-MM-DD <Title>.md` | `case_id`, `created`, optional `source`/`sha256` | `raw` | **no** `<CASE-ID>` filename prefix (triage before assignment); immutable except growing mail threads |
| `activities/` | `extract`, `research`, `analysis`, `note` | `<CASE-ID> YYYY-MM-DD <Title>.md` | `case_id`; evidence in `Quellen:` footer when derived | — | analogous to `knowledge/distilled/` + `note` for oral events; created only when carrying own substance |
| `artifacts/` | `artifact` | `<CASE-ID> <Title>.md` | `case_id`, optional frontmatter `sources` | `draft`, `final` | export-ready: no `<CASE-ID>` in H1, no internal wikilinks in body |

Root hubs: `+<X>.md` (`moc`), `Aufgaben <X>.md`, `Chronologie <X>.md`, and `knowledge/kb/KB Log <X>.md` (`utility`). `inbox/` holds markdown without frontmatter. `archive/` holds retired notes carrying tag `archived`.

## Navigation & The Two Hubs

Three-step `topics:` chain — each note points one level up:
- `dossiers/` and `knowledge/` → `topics: ["[[+<X>]]"]`
- `cases/` → `dossier_id: "<PREFIX>-D<NN>"`, `topics: ["[[<Dossier>]]"]`
- `activities/`, `activities/raw/`, `artifacts/` → `case_id: "<CASE-ID>"`, `topics: ["[[<CASE-ID> <Case Title>]]"]`

Add a one-line header pointer directly beneath H1 in `cases/` (`Dossier: [[<Dossier>]]`) and `activities/` (`Case: [[<CASE-ID> <Case Title>]]`) for quick Obsidian navigation. Keep `artifacts/` bodies free of internal wikilinks.

### Case (`cases/<CASE-ID> <Title>.md`)

Fixed section order — scannable current state at the top, criteria and tasks at the bottom:

```text
# <CASE-ID> <Title>
Dossier: [[<Dossier>]]
<1–2 sentences: what this case is about>

## Stand                     2–4 sentences: current state / blocker ONLY (no chronology, no legal detail)
## Kontext & Grundlagen      why this case exists, what depends on it; links to knowledge/kb/ & masterdata/
## Log                       hand-maintained, newest first: - YYYY-MM-DD — **<Type>** [[Link]] — outcome
## Ergebnisse                links to artifacts/ and KB/distilled notes produced by this case (optional)
## Ziel & Abschlusskriterien numbered list (1., 2., …) — NEVER Markdown checkboxes (- [ ])
## Aufgaben                  newest tasks FIRST; only tasks belonging to this case
```

### Dossier (`dossiers/<Title>.md`)

Slim curated subject map — **no** `## Stand` and **no** `## Aufgaben` heading (a dossier carries no checkboxes):

```text
# <Dossier Title>
<2–4 sentences: what this subject covers and its general aim>

## Fälle                     hand-maintained ### Aktiv / ### Abgeschlossen lists (completeness-checked)
## Grundlagenwissen          curated links to knowledge/kb/, knowledge/distilled/ & masterdata/ (may stay empty)
## Dokumente                 key baseline documents only (appraisal, will, contract — never routine letters)
```

## Hard Rules

1. **Human review gate:** Agent-created or agent-edited `fact` notes in `knowledge/kb/` always land as `status: draft` — even when updating a `reviewed` note. Only explicit user approval sets `status: reviewed` + `reviewed_on:`. Log every `kb/` change in `KB Log <X>.md`.
2. **Evidence lives in `Quellen:` (not duplicated in frontmatter):** `fact`, `extract`, `research`, and `analysis` list their sources once in a trailing `Quellen:` footer (indexed by backlinks — no bloated `sources:` frontmatter array). Only export-ready `artifacts/` keep optional frontmatter `sources:`.
3. **Originals stay in place & stay verbatim:** Never edit `raw` evidence to "correct" it (exception: extending a growing email thread from a complete newer export — `references/correspondence.md`). Record `source:` relative to the original storage root (never absolute) and `sha256:` when known.
4. **Brake on note inflation:** Do not create a separate `activities/` summary for a routine two-line email in `activities/raw/` — one line in the case's `## Log` is enough. Only multi-message/substantive threads or reports earn an `extract` in `activities/`.
5. **Master data belong to the user:** Cite `knowledge/masterdata/` by link; never copy values into `## Stand` and never rewrite a user value without instruction. No procedures, tasks or history in `masterdata/`.
6. **No tasks outside `cases/` `## Aufgaben`:** Dossiers, `masterdata/`, documents and `## Ziel & Abschlusskriterien` carry zero checkboxes (`- [ ]`). Scope `Aufgaben <X>.md` strictly to `cases/`.
7. **Verify claims against primary evidence:** Never carry a document-existence claim (receipt, notice, delivery date) or legal citation from curated prose into a letter without checking `raw/` or the current primary text (`gesetze-im-internet` for German federal law). Recompute numeric criticisms programmatically before sending.
8. **Archive isolation:** Pass `exclude_paths: ["archive/"]` in TurboVault `search`; read `archive/` only on explicit request. Zero active notes may link into `archive/`. Closed cases stay in `cases/` so KB `Quellen:` links into `activities/raw/` never break.
9. **No empty class folders & no duplicate basenames:** A folder appears with its first note. Basenames must be unique vault-wide (case-insensitive).

## Workflows

| Need | Reference |
|---|---|
| Triage `inbox/`, route `knowledge/` vs. `activities/`, compile `raw → distilled → fact` | `references/triage.md` |
| Write, edit or classify `knowledge/masterdata/`; separate lookup from procedure | `references/masterdata.md` |
| File mail (export, pasted text or mailbox pull), draft letters, verify authority channels | `references/correspondence.md` |
| Close or reopen a case, propagate knowledge changes | `references/close-case.md` |
| Supersede notes, archive retired items, verify isolation | `references/archive.md` |
| Run `check.py`, TurboVault SQL checks, and link-health gates | `references/validate.md` |
| Set up a new `dossier-project` | `references/init-project.md` |
| Adopt a `flat` project or migrate a `dossier-project` `0.x` project to `1.0` | `references/migrate-existing-project.md` |
| Retrieve candidates, inspect typed link chains or calibrate search | `references/search.md` |

Templates live in `assets/`. Read the matching template before creating a note.

## Verification

Run `scripts/check.py` (read-only, offline) and TurboVault checks:

```bash
python3 scripts/check.py --report <vault>/projects/<x>
python3 scripts/check.py --audit  <vault>/projects/<x>
```

After changing any script or template, run `python3 scripts/selftest.py`.

- `--report` exits `0`: folder/type/status matrix, `dossier_id` / `case_id` & filename prefixes, `masterdata` `class:`, review gate, `Quellen:` presence, zero checkboxes in `dossiers/`/`masterdata/`/`## Ziel & Abschlusskriterien`, export-ready `artifacts/`, Case `## Log` and Dossier `## Fälle` completeness, `archive/` isolation, and vault-wide unique basenames.
- `--audit` reviewed: `blocked` cases name blockers, `fact` notes in `draft`/`disputed` surfaced, task hub scoped to `cases/`, `case_prefix` declared in `AGENTS.md`.
- Link health checked separately via TurboVault `graph_report(kind="broken_links")` (compare `(source_file, target)` pairs before/after moves) plus raw-text sweep for old basenames.
