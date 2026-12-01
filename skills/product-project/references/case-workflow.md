# Case Workflow (Case Knowledge)

Use this reference when opening, working on, promoting from, checking, or closing a case in a `product-project`.

## 1. Opening a Case

1. Check `AGENTS.md` for `case_prefix` (e.g. `PRJ`) and find the next unused sequential ID via scoped SQL (always filter `AND type = 'case'` inside `cases/`):
   ```sql
   SELECT case_id, path FROM files
   WHERE path LIKE 'projects/<x>/cases/%'
     AND path NOT LIKE 'projects/<x>/archive/%'
     AND type = 'case'
   ORDER BY case_id
   ```
2. Choose `case_kind:`:
   - `simple` — investigation, incident, compliance check, stakeholder alignment → `cases/activities/` + `cases/artifacts/`.
   - `medium` — focused design/enhancement with a single solution path where the case's `## Goal & Acceptance Criteria` serves as the requirement → `cases/product/` `CON → SPEC` (+ optional `cases/activities/` and `cases/artifacts/`), omitting `REQ` and `EVA`.
   - `complex` — full product or security solution development with competing options or formal decision gate → full `cases/product/` chain (`requirement → concept → evaluation → spec`) + optional `cases/activities/` and `cases/artifacts/`.
   - Promotion in place (`simple → medium → complex`) is always allowed by updating `case_kind:` and adding `cases/product/` notes under the same `case_id`.
3. Create `cases/<CASE-ID> <Title>.md` from `assets/template-case.md` (`type: case`, `case_id`, `case_kind`, and `status: draft` or `status: open`):
   - `draft` — parked, unprioritized backlog idea or bookmark. Zero deliverables started and **zero `- [ ]` checkboxes** in `## Tasks` / `## Aufgaben` (keeps `Tasks <X>.md` noise-free).
   - `open` — accepted, committed case queued to start; participates in active-case tracking and completeness checks.
4. Keep `cases/<CASE-ID> <Title>.md` **concise as an MoC/aggregation hub**: 2–4 sentence `## Summary` / `## Kurzfassung`, numbered **Goal & Acceptance Criteria** (`1.`, `2.`, …, **never** Markdown checkboxes `- [ ]`), `## Log`, `## Deliverables`, and `## Tasks`. Put deep investigations, design options, and specs into `cases/activities/` or `cases/product/`, never bloated inside the case body.
5. Add the case in `+<X>.md` under **Draft Cases** / **Entwürfe** (`status: draft`) or **Active Cases** / **Aktive Cases** (`status: open | active`).

## 2. Working on a Case (`sources/raw/communication/`, `cases/activities/`, `cases/artifacts/`)

Every file inside `cases/` (`cases/*.md`, `cases/activities/`, `cases/artifacts/`, `cases/product/`) and `sources/raw/communication/` MUST carry scalar `case_id: "<CASE-ID>"` in frontmatter, and child notes MUST point `topics:` directly to their case note (`topics: ["[[<CASE-ID> <Case Title>]]"]` — omitting `[[+<X>]]`). The case note acts as the local MoC (linking up to `+<X>.md`), while `case_id:` stays short for SQL queries.

- **Starting work (`open` → `active`):** Set `status: active` + `updated:`, keep the entry under **Active Cases** / **Aktive Cases** in `+<X>.md` (refreshing its inline status marker if shown), and record the first substantive work in `## Log`.
- **Case communication (`sources/raw/communication/`):** Immutable meeting/call transcripts, exported email threads, or chat logs belonging to this case. Named `YYYY-MM-DD <Title>.md` (**no** `<CASE-ID>` filename prefix; `type: document | transcript`, `status: raw | incomplete`, scalar `case_id:`, scalar `source`). Originals stay permanently in place — never move them on close so KB citations never break. **Selective mail intake:** routine two-line emails stay in the mailbox and earn only a single bullet in `cases/<ID>.md` `## Log`.
- **Baseline / DMS documents obtained during a case:** Standards, contracts, and specs go straight to `sources/raw/documents/` (no `case_id:`) and are linked from the case's `## Log`.
- **Derived case activities (`cases/activities/`):** Named `<CASE-ID> YYYY-MM-DD <Title>.md` (`case_id:`, `status: current | superseded`, optional `superseded_by`), with a one-line `Case: [[<CASE-ID> <Case Title>]]` pointer directly under H1 and body `## Citations` / `## Quellen` when derived:
  - `type: extract` — digest of a case meeting transcript or document.
  - `type: research` — targeted investigation of external docs, standards, or behavior for the case.
  - `type: analysis` — case-specific technical, architectural, or risk reasoning.
  - `type: note` — short oral alignment or decision without a raw source document.
  - **Brake on note inflation:** Routine one-line happenings earn a single bullet in `cases/<ID>.md` `## Log`, not a separate `cases/activities/` note.
  - **Grounding on decision-bearing analyses:** `analysis` and `research` notes follow the same anti-*bare assertion* grounding and passage-anchor rules as `sources/derived/`; run Tier-2 grounding verification (`references/verify-and-lint.md`) when they serve as the basis for an `artifact`, `EVA`, `SPEC`, or KB promotion (or when configured in `AGENTS.md`).
- **Case deliverables (`cases/artifacts/`):** Named `<CASE-ID> <Title>.md` (`type: artifact`, `status: draft | reviewed | final | superseded`, `case_id:`, `reviewed_on` when `reviewed`, optional `superseded_by`). Examples: risk assessment, incident memo, customer response.
  - **Draft-free filenames:** Never embed `Draft`, `Entwurf`, `WIP`, or `Final` in `cases/artifacts/` filenames — lifecycle state lives solely in YAML `status:`.
  - Keep `<CASE-ID>` in the filename and omit it from the body H1 heading (`# <Title>`).
  - Use uniform body `## Citations` / `## Quellen` with Obsidian `[[Wikilinks]]`.
  - Run a Tier-2 grounding check (`references/verify-and-lint.md`) before `draft → reviewed`.

## 3. Case Log & Completeness Check

`## Log` in `cases/<CASE-ID> <Title>.md` is a **hand-maintained bulleted list with date and note type** (`- YYYY-MM-DD — **<Type>** [[Link]] — short note`, using `Document`, `Transcript`, `Extract`, `Research`, `Analysis`, `Note`, `Artifact`, `Requirement`, `Concept`, `Evaluation`, `Spec`):

```markdown
- 2026-11-16 — **Extract** [[PRJ-001 2026-11-16 Stakeholder Alignment]] — Scope alignment; target rollout scheduled for Q1 2027.
- 2026-11-16 — **Artifact** [[PRJ-001 Migration Proposal]] — Drafted proposed rollout approach.
- 2026-09-24 — **Analysis** [[PRJ-001 2026-09-24 Dependency Surface Analysis]] — Working inventory of affected services and CI pipelines.
```

Never auto-overwrite `## Log`. Verify completeness whenever touching a case:

1. Query all active files belonging to the case:
   ```sql
   SELECT path, type, status FROM files
   WHERE path LIKE 'projects/<x>/%'
     AND path NOT LIKE 'projects/<x>/archive/%'
     AND case_id = '<CASE-ID>'
   ORDER BY path
   ```
2. Read outgoing links of `cases/<CASE-ID> <Title>.md` via `get_links(path, direction="outgoing")`.
3. If any file with `case_id = '<CASE-ID>'` (other than the case itself) is not linked in the case note (`## Log` or `## Deliverables`), **alert the user** and propose the missing link entry.

## 4. Mid-Case Promotion (`Promote to KB`)

Triggered explicitly by the user (or proposed by the agent during long-running cases) whenever an `analysis`, `research`, `artifact`, or `spec` yields durable knowledge.

- **Generic promotion criteria (owned by skill):**
  1. *Timeless relevance:* Useful beyond this single case.
  2. *Current-state truth only:* Already-valid domain rules (`scope: domain`) or already-existing solution behavior (`scope: solution`). Unimplemented target-state proposals remain in `cases/product/` until realized.
  3. *Grounded:* Backed by a concrete cited source (`sources/raw/`, `cases/activities/`, `artifact`, or `spec`).
- **Project-specific criteria:** Check `projects/<x>/AGENTS.md` for additional domain-specific promotion rules or exclusions.
- **Execution:** Run the **4-way Delta-Compile** (`references/ingest-and-compile.md` §5–§6 — preserving `reviewed` on pure additive confirmation, setting `draft` on substantive edits, running Tier-2 pre-review grounding check).

## 5. Closing a Case (`State-Delta-Compile`)

1. User confirms all **Goal & Acceptance Criteria** are satisfied and no open tasks remain undecided. Run the Constraint Satisfaction Check (`references/verify-and-lint.md`) only on demand or if required by `AGENTS.md`.
2. Run **State-Delta-Compile** for remaining unpromoted current-state changes (via 4-way Delta-Compile in `references/ingest-and-compile.md`):
   - `simple` case: read the final `artifact`, or — if no `artifact` exists — `cases/<ID>.md` (`## Summary`) plus designated closing `analysis`. Ignore routine `extract`/`note` chatter unless explicitly cited.
   - `complex` case: triggered once `spec.implementation_status: implemented` (`references/product-chain.md` §5).
   - Also check briefly whether any timeless `scope: domain` insights remain unpromoted.
3. Update `## Summary` with the final outcome and set `status: done` (or `rejected` — `references/archive-and-revise.md`).
4. Move the case entry in `+<X>.md` from **Active Cases** to **Completed Cases** (keep all files in place so KB citations into `sources/raw/communication/` never break; no `closed/` folder).
5. Add a milestone line to `Chronology <X>.md` if significant.
