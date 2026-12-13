# Dossier & Case Workflow (Dossiers & Case Knowledge)

Use this reference when maintaining **Dossiers** (`dossiers/`), opening, logging, promoting from, blocking, closing, or reopening a **Case** (`cases/`, `cases/activities/`, `cases/artifacts/`), or linking ingested communication (`sources/communication/`). Tasks live in `backlog/` (see `references/backlog.md`); `sources/` and epistemic compilation belong to `project-wiki` (its `ingest-and-compile.md` reference).

## 1. Dossiers (`dossiers/<Title>.md`)

A dossier is a slim, curated **N:M subject map** for a long-lived subject area (estate, house, lease, care, health). Dossiers carry **no `dossier_id:`**, **no `case_id:`**, **no `## Status`/`## Stand`**, **zero Markdown checkboxes**, and **no history**.

```text
# <Dossier Title>
<2–4 sentences: what this subject covers and its general aim>

## Cases / ## Fälle                              ### Active / ### Aktiv, ### Draft / ### Entwürfe, ### Closed / ### Abgeschlossen
## Reference Knowledge / ## Grundlagenwissen     N:M curated links to knowledge/facts/ & masterdata/
## Key Documents / ## Dokumente                  Key baseline documents only (appraisal, will, deed, contract)
```

- **N:M membership:** A case may belong to one or several dossiers (a land-registry correction in both *Estate* and *House*). A timeless `fact` or baseline document may be linked from several dossiers.
- **Retiring a dossier (`status: archived`):** Set `status: archived` and list it under an *Archived Dossiers* subsection in `+<X>.md`. **Keep the note inside `dossiers/`** while any closed or rejected case still links it via `dossiers:`. Move it to `archive/` only when `get_links(dossier_path, direction="incoming")` returns zero links.

## 2. Opening a Case

1. Read `case_prefix` from `AGENTS.md` and find the next unused sequential ID with flat SQL (always filter `type = 'case'` inside `cases/`):
   ```sql
   SELECT case_id, path FROM files
   WHERE path LIKE '<wiki_root_prefix>cases/%'
     AND path NOT LIKE '<wiki_root_prefix>archive/%'
     AND type = 'case'
   ORDER BY case_id
   ```
2. Create `cases/<CASE-ID> <Title>.md` from `assets/template-case.md`:
   - `type: case`, scalar `case_id: "<CASE-ID>"`, `status: draft` or `status: open`, and **no `dossier_id:`**.
     - `draft` — parked, unprioritized idea. Zero deliverables and zero checkboxes.
     - `open` — accepted and committed, ready to start.
   - `dossiers:` holds **at least one dossier wikilink**, mirrored under the H1 as `Dossier: [[<Dossier>]]` or `Dossiers: [[<Dossier 1>]], [[<Dossier 2>]]`.
   - Quote every YAML scalar containing `: ` (including `description:`).
3. Write **Goal & Acceptance Criteria** as a **numbered list** (`1.`, `2.`, …). Never use `- [ ]` there.
4. Add the case under `### Draft` / `### Entwürfe` (`draft`) or `### Active` / `### Aktiv` (`open | active | blocked`) in **each linked dossier's** `## Cases` / `## Fälle`.
5. Create the case milestone when the case is `open`: `backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"` (see `references/backlog.md` §2).

### Case Anatomy (`cases/<CASE-ID> <Title>.md` — slim aggregation hub)

Keep every case file concise: what the matter is, its current status, the acceptance criteria, and links. Put detailed working material in `cases/activities/` or `cases/artifacts/` and link it here.

```text
# <CASE-ID> <Title>
Dossier: [[<Dossier>]]   (or Dossiers: [[<Dossier 1>]], [[<Dossier 2>]])
<Goal statement — same concise sentence as description:>

## Context / ## Kontext                        why this Case exists, its scope/boundary, and role in the Dossier
## Foundations / ## Grundlagen                 prose + links to knowledge/ and sources/ (incl. communication threads)
## Acceptance Criteria / ## Abschlusskriterien numbered list — NEVER checkboxes
## Timeline / ## Verlauf                       embedded Base over cases/ (Artifacts & Activities, sorted by updated DESC)
## Blocked By / ## Blockiert durch             embedded Base over backlog/tasks/ (Blocked or dependency-gated tasks + Case links)
## Tasks / ## Aufgaben                         embedded 2-tab Base over backlog/tasks/ (In Progress/Review, To Do)
## Completed Tasks / ## Erledigte Aufgaben     embedded Base over backlog/tasks/ (Done, sorted by updated_date DESC)
## Outcome / ## Ergebnis                       optional 2-line result / successor Case, added only on closed | rejected
```

## 3. Working on a Case

Every file in `cases/` (root hubs, `activities/`, `artifacts/`) carries scalar `case_id: "<CASE-ID>"` and never `dossier_id:`. Child files link back to their parent Case via `Case: [[<CASE-ID> <Case Title>]]` under H1 (artifacts may also mirror the parent Case's `dossiers:` list). `sources/` notes (including `sources/communication/`) carry **zero `case_id:`**.

- **Starting work (`open` → `active`):** Set `status: active` and `updated:`, keep the entry under `### Active` / `### Aktiv` in each linked dossier, and refresh its inline status marker. The first substantive work earns a `## Log` line.
- **Communication (`sources/communication/`):** Owned by `project-wiki` (raw ingest, zero `case_id:`, outside `.turbovault.yaml` `immutable:` so growing threads can regenerate in place). `.eml` threads (`project-wiki/references/communication-ingest.md`; case-level intake and distillation in `references/correspondence.md`), meeting or phone transcripts, chats, faxes. Named `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD <Title>.md` tolerated) with **no** `<CASE-ID>` prefix. **Mandatory Case link-on-ingest:** immediately link every ingested `sources/communication/` note from the target Case (`## Log` or `cases/activities/`), supporting 1:N Case relationships via `get_links(..., direction="incoming")`. Never move or archive them on close. Routine two-line emails stay in the mailbox and earn one `## Log` bullet.
- **DMS documents obtained during a case:** Contracts, amendments, appraisals, deeds, and notices go to `sources/documents/` via `project-wiki`'s raw ingest (zero `case_id:`) and are linked from the case `## Log` or `## Context`. Their compilation belongs to `project-wiki` (`ingest-and-compile.md`).
- **Derived case activities (`cases/activities/`):** Named `<CASE-ID> <Type> <Title>.md` (Title Case `<Type>`: `Analysis`, `Research`, `Extract`, `Digest`, `Note`; disambiguate repeated topics via a title suffix such as a sequence number or compact date `20261212`; legacy `<CASE-ID> YYYY-MM-DD <Title>.md` tolerated) (`type: analysis | research | extract | digest | note`, `status: current | superseded`, optional `superseded_by`), with a `Case: [[<CASE-ID> <Case Title>]]` line under the H1 and `## Citations` / `## Quellen` when derived (`assets/template-activity.md`). Use `digest` to consolidate several small activities or a growing email thread in one file (bumping `updated:` to the latest activity date so it surfaces at the top of `## Timeline`).
  - **Brake on inflation:** Routine one-line happenings earn one `## Log` bullet, not a separate activity note.
  - **Grounding on decision-bearing notes:** `analysis` and `research` notes that feed an artifact or a KB promotion run the Tier-2 grounding check (`project-wiki`'s `verify-and-lint.md`, mode `grounding`).
- **Case deliverables (`cases/artifacts/`):** Named `<CASE-ID> <Title>.md` (`type: artifact`, scalar `case_id`, `status: draft | reviewed | final | superseded`, `reviewed_on:` when reviewed). Examples: letter drafts, formal requests, memos.
  - Never embed `Draft`, `Entwurf`, `WIP`, or `Final` in the filename. Lifecycle state lives only in `status:`.
  - Omit `<CASE-ID>` from the body H1 and end with `## Citations` / `## Quellen`, so an exported letter can drop the citation block cleanly.
  - Run the grounding check before `draft → reviewed` and before any external dispatch.
- **Blocker discipline (`status: blocked`):** `## Status` / `## Stand` names the concrete blocker and since when.
- **Zero checkboxes outside `backlog/`:** Operative tasks live only in `backlog/`, edited through the CLI. Dossiers, case hubs, activities, artifacts, `sources/`, and acceptance criteria stay checkbox-free.

## 4. Hand-Maintained Case `## Log` & Completeness Checks

`## Log` is hand-maintained, **newest first**: `- YYYY-MM-DD — **<Type>** [[Link]] — outcome`. Types: `Document`, `Transcript`, `Extract`, `Research`, `Analysis`, `Note`, `Artifact`, `Decision`. Never auto-overwrite `## Log` or a dossier's `## Cases` / `## Fälle`.

Verify completeness whenever a case is touched. Report the following as **separate** checks:

1. **Case → Child coverage (`outgoing`):** Query `SELECT path FROM files WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND case_id = '<ID>' AND type != 'case'` and assert every child path appears in `get_links(case_path, direction="outgoing")`. The hub lists its children.
2. **Child → Case backlinks (`incoming`):** Assert every child path appears in `get_links(case_path, direction="incoming")`. For each missing child, inspect its `Case:` pointer under H1.
3. **Case ↔ Dossier (N:M):** Compare the dossier wikilinks in the case's `dossiers:` with `{p in get_links(case_path, direction="incoming") if p starts with "<wiki_root_prefix>dossiers/"}`. Every declared dossier must list the case under `## Cases` / `## Fälle`, and vice versa. Confirm the entry sits under that heading with a section-scoped `read_note(heading_equals:)` (case-sensitive): a case mentioned in dossier prose passes the link check while the overview stays incomplete.

Outgoing links prove hub coverage, not child backlinks. Do not claim completeness from a hand-picked artifact list.

## 5. Mid-Case Promotion (`Promote to KB` & Immediate Empirical Trigger)

Triggered by the user, or proposed by the agent in long-running cases, when a `cases/activities/` note or an artifact yields durable knowledge.

- **Scope criteria:** timeless relevance beyond this case, current-state truth (no unconfirmed drafts or speculation), and concrete citations (`sources/`, admissible empirical `cases/activities/`, or primary statutory text). Raw working fragments stay in `cases/activities/` until distilled or compiled through `project-wiki`.
- **Immediate empirical `Activity → KB State-Delta`:** When an empirical measurement or local inspection in `cases/activities/` meets `project-wiki`'s admissibility criteria and resolves a gap, supersedes an older estimate, or contradicts current knowledge, hand it immediately to `project-wiki`'s `State-Delta-Compile` without waiting for Case close.
- **Project criteria:** check `AGENTS.md` for additional promotion rules or exclusions.
- **Execution:** Hand the candidate and its citations to `project-wiki` (`ingest-and-compile.md`), which applies its blocker filter, compilation, grounding, and human review gate. Then link any promoted facts or masterdata from `+<X>.md` and the relevant dossier's `## Reference Knowledge` / `## Grundlagenwissen`.

## 6. Closing & Reopening a Case (`State-Delta-Compile`)

Closing asserts that the matter is settled. Run these pre-flight checks before setting a closing status:

1. **Every promised record exists and is linked:** Dispatched letters and final notices sit in `sources/communication/` (or `sources/documents/` for standalone records) and are linked from the Case. Run the Case → Child and Child → Case checks from §4 separately.
2. **Acceptance criteria checked:** Each numbered item is met, or `## Status` / `## Stand` explains why the case closes without it. For skill or schema changes, check implementation and live-project rollout separately: list outstanding migrations, name the approved target baseline, and link their tasks to explicit successor work. Changing the accepted scope requires user approval. Run `mode: constraints` (`references/verify-and-lint.md`) only on demand or when `AGENTS.md` requires it.
3. **Backlog settled and milestone archived:** All tasks in the case milestone (`-m "<CASE-ID> <Title>"`) are `Done`, or re-linked to a successor case with `backlog task edit`. Then `backlog milestone archive "<CASE-ID> <Title>"`. Refresh `Tasks <X>.md` (`references/backlog.md` §6).
4. **Readiness audit (Case Close):** Audit each `current` note in `cases/activities/` for this case, and each `decided` record in `backlog/decisions/` linked to it, once against readiness before handoff to `project-wiki`. Silent skips are not allowed. Then:
   - Lookup value changed? Update `knowledge/masterdata/` on user instruction (`project-wiki`).
   - Lasting fact or rule changed? Trigger compilation into `knowledge/` through `project-wiki`, citing permanent `sources/` evidence.
   - Key baseline document arrived (final appraisal, deed, judgment)? File it in `sources/documents/` and link it under the dossier's `## Key Documents` / `## Dokumente`.
   - Project milestone? Add one line to `Chronologie <X>.md`.
5. **Blocker settled:** `blocked → closed` needs third-party delivery, or an explicit abandoned or superseded rationale in `## Status` / `## Stand`.
6. **Outcome stated:** Replace the working status with a 1–3 sentence final outcome.

### Closing statuses (`closed` vs. `rejected`)

| Status / Mode | What `## Status` / `## Stand` states | Example |
|---|---|---|
| `closed` (**resolved**) | Concrete result, date, key figure | "Grundbuch berichtigt am 12.11.2026; Gebühren 185 € bezahlt." |
| `closed` (**superseded**) | Which case took over, from when | "Übergegangen in [[ERBDI-006 Hausverkauf]], da Verkauf und Berichtigung gemeinsam abgewickelt werden." |
| `rejected` (**abandoned / declined**) | Why deliberately not pursued | "Nicht weiterverfolgt: Kosten außer Verhältnis zum Streitwert; Anspruch verjährt 2029." |

### Closing steps

1. Update `## Status` / `## Stand` with the final outcome; set `status: closed` or `rejected` and `updated:`.
2. In `+<X>.md`, move the case from Active to Completed. In each linked dossier, move it from `### Active` / `### Aktiv` to `### Closed` / `### Abgeschlossen`.
3. Add a `Chronologie <X>.md` line if the milestone is significant.
4. **Leave all files in place.** Never move a closed or rejected case, `cases/activities/`, `cases/artifacts/`, or `sources/communication/` into `archive/`. Inbound links from `knowledge/` citations must not break.
5. Run the Dossier Workflow Lint (`references/verify-and-lint.md`) and the `project-wiki` Core Wiki Lint.

### Reopening

If an authority or counterpart reopens a matter, prepend a dated line to `## Log`, keep the prior closing sentence in `## Status` / `## Stand` for continuity, set `status: active` (or `open` / `blocked`), and move the entry back to `### Active` / `### Aktiv` in each linked dossier.
