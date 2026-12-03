# Dossier & Case Workflow (Dossiers & Case Knowledge)

Use this reference when maintaining **Dossiers** (`dossiers/`), opening, logging, promoting from, blocking, closing, or reopening a **Case** (`cases/`, `cases/activities/`, `cases/artifacts/`).

## 1. Dossiers (`dossiers/<Title>.md`)

A dossier is a slim, curated **N:M subject map** for a long-lived subject area (estate, house, lease, care, health). Dossiers carry **no `dossier_id:`**, **no `case_id:`**, **no `## Status`/`## Stand`**, **zero Markdown checkboxes**, and **no history**.

```text
# <Dossier Title>
<2–4 sentences: what this subject covers and its general aim>

## Cases / ## Fälle                              ### Active / ### Aktiv & ### Closed / ### Abgeschlossen
## Reference Knowledge / ## Grundlagenwissen     N:M curated links to knowledge/facts/, sources/derived/ & masterdata/
## Key Documents / ## Dokumente                  Key baseline documents only (appraisal, will, deed, contract)
```

- **N:M membership:** A single case may belong to **one or multiple dossiers** (e.g. a land-registry correction belonging to both *Estate* and *House*), and a single timeless `fact` or baseline document may be linked from multiple dossiers' `## Reference Knowledge` / `## Grundlagenwissen` or `## Key Documents` / `## Dokumente`.
- **Retiring a dossier (`status: archived`):** When a subject area is permanently closed, set `status: archived` and move it under an *Archived Dossiers* subsection in `+<X>.md`. **Keep the note inside `dossiers/`** whenever any closed case in `cases/` still links to it via `topics:` (preserving closed-case links without violating `archive/` zero-inbound-links isolation). Move a retired dossier to `archive/` only when `get_links(dossier_path, direction="incoming")` returns zero links.

## 2. Opening a Case

1. Check `AGENTS.md` for `case_prefix` (e.g. `ERBDI`) and find the next unused sequential ID via flat SQL (always filter `AND type = 'case'` inside `cases/`):
   ```sql
   SELECT case_id, path FROM files
   WHERE path LIKE 'projects/<x>/cases/%'
     AND path NOT LIKE 'projects/<x>/archive/%'
     AND type = 'case'
   ORDER BY case_id
   ```
2. Create `cases/<CASE-ID> <Title>.md` from `assets/template-case.md`:
   - Set `type: case`, scalar `case_id: "<CASE-ID>"`, `status: draft` or `status: open`, and **no `dossier_id:`**:
     - `draft` — parked, unprioritized backlog idea or bookmark. Zero deliverables started and **zero `- [ ]` checkboxes** in `## Tasks` / `## Aufgaben` (keeps `Tasks`/`Aufgaben <X>.md` clean).
     - `open` — accepted, committed case ready to start.
   - If `dossiers` is enabled, set `topics:` to **≥1 dossier wikilink** and mirror it directly beneath H1 (`Dossier: [[<Dossier>]]` or `Dossiers: [[<Dossier 1>]], [[<Dossier 2>]]`). Otherwise use `topics: ["[[+<X>]]"]` and omit dossier pointers — technical/research projects do not need artificial dossiers.
   - Quote every YAML scalar containing `: ` (including `description:`).
3. Define concrete **Goal & Acceptance Criteria** (`## Goal & Acceptance Criteria` / `## Ziel & Abschlusskriterien`) using a **numbered list (`1.`, `2.`, …)** — **never** Markdown checkboxes (`- [ ]`), so the Obsidian Tasks plugin does not capture criteria as tasks.
4. Add the case under `### Draft` / `### Entwürfe` (`status: draft`) or `### Active` / `### Aktiv` (`status: open | active | blocked`) in **each linked dossier's** `## Cases` / `## Fälle` (and in `+<X>.md` under `### Draft Cases` / `### Entwürfe` or `### Active Cases` / `### Aktive Fälle` if cases are surfaced there).
5. When `backlog` is enabled and the case is `open` (or moves from `draft` to `open`/`active`), create its Backlog milestone (`backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`, see `references/backlog.md`).

### Case Anatomy (`cases/<CASE-ID> <Title>.md` — Slim Aggregation Hub)

Keep every case file **concise as an MoC/aggregation hub** — what the matter is, current status, acceptance criteria, links (`## Log`, `## Deliverables`), and tasks. Never dump detailed analyses, contract reviews, or long narratives into the case body; put detailed working material in `cases/activities/` or `cases/artifacts/` and link it here.

```text
# <CASE-ID> <Title>
Dossier: [[<Dossier>]]   (only when enabled; or Dossiers: [[<Dossier 1>]], [[<Dossier 2>]])
<1–2 sentences: what this case is about>

## Status / ## Stand                           2–4 sentences: current state / blocker ONLY (no chronology, no detail)
## Context & Foundations / ## Kontext & Grundlagen  brief pointer to why it exists; links to knowledge/ & sources/
## Log                                         hand-maintained, newest first: - YYYY-MM-DD — **<Type>** [[Link]] — outcome
## Deliverables / ## Ergebnisse                links to cases/artifacts/ and knowledge/ notes produced by this case
## Goal & Acceptance Criteria / ## Ziel & Abschlusskriterien   numbered list (1., 2., …) — NEVER checkboxes
## Tasks / ## Aufgaben                         optional link to case milestone or generated digest; no task copies or checkboxes
```

## 3. Working on a Case (`sources/raw/communication/`, `cases/activities/`, `cases/artifacts/`)

Every file across `cases/` (`cases/*.md`, `cases/activities/`, `cases/artifacts/`) and `sources/raw/communication/` MUST carry scalar `case_id: "<CASE-ID>"` (and **never** `dossier_id:`). Child files set `topics: ["[[<CASE-ID> <Case Title>]]"]` (omitting `[[+<X>]]` and dossiers).

- **Starting work (`open` → `active`):** Set `status: active` + `updated:`, keep the entry under `### Active` / `### Aktiv` in each linked dossier (it already sits there alongside `open`) and refresh its inline status marker in the dossier line; the first substantive work earns a `## Log` entry.
- **Case communication (`sources/raw/communication/`):** Immutable arrived `.eml` threads (`references/correspondence.md`), phone/meeting transcripts, chat logs, or faxes belonging to this case. Named `YYYY-MM-DD <Title>.md` (**no** `<CASE-ID>` filename prefix; `type: document | transcript`, `status: raw | incomplete`, scalar `case_id:`, scalar `source`, opt `sha256`). Originals stay permanently in place — never move them on close. Routine two-line emails stay in the mailbox and earn only a single bullet in `cases/<ID>.md` `## Log`.
- **DMS / research documents obtained during a case:** Contracts, amendments, appraisals, deeds, and notices go straight to `sources/raw/documents/` (no `case_id:`) and are linked from the case's `## Log` / `## Context`.
- **Derived case activities (`cases/activities/`):** Named `<CASE-ID> YYYY-MM-DD <Title>.md` (`case_id:`, `type: extract | research | analysis | note`, `status: current | superseded`, optional `superseded_by`), with a one-line `Case: [[<CASE-ID> <Case Title>]]` pointer directly under H1 and body `## Citations` / `## Quellen` when derived.
  - **Brake on note inflation:** Routine one-line happenings earn a single bullet in `cases/<ID>.md` `## Log`, not a separate `cases/activities/` note.
  - **Grounding on decision-bearing analyses:** `analysis` and `research` notes follow the same anti-*bare assertion* grounding and passage-anchor rules as `sources/derived/`; run Tier-2 grounding verification (`references/verify-and-lint.md`) when they feed an `artifact` or KB promotion (or when configured in `AGENTS.md`).
- **Case deliverables (`cases/artifacts/`):** Named `<CASE-ID> <Title>.md` (`type: artifact`, `case_id:`, `status: draft | reviewed | final | superseded`, `reviewed_on:` when `reviewed`, optional `superseded_by:`). Examples: letter drafts, formal requests, memos.
  - **Draft-free filenames:** Never embed `Draft`, `Entwurf`, `WIP`, or `Final` in `cases/artifacts/` filenames — lifecycle state lives solely in YAML `status:`.
  - Keep `<CASE-ID>` in the filename and omit it from the body H1 heading (`# <Title>`).
  - Place uniform body `## Citations` / `## Quellen` with Obsidian `[[Wikilinks]]` at the bottom of the body so copying/exporting an external letter or email simply omits the trailing citation block while preserving full `get_links` traceability inside the vault.
  - Run a Tier-2 grounding check (`references/verify-and-lint.md`, `mode: grounding`) before `draft → reviewed` and before external dispatch.
- **Blocker discipline (`status: blocked`):** Whenever a case is `blocked`, `## Status` / `## Stand` must name the concrete blocker and since when.
- **Zero operative checkboxes throughout vault notes:** All operative tasks live in `backlog/` and are edited via the `backlog` CLI. Keep zero `- [ ]` checkboxes in case hubs as well as `dossiers/`, `sources/`, `knowledge/`, activities, artifacts, and acceptance criteria; link the case milestone or generated task digest instead.

## 4. Hand-Maintained Case `## Log` & Completeness Checks

`## Log` is hand-maintained, **newest first**:
`- YYYY-MM-DD — **<Type>** [[Link]] — outcome` (types: `Document`, `Transcript`, `Extract`, `Research`, `Analysis`, `Note`, `Artifact`; one-line events without a separate file are allowed). Never auto-overwrite `## Log` or dossier `## Cases` / `## Fälle`.

Verify completeness whenever touching a case:
1. **Case → Child coverage and Child → Case backlinks:** Query `SELECT path FROM files WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND case_id = '<ID>' AND type != 'case'` and compare every returned path with `get_links(case_path, direction="outgoing")` to verify the hub lists its children. Separately compare the expected child paths with `get_links(case_path, direction="incoming")` and inspect each missing child's case pointer or `topics:`. Outgoing links prove hub coverage, not child backlinks; report these as separate checks and do not claim completeness from a hand-picked artifact list.
2. **Case ↔ Dossier (N:M; only when `dossiers` is enabled):** Compare the dossier wikilinks in the case's frontmatter `topics:` against `{p in get_links(case_path, direction="incoming") if p starts with "projects/<x>/dossiers/"}` — every declared dossier must list the case under `## Cases` / `## Fälle`, and vice versa. `get_links` proves only that the dossier links the case *somewhere in its body*: confirm the entry actually sits under `## Cases` / `## Fälle` via a section-scoped `read_note(heading_equals:)` (case-sensitive) — a case cited in dossier prose passes the link check while the overview silently stays incomplete.

## 5. Mid-Case Promotion (`Promote to KB`)

Triggered explicitly by the user (or proposed by the agent during long-running cases) whenever a `cases/activities/` note or `artifact` yields durable knowledge:

- **Generic promotion criteria (owned by skill):**
  1. *Timeless relevance:* Useful beyond this single case.
  2. *Current-state truth only:* Verified, already-valid legal rules or property/matter facts (not unconfirmed drafts or speculative scenarios).
  3. *Grounded:* Backed by a concrete cited source (`sources/raw/`, `cases/activities/`, or primary statutory text).
- **Project-specific criteria:** Check `projects/<x>/AGENTS.md` for additional domain-specific promotion rules or exclusions.
- **Execution:** Run the **4-way Delta-Compile** (`references/ingest-and-compile.md` §5–§6 — preserving `reviewed` on pure additive confirmation, setting `draft` on substantive edits, running Tier-2 pre-review grounding check), and link new facts from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`.

## 6. Closing & Reopening a Case (`State-Delta-Compile`)

Closing asserts "this matter is settled". Run all six pre-flight checks before setting `status: closed`:

1. **Every promised record exists and is linked:** Dispatched letters and final notices sit in `sources/raw/communication/` (or `sources/raw/documents/` for standalone records); verify both Case → Child coverage and Child → Case backlinks using the full SQL-derived child set and the outgoing/incoming checks in §4.
2. **Numbered `## Goal & Acceptance Criteria` checked:** Confirm each numbered item is met — or explain in `## Status` / `## Stand` why the case is closing without it (abandoned/superseded). For skill/schema changes, check implementation and live-project rollout separately: inventory outstanding migrations, state the approved target baseline, and retain or re-link their tasks to explicit successor work before closure. Do not silently narrow rollout acceptance to skill publication; changing the accepted scope requires user approval. Run `mode: constraints` verification (`references/verify-and-lint.md`) only on demand or if required by `AGENTS.md`.
3. **Backlog tasks settled, milestone archived & `Tasks <X>.md` refreshed:** Confirm all `projects/<x>/backlog/` tasks in the case's milestone (`-m <CASE-ID>`) are `Done` (or re-linked to a successor case via `backlog task edit`), then archive the case's milestone (`backlog milestone archive "<CASE-ID> <Title>"`). Vault `cases/` carry zero `- [ ]` checkboxes; refresh `Tasks <X>.md` via `scripts/render_tasks_digest.py` + TurboVault `write_note`.
4. **Case-Close Gate-A Promotion Checklist & State-Delta-Compile:**
   - Explicitly audit every `status: current` note in `cases/activities/` (`case_id = '<CASE-ID>'`) and every `accepted`/`decided` record in `backlog/decisions/` linked to this case once against **Gate A** (`references/ingest-and-compile.md` §5) so nothing is silently skipped without adding a `promoted` status.
   - Lookup value changed (contact, asset, system, schedule, glossary)? → Update `knowledge/masterdata/` on user instruction.
   - Lasting fact, rule, or attribute emerged or changed? → Run **4-way Delta-Compile** (`references/ingest-and-compile.md` §5–§6) into `knowledge/facts/`, carrying underlying primary `sources/raw/` citations in `## Citations` / `## Quellen`.
   - Key baseline document arrived (final appraisal, deed, judgment)? → File in `sources/raw/documents/` (derive into `sources/derived/` if large) and link from `+<X>.md` / relevant dossier(s).
   - Project milestone? → Add one line to `Chronology` / `Chronologie <X>.md`.
5. **Blocker settled:** `blocked → closed` requires either third-party delivery or an explicit abandoned/superseded rationale in `## Status` / `## Stand`.
6. **Outcome stated in `## Status` / `## Stand`:** Replace working status with a tight 1–3 sentence final outcome.

### Closing Statuses (`closed` vs. `rejected`)

| Status / Mode | What `## Status` / `## Stand` states | Example |
|---|---|---|
| `closed` (**resolved**) | Concrete result, date, key figure | "Grundbuch berichtigt am 12.11.2026; Gebühren 185 € bezahlt." |
| `closed` (**superseded**) | Which case took over, from when | "Übergegangen in [[ERBDI-006 Hausverkauf]], da Verkauf und Berichtigung gemeinsam abgewickelt werden." |
| `rejected` (**abandoned / declined**) | Why deliberately rejected or not pursued | "Nicht weiterverfolgt: Kosten außer Verhältnis zum Streitwert; Anspruch verjährt 2029." |

### Closing Steps

1. Update `## Status` / `## Stand` with the final outcome and set `status: closed` (or `rejected`) + `updated:`.
2. Update `+<X>.md` (move from Active Cases to Completed Cases) and, if `dossiers/` is enabled, move the case entry from `### Active` / `### Aktiv` to `### Closed` / `### Abgeschlossen` in **each linked dossier**.
3. Add a milestone line to `Chronology` / `Chronologie <X>.md` if significant.
4. **Leave all files in place.** Never move a closed case, `cases/activities/`, `cases/artifacts/`, or `sources/raw/communication/` into `archive/` or a `closed/` folder — keeping primary sources permanently in place ensures `knowledge/facts/` `## Citations` / `## Quellen` links never break.
5. Run TurboVault-native lint checks (`references/verify-and-lint.md`).

### Reopening

If an authority or counterpart reopens a closed matter, prepend a dated line to `## Log`, update `## Status` / `## Stand` (preserving the prior closing sentence for continuity), set `status: active` (or `open` / `blocked`), and move the link back to `### Active` / `### Aktiv` in **each linked dossier's** `## Cases` / `## Fälle`.
