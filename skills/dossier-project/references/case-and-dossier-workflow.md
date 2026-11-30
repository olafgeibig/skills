# Dossier & Case Workflow (Dossiers & Case Knowledge)

Use this reference when maintaining **Dossiers** (`dossiers/`), opening, logging, promoting from, blocking, closing, or reopening a **Case** (`cases/`, `activities/`, `artifacts/`).

## 1. Dossiers (`dossiers/<Title>.md`)

A dossier is a slim, curated **N:M subject map** for a long-lived subject area (estate, house, lease, care, health). Dossiers carry **no `dossier_id:`**, **no `case_id:`**, **no `## Status`/`## Stand`**, **zero Markdown checkboxes**, and **no history**.

```text
# <Dossier Title>
<2–4 sentences: what this subject covers and its general aim>

## Cases / ## Fälle                              ### Active / ### Aktiv & ### Closed / ### Abgeschlossen
## Reference Knowledge / ## Grundlagenwissen     N:M curated links to knowledge/kb/, knowledge/distilled/ & masterdata/
## Key Documents / ## Dokumente                  Key baseline documents only (appraisal, will, deed, contract)
```

- **N:M membership:** A single case may belong to **one or multiple dossiers** (e.g. a land-registry correction belonging to both *Estate* and *House*), and a single timeless `knowledge/kb/` `fact` or baseline document may be linked from multiple dossiers' `## Reference Knowledge` / `## Grundlagenwissen` or `## Key Documents` / `## Dokumente`.
- **Retiring a dossier (`status: archived`):** When a subject area is permanently closed, set `status: archived` and move it under an *Archived Dossiers* subsection in `+<X>.md`. **Keep the note inside `dossiers/`** whenever any closed case in `cases/` still links to it via `topics:` (preserving closed-case links without violating `archive/` zero-inbound-links isolation). Move a retired dossier to `archive/` only when `get_links(dossier_path, direction="incoming")` returns zero links.

## 2. Opening a Case

1. Check `AGENTS.md` for `case_prefix` (e.g. `ERBDI`) and find the next unused sequential ID via flat SQL:
   ```sql
   SELECT case_id, path FROM files
   WHERE path LIKE 'projects/<x>/cases/%'
     AND path NOT LIKE 'projects/<x>/archive/%'
   ORDER BY case_id
   ```
2. Create `cases/<CASE-ID> <Title>.md` from `assets/template-case.md`:
   - Set `type: case`, scalar `case_id: "<CASE-ID>"`, `status: draft` or `status: open`, and **no `dossier_id:`**:
     - `draft` — parked, unprioritized backlog idea or bookmark. Zero deliverables started and **zero `- [ ]` checkboxes** in `## Tasks` / `## Aufgaben` (keeps `Tasks`/`Aufgaben <X>.md` clean).
     - `open` — accepted, committed case ready to start.
   - Set `topics:` to **≥1 dossier wikilink** (e.g. `["[[Erbschaft Dieter]]"]` or `["[[Erbschaft Dieter]]", "[[Haus Dieter]]"]`) and mirror it in the one-line header pointer directly beneath H1 (`Dossier: [[<Dossier>]]` or `Dossiers: [[<Dossier 1>]], [[<Dossier 2>]]`).
   - Quote every YAML scalar containing `: ` (including `description:`).
3. Define concrete **Goal & Acceptance Criteria** (`## Goal & Acceptance Criteria` / `## Ziel & Abschlusskriterien`) using a **numbered list (`1.`, `2.`, …)** — **never** Markdown checkboxes (`- [ ]`), so the Obsidian Tasks plugin does not capture criteria as tasks.
4. Add the case under `### Draft` / `### Entwürfe` (`status: draft`) or `### Active` / `### Aktiv` (`status: open | active | blocked`) in **each linked dossier's** `## Cases` / `## Fälle` (and in `+<X>.md` under `### Draft Cases` / `### Entwürfe` or `### Active Cases` / `### Aktive Fälle` if cases are surfaced there).

### Case 6-Section Anatomy (`cases/<CASE-ID> <Title>.md`)

```text
# <CASE-ID> <Title>
Dossier: [[<Dossier>]]   (or Dossiers: [[<Dossier 1>]], [[<Dossier 2>]])
<1–2 sentences: what this case is about>

## Status / ## Stand                           2–4 sentences: current state / blocker ONLY (no chronology, no detail)
## Context & Foundations / ## Kontext & Grundlagen  why this case exists; links to knowledge/kb/ & masterdata/
## Log                                         hand-maintained, newest first: - YYYY-MM-DD — **<Type>** [[Link]] — outcome
## Deliverables / ## Ergebnisse                links to artifacts/ and KB/distilled notes produced by this case (optional)
## Goal & Acceptance Criteria / ## Ziel & Abschlusskriterien   numbered list (1., 2., …) — NEVER checkboxes
## Tasks / ## Aufgaben                         newest tasks FIRST; only tasks belonging to this case
```

## 3. Working on a Case (`activities/raw/`, `activities/`, `artifacts/`)

Every file across all 4 Case Knowledge folders (`cases/`, `activities/raw/`, `activities/`, `artifacts/`) MUST carry scalar `case_id: "<CASE-ID>"` (and **never** `dossier_id:`). Child folders set `topics: ["[[<CASE-ID> <Case Title>]]"]` (omitting `[[+<X>]]` and dossiers).

- **Starting work (`open` → `active`):** Set `status: active` + `updated:`, keep the entry under `### Active` / `### Aktiv` in each linked dossier (it already sits there alongside `open`) and refresh its inline status marker in the dossier line; the first substantive work earns a `## Log` entry.

- **Raw case inputs (`activities/raw/`):** Immutable arrived letters, `.eml` threads (`references/correspondence.md`), appraisals, or transcripts. Named `YYYY-MM-DD <Title>.md` (**no** `<CASE-ID>` filename prefix; `type: document | transcript`, `status: raw | incomplete`, `case_id:`, scalar `source`, opt `sha256`). Originals stay permanently in place — never move them on close.
- **Distilled case activities (`activities/`):** Named `<CASE-ID> YYYY-MM-DD <Title>.md` (`case_id:`, `type: extract | research | analysis | note`, `status: current | superseded`, optional `superseded_by`), with a one-line `Case: [[<CASE-ID> <Case Title>]]` pointer directly under H1 and body `## Citations` / `## Quellen` when derived.
  - **Brake on note inflation:** Routine two-line emails or one-line happenings earn a single bullet in `cases/<ID>.md` `## Log`, not a separate `activities/` note.
  - **Grounding on decision-bearing analyses:** `analysis` and `research` notes follow the same anti-*bare assertion* grounding and passage-anchor rules as `knowledge/distilled/`; run Tier-2 grounding verification (`references/verify-and-lint.md`) when they feed an `artifact` or KB promotion (or when configured in `AGENTS.md`).
- **Case deliverables (`artifacts/`):** Named `<CASE-ID> <Title>.md` (`type: artifact`, `case_id:`, `status: draft | reviewed | final | superseded`, `reviewed_on:` when `reviewed`, optional `superseded_by:`). Examples: letter drafts, formal requests, memos.
  - Keep `<CASE-ID>` in the filename and omit it from the body H1 heading (`# <Title>`).
  - Place uniform body `## Citations` / `## Quellen` with Obsidian `[[Wikilinks]]` at the bottom of the body so copying/exporting an external letter or email simply omits the trailing citation block while preserving full `get_links` traceability inside the vault.
  - Run a Tier-2 grounding check (`references/verify-and-lint.md`, `mode: grounding`) before `draft → reviewed` and before external dispatch.
- **Blocker discipline (`status: blocked`):** Whenever a case is `blocked`, `## Status` / `## Stand` must name the concrete blocker and since when.
- **Zero checkboxes outside `cases/`:** All Markdown tasks (`- [ ]`) live exclusively in `cases/<ID>.md` `## Tasks` / `## Aufgaben` (newest on top, with stable ID and action tag). Zero checkboxes in `dossiers/`, `knowledge/`, `activities/`, `artifacts/`, or `## Goal & Acceptance Criteria`.

## 4. Hand-Maintained Case `## Log` & Completeness Checks

`## Log` is hand-maintained, **newest first**:
`- YYYY-MM-DD — **<Type>** [[Link]] — outcome` (types: `Document`, `Transcript`, `Extract`, `Research`, `Analysis`, `Note`, `Artifact`; one-line events without a separate file are allowed). Never auto-overwrite `## Log` or dossier `## Cases` / `## Fälle`.

Verify completeness whenever touching a case:
1. **Child → Case:** Query `SELECT path FROM files WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND case_id = '<ID>' AND type != 'case'` and assert every returned path appears in `get_links(case_path, direction="outgoing")`.
2. **Case ↔ Dossier (N:M):** Compare the dossier wikilinks in the case's frontmatter `topics:` against `{p in get_links(case_path, direction="incoming") if p starts with "projects/<x>/dossiers/"}` — every declared dossier must list the case under `## Cases` / `## Fälle`, and vice versa. `get_links` proves only that the dossier links the case *somewhere in its body*: confirm the entry actually sits under `## Cases` / `## Fälle` via a section-scoped `read_note(heading_equals:)` (case-sensitive) — a case cited in dossier prose passes the link check while the overview silently stays incomplete.

## 5. Mid-Case Promotion (`Promote to KB`)

Triggered explicitly by the user (or proposed by the agent during long-running cases) whenever an `activities/` note or `artifact` yields durable knowledge:

- **Generic promotion criteria (owned by skill):**
  1. *Timeless relevance:* Useful beyond this single case.
  2. *Current-state truth only:* Verified, already-valid legal rules or property/matter facts (not unconfirmed drafts or speculative scenarios).
  3. *Grounded:* Backed by a concrete cited source (`activities/raw/`, `activities/`, or primary statutory text).
- **Project-specific criteria:** Check `projects/<x>/AGENTS.md` for additional domain-specific promotion rules or exclusions.
- **Execution:** Run the **4-way Delta-Compile** (`references/ingest-and-compile.md` §5–§6 — preserving `reviewed` on pure additive confirmation, setting `draft` on substantive edits, running Tier-2 pre-review grounding check, logging in `KB Log <X>.md`), and link new facts from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`.

## 6. Closing & Reopening a Case (`State-Delta-Compile`)

Closing asserts "this matter is settled". Run all six pre-flight checks before setting `status: closed`:

1. **Every promised record exists and is linked:** Dispatched letters and final notices sit in `activities/raw/` (or `knowledge/raw/` if project-wide baseline); verify Child → Case completeness (`WHERE case_id = '<ID>' AND type != 'case'` ⊆ `get_links(case_path, direction="outgoing")`).
2. **Numbered `## Goal & Acceptance Criteria` checked:** Confirm each numbered item is met — or explain in `## Status` / `## Stand` why the case is closing without it (abandoned/superseded). Run `mode: constraints` verification (`references/verify-and-lint.md`) only on demand or if required by `AGENTS.md`.
3. **`## Tasks` / `## Aufgaben` is empty:** Move any remaining task belonging to another case with its **same stable ID** into the target case (newest on top), then remove it here. Record any deliberately dropped task in `## Status` / `## Stand`.
4. **State-Delta-Compile lasting knowledge:**
   - Lookup value changed (address, account, file number, channel)? → Update `knowledge/masterdata/` on user instruction.
   - Lasting fact, legal rule, or property attribute emerged or changed? → Run **4-way Delta-Compile** (`references/ingest-and-compile.md` §5–§6) into `knowledge/kb/` (following the 4-way review gate), citing the permanent `activities/raw/` evidence in `## Citations` / `## Quellen` and logging in `KB Log <X>.md`.
   - Key baseline document arrived (final appraisal, deed, judgment)? → Distill into `knowledge/distilled/` if large and link under relevant dossier(s)' `## Key Documents` / `## Dokumente` & `## Reference Knowledge` / `## Grundlagenwissen`.
   - Project milestone? → Add one line to `Chronology` / `Chronologie <X>.md`.
5. **Blocker settled:** `blocked → closed` requires either third-party delivery or an explicit abandoned/superseded rationale in `## Status` / `## Stand`.
6. **Outcome stated in `## Status` / `## Stand`:** Replace working status with a tight 1–3 sentence final outcome.

### The Three Closing Modes (All Use `status: closed` — No `rejected` Status on Cases)

| Mode | What `## Status` / `## Stand` states | Example |
|---|---|---|
| **resolved** | Concrete result, date, key figure | "Grundbuch berichtigt am 12.11.2026; Gebühren 185 € bezahlt." |
| **abandoned** | Why not pursued and what remains | "Nicht weiterverfolgt: Kosten außer Verhältnis zum Streitwert; Anspruch verjährt 2029." |
| **superseded** | Which case took over, from when | "Übergegangen in [[ERBDI-006 Hausverkauf]], da Verkauf und Berichtigung gemeinsam abgewickelt werden." |

### Closing Steps

1. Update `## Status` / `## Stand` with the final outcome and set `status: closed` + `updated:`.
2. In **each linked dossier's** `## Cases` / `## Fälle`, move the case entry from `### Active` / `### Aktiv` to `### Closed` / `### Abgeschlossen` (and update `+<X>.md` if it lists active cases).
3. Add a milestone line to `Chronology` / `Chronologie <X>.md` if significant.
4. **Leave all files in place.** Never move a closed case or its `activities/` into `archive/` or a `closed/` folder — keeping `activities/raw/` permanently in place ensures `knowledge/kb/` `## Citations` / `## Quellen` links never break.
5. Run TurboVault-native lint checks (`references/verify-and-lint.md`).

### Reopening

If an authority or counterpart reopens a closed matter, prepend a dated line to `## Log`, update `## Status` / `## Stand` (preserving the prior closing sentence for continuity), set `status: active` (or `open` / `blocked`), and move the link back to `### Active` / `### Aktiv` in **each linked dossier's** `## Cases` / `## Fälle`.
