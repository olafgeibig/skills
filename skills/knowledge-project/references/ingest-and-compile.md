# Ingest, Derive, and Compile (Sources & Knowledge)

Use this reference when triaging `inbox/`, routing quick facts, ingesting immutable `sources/raw/` evidence, deriving `sources/derived/`, or compiling **Knowledge** (`knowledge/facts/` `fact`). Notes under `sources/raw/{documents, articles, papers}/`, `sources/derived/`, and `knowledge/` carry **no `case_id`**, **no `dossier_id`**, and **no `scope`**. Only `sources/raw/communication/` carries scalar `case_id:`.

For user-owned lookup data (`knowledge/masterdata/`), load `references/masterdata.md`. For case-bound work (`cases/`), load `references/case-and-dossier-workflow.md`. For email/letter filing, load `references/correspondence.md`.

## 1. Triage & Intake Routing

Quick captures or unprocessed drops land in `inbox/` without frontmatter. Route each item using this table (leave in `inbox/` if unsure):

| Input kind | Destination | Rule |
|---|---|---|
| Pure external pointer / bookmark | `Bookmarks <X>.md` | Append link and remove inbox item |
| Stable user-owned lookup data (contact, asset, system, upcoming schedule, glossary) | `knowledge/masterdata/` | `type: masterdata`, `class: contact \| asset \| system \| schedule \| glossary`; omit `status:`, zero checkboxes (`references/masterdata.md`) |
| DMS-backed record (contract, amendment, deed, official notice, invoice, appraisal, report) | `sources/raw/documents/` (`YYYY-MM-DD <Title>.md`) | **No `case_id`**; stays permanently in place even when obtained during a case — link it from the case and relevant dossier(s) |
| Web article, blog post, online doc, converted GitHub README | `sources/raw/articles/` (`YYYY-MM-DD <Title>.md`) | **No `case_id`**; stays outside DMS record storage |
| Scientific paper, study, e-book, external research PDF | `sources/raw/papers/` (`YYYY-MM-DD <Title>.md`) | **No `case_id`**; URL/research store kept separate from DMS records |
| Substantive case communication (`.eml` thread, phone/meeting transcript, chat log, arrived fax/letter thread) | `sources/raw/communication/` (`YYYY-MM-DD <Title>.md`, NO `<CASE-ID>` prefix) | **Scalar `case_id` required**; stays permanently in place (never moved on close). Routine two-line emails stay in the mailbox + 1 bullet in `cases/<ID>.md` `## Log` |
| Short oral case event or brief case decision (no raw file) | `cases/activities/` (`<CASE-ID> YYYY-MM-DD <Title>.md`, `type: note`) | Or single bullet in `cases/<ID>.md` `## Log` if trivial (brake on note inflation) |
| Very large or unstructured source feeding multiple topics (long appraisal, contract, deed, multi-source legal analysis) | `sources/raw/` → `sources/derived/` (`extract \| research \| analysis`) → `knowledge/facts/` | Use `derived/` only when an intermediate extract or cross-source `analysis` adds real value — never duplicate 1:1 into `knowledge/facts/` |
| Structured timeless primary source (concise notice, statutory rule, short authoritative text) | `sources/raw/` → `knowledge/facts/` (direct, topic-first) | **Default path:** compile directly into thematic `fact` notes without a redundant `derived/` wrapper |
| Timeless legal/factual research conducted during a case | Directly into `knowledge/facts/` (`fact`, or `sources/derived/` `research` if multi-source/large) | Link from the case and relevant dossier(s) rather than isolating timeless knowledge inside a finite case |
| New bounded matter that can close | `cases/<CASE-ID> <Title>.md` | Link to `+<X>.md`; require ≥1 dossier only when the dossiers module is enabled (`references/case-and-dossier-workflow.md`) |
| New never-ending subject area | `dossiers/<Title>.md` when enabled | Confirm the dossiers module in `AGENTS.md` before creating a dossier hub; otherwise maintain navigation through the project MoC (`references/case-and-dossier-workflow.md`) |

## 2. Quick Facts from the User & Reclassifying a Note

### Quick Fact Routing

| Shape | Target |
|---|---|
| Lookup value others cite (address, file number, channel, account, upcoming date) | `knowledge/masterdata/` (`references/masterdata.md`) |
| Lasting rule, legal finding, or verified property/estate fact | `knowledge/facts/` (`type: fact`, `status: draft`) + `Knowledge <X>.base` |
| Current status or blocker of a case | `## Status` / `## Stand` of that case (2–4 sentences) |
| Short happening with no document | One line in that case's `## Log` (or `cases/activities/` `type: note` only if substantive) |
| Task | Vault-hosted `projects/<x>/backlog/` via the `backlog` CLI, linked to its case; use `maintenance` only for qualifying small housekeeping fixes (`references/backlog.md`). Refresh the read-only task digest after changes. |

### Reclassifying a Note

1. Update `type:`, `status:`, headings, `case_id:` (add/remove), and `topics:` in the same visit. Quote any YAML scalar containing `: `.
2. Move with TurboVault `move_note` (rename if the target folder's filename prefix rule differs).
3. Update the parent case's `## Log` / `## Deliverables` (`## Ergebnisse`) or dossier(s)' `## Cases` (`## Fälle`), repair any HeadingRefs or renamed links (raw-text sweep for old basename), and run TurboVault-native lint + `graph_report(kind="broken_links")` (`references/verify-and-lint.md`).

## 3. Step 1 — Ingest Raw (`sources/raw/`)

- Use `assets/template-document.md` (`type: document` or `type: transcript`, `status: raw`).
- Name with a date prefix: `YYYY-MM-DD <Short Title>.md` (date **on** the document or recording, not scan date; record receipt/delivery separately in the case). `sources/raw/communication/` never carries a `<CASE-ID>` filename prefix.
- **Route to the right `sources/raw/` subfolder:**
  - `documents/` — DMS-backed records (contracts, deeds, official notices, invoices, appraisals, medical reports; **no `case_id:`**).
  - `articles/` — web articles, blog posts, online docs converted to Markdown (**no `case_id:`**).
  - `papers/` — scientific papers, studies, e-books kept outside DMS search (**no `case_id:`**).
  - `communication/` — email threads, phone/meeting transcripts, chats, faxes (**scalar `case_id:` required**, `topics: ["[[<CASE-ID> <Case Title>]]"]`). Public lectures/podcasts belong in `articles/` or `documents/`, not `communication/`.
- **File held?** Copy into the project's original store (`cp -n`), compute `shasum -a 256`, and record relative `source:` (never absolute; quote if containing `: `) and `sha256:`. If the user points to "the newest file in Downloads", verify content before converting.
- **`.eml` export:** Follow `references/correspondence.md` (`scripts/eml_to_md.py`, SHA-256 attachment matching, thread extension, selective mail intake).
- **Pasted text:** No file, no checksum; record `source:` as quoted prose naming where the original lives.
- **Normalise surface only:** Keep body verbatim; check evidentiary marks (seal, signature, certification) from the image, not just OCR text; render document checkboxes (forms, questionnaires) as `☐`/`☑`/`☒` glyphs — never Markdown `- [x]` task syntax, which `query_tasks` surfaces and `raw/` immutability then forbids fixing; link attachments only on matching SHA-256.
- **Immutable & zero processing flags:** Never edit a `raw` note after ingest (only exception: extending a growing email thread from a complete newer `.eml` export). Never add processing flags to raw frontmatter — discover unprocessed `documents/`, `articles/`, and `papers/` sources via `get_links(raw_path, direction="incoming")`.
- **Incomplete / truncated / paywall source guard:** Never compile `knowledge/facts/` notes from incomplete scans, missing email attachments (`references/correspondence.md`), paywalled web captures, or truncated extracts. Set `status: incomplete` at ingest, add a top warning, and request the complete original.

## 4. Step 2 — Derive (`sources/derived/`, Only When Needed)

Skip `sources/derived/` by default whenever a structured raw source compiles directly into topic-oriented `knowledge/facts/` notes without losing traceability. Create a `sources/derived/` note **only** for:
- Very large or unstructured primary sources (long appraisals, deeds, contracts, multi-topic legal research) feeding multiple topics; or
- Cross-source syntheses and comparisons (`type: analysis`).

- Use `assets/template-derived.md` (`type: extract | research | analysis`, `status: current`, `as_of: YYYY-MM-DD`, no `case_id:`, no `dossier_id:`, optional `superseded_by:`).
- Filename: `YYYY-MM-DD <Title>.md` *(or `<Title>.md` for timeless topic analyses)*.
- Record provenance in body `## Citations` (English) / `## Quellen` (German) at the bottom of the body (above any optional `Topics:` footer):
  ```markdown
  ## Quellen

  - [[2026-04-12 Grundbuchauszug Weidenbruch 22]] — Abt. II, S. 3, "Auflassungsvormerkung ..."
  - [GNotKG KV 14110](https://www.gesetze-im-internet.de/gnotkg/anlage_1.html) — Befreiungsfrist 2 Jahre ab Erbfall
  ```
- **Secondary evidence status:** `sources/derived/` is derived work product, not primary evidence — critical facts, dates, figures, and statutory clauses still trace back to `sources/raw/` or primary URLs.
- **Why Obsidian `[[Wikilinks]]`:** They keep frontmatter slim, preserve Obsidian auto-rename and filename spaces, and resolve to full vault-relative paths via TurboVault `get_links`. (Do not force `%20`-encoded relative Markdown paths for TurboVault `4.1.0` OKF v0.1 `parse_citations` regex compatibility.)
- **Grounding & anchor rule:** Every substantive claim must trace to a source in `## Citations` / `## Quellen`. Section, page, timestamp, or short verbatim quote anchors are **mandatory** when citing large or multi-section raw sources and optional only for short atomic notes. Separate verified facts from assumptions; never inject ungrounded parametric knowledge.
- **Proactive pre-close superseding check:** Before finalizing a new `sources/derived/` note, search `sources/derived/` (`exclude_paths: ["archive/"]`). If it replaces an older note, set the older note to `status: superseded` + `superseded_by: "[[...]]"`, then call `get_links(old_path, direction="incoming")` and flag every dependent active `knowledge/facts/` `fact` as `status: stale`.
- For dense or high-stakes sources, optionally run a Tier-2 grounding check (`references/verify-and-lint.md`).

## 5. Step 3 — Two-Gate Promotion, Absorb Check & 4-Way Delta-Compile into `knowledge/facts/`

**Gate A — Promotion Criteria (`cases/activities/` or `backlog/decisions/` → `knowledge/facts/` `status: draft`):**
- **Explicit Blocker Criteria (do NOT promote if any holds):**
  1. *Counterfactual fail (case-bound):* Only relevant while this single case is open (specific deadline, one-off tactic, transient status).
  2. *Unimplemented plan / open hypothesis:* Exploratory option, unresolved trade-off, or planned change not yet decided or implemented.
  3. *Weak / unverified source:* Backed only by an `incomplete`/truncated capture, hearsay, or an ungrounded assumption.
  4. *Unsettled draft without stable sub-facts:* Active dispute or draft under flux where no concrete figures/facts are yet usable.
- **Provisional promotion & temporal in-place updates (no `intermediate` status, no inline claim ledger):** Useful concrete intermediate facts from evolving documents (e.g., measured areas or preliminary valuation from a draft appraisal) enter `knowledge/facts/` as `status: draft` with an explicit provisional caveat (*"preliminary per draft YYYY-MM-DD; final version pending"*) and citation to the draft in `sources/raw/`. Because `status: reviewed` certifies *source faithfulness* (not that the real-world affair is permanently closed), a properly caveated provisional fact **should pass Gate B to `status: reviewed`** to keep the Review Queue clean. When the final version of the same source arrives, 4-way Delta-Compile updates the fact **in place** (current-state-only body, resetting `status: draft` for re-review; full history stays in immutable `sources/raw/` and Case `## Log`). Reserve `status: disputed` / `### CTR-xx` strictly for simultaneous multi-source conflicts or ambiguous supersession.
- **`backlog/decisions/` split (`decided` vs. `implemented`):** Normative principles/conventions compile at `accepted`/`decided`; realized system/skill behavior compiles only when the implementing Backlog task reaches `Done`.
- **Primary-evidence carry-over:** Always carry underlying primary `sources/raw/` citations into `## Citations` / `## Quellen` alongside any secondary `cases/activities/` or `backlog/decisions/` link.

**Mandatory SQL-first absorb/duplicate check before writing:** Scan all existing `fact` titles and descriptions first (higher semantic recall for synonyms and DE/EN mixes than lexical `find_similar` alone):

```sql
SELECT path, description, status, as_of FROM files
WHERE path LIKE 'projects/<x>/knowledge/facts/%'
  AND path NOT LIKE 'projects/<x>/archive/%'
  AND type = 'fact'
ORDER BY path
```

Supplement with `search(query=..., exclude_paths=["archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])` and `find_similar` once `knowledge/facts/` exceeds ~60–80 notes.

Decompose source insights into atomic, explicit, verifiable claims and map them onto **topic/concept/rule/property** `fact` notes (never 1:1 source summaries):

- **Topic-first, absorb-first & plain `type: fact` synthesis hubs:** Create a new `fact` note only for a central concept, rule, or component — default on overlap is **enriching an existing topic `fact`**. Higher-abstraction overview/synthesis notes over a dense cluster stay plain **`type: fact`** notes (no `type: moc` inside `knowledge/facts/`, no subtype), navigated via `+<X>.md` → Hub Fact → Detail Facts. Propose creating a synthesis `fact` or splitting a dense `fact` when a `+<X>.md` section exceeds ~7–10 `fact` links, ~4–5 `fact` notes form a tight cluster, or a single `fact` exceeds ~150–200 lines / > 8 `### CLM-xx`.
- **Canonicalize aliases & bundle companion sources:** Check synonyms/aliases across existing `fact` notes before creating a new file so different terms aggregate into one canonical note; compile companion sources together.

Reconcile each atomic claim against existing `fact` notes:

1. **Confirm (Satisfied, body unchanged):** Append source to `## Citations` / `## Quellen`, bump `as_of:`, **keep `status: reviewed` and `reviewed_on:` untouched**.
2. **Expand / Refine:** Rewrite body in place to current state only, update `## Citations` / `## Quellen` and `as_of:`, reset `status: draft` and clear `reviewed_on:`.
3. **Contradict (Refuted):** Never silently overwrite a `reviewed` fact.
   - **Whole-note or non-anchored conflict:** Set `status: disputed`, add the conflicting source to `## Citations` / `## Quellen`, insert the conflict callout directly under H1, and surface to the user:
     ```markdown
     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth?
     ```
   - **Scoped claim conflict (on opt-in `### CLM-xx <Short Title>` notes):** When only a subset of claims is contested while sibling claims remain verified, preserve `status: reviewed` + `reviewed_on:`, increment integer `open_contradictions:` in frontmatter, add `### CTR-xx <Short Title>` under `## Contradictions` / `## Widersprüche` with the conflict callout referencing `CLM-xx`, and surface to the user.
4. **New (Unknown):** Create from `assets/template-fact.md` (`status: draft`, no `scope:`, no `dossier_id:`, body `## Citations` / `## Quellen`), link from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`.

*(If `projects/<x>/AGENTS.md` explicitly opts into `KB Log <X>.md`, append a dated entry for each compile/verification step; otherwise root `Knowledge <X>.base` + TurboVault `audit_log` / Git track changes.)*

- **Cross-layer fan-out after any fact correction:** Updating a canonical `fact` is not complete until the corrected state propagates to every dependent current-state layer: other `fact` notes citing the claim (their `description:`, summary, `CLM` sections, `## Citations` / `## Quellen`), `dossiers/` link descriptions, `+<X>.md` MoC entries, active `cases/` (`## Status` / `## Stand`), and active `cases/activities/` / `cases/artifacts/` that restate the current value. Correct affected Backlog task descriptions and criteria through the `backlog` CLI, then regenerate the read-only `Tasks <X>.md` digest; never restore case-local task checkboxes. Leave immutable `sources/raw/` originals and historical chronology entries in `cases/` `## Log` untouched (only clarify or link supersession if needed). Use consistent wording across updated notes; cite an explicit user clarification in `## Citations` / `## Quellen` (e.g., `User clarification (<YYYY-MM-DD>)` / `Klärung <Person> (<YYYY-MM-DD>)`). Verify the fan-out with a residual sweep for the old value (only deliberate historical mentions remain) and the standard validation checks (`query_tasks`, `graph_report`, flat SQL type integrity).

### Opt-in Claim & Contradiction Heading Anchors (`knowledge/facts/`)

For dense, high-stakes, or frequently cited `fact` notes (simple notes keep bulleted `## Facts`), structure atomic claims and scoped disputes with stable local H3 headings:

```markdown
## Facts

### CLM-01 <Short Claim Title>
Atomic, grounded claim statement...

## Contradictions   <!-- DE: ## Widersprüche -->

### CTR-01 <Short Contradiction Title>
> [!warning] Disputed (affects `CLM-01`)
> - **Existing claim:** ...
> - **Conflicting claim:** ...
```

- **ID & heading stability:** Use zero-padded ≥2-digit IDs (`CLM-01`, `CTR-01`, …) followed by a single space and concise title. IDs are **append-only** — never reuse or renumber retired `CLM-xx` or `CTR-xx` IDs. Treat cited heading titles as immutable; before any rename or note split, find all citing `HeadingRef` links via flat SQL (trailing space prevents `#CLM-01` matching `#CLM-010`):
  ```sql
  SELECT source, target FROM links
  WHERE link_type = 'HeadingRef'
    AND (target LIKE '<Fact Basename>#CLM-01 %'
      OR target LIKE '%/<Fact Basename>#CLM-01 %')
  ```
- **Targeted retrieval:** Fetch a single claim with `read_note(path=..., heading_equals="CLM-01 <Short Claim Title>", heading_level=3)` (exact, case-sensitive match).
- **Resolution lifecycle for `### CTR-xx`:** Once a human resolves a contradiction, update the affected `CLM-xx` claim to current truth, **delete** the resolved `### CTR-xx` block (preserving current-state-only body; remove `## Contradictions` / `## Widersprüche` when empty), record the user clarification in `## Citations` / `## Quellen` (and optional `KB Log <X>.md` if enabled), keep the retired `CTR-xx` ID unused, and decrement `open_contradictions:` (set `0` or omit when zero disputes remain).

**Post-compile horizontal enrichment pass:** A compile is not done until new or updated `fact` notes link **horizontally** to related `fact` and `knowledge/masterdata/` notes (inline or under `## Related` / `## Verwandte Fakten`). When adding a new topic `fact`, add concise see-also cross-links in 2–3 closely related existing `fact` notes where meaningful (adding a non-substantive see-also link under `## Related` / `## Verwandte Fakten` with zero claim/body substance change preserves `reviewed` and `reviewed_on:`).

## 6. Step 4 — Pre-Review Grounding Check & Human Approval

- Run the Tier-2 verifier subagent (`references/verify-and-lint.md`, `mode: grounding`) over new or substantively modified `draft` facts (individually or as a batch) against their `## Citations` / `## Quellen` and active `reviewed` facts **before** asking the user to approve `draft → reviewed`.
- Fix any flagged bare assertions or surface conflicts (`disputed`), present the verifier summary and `Knowledge <X>.base` (`Review Queue`) state to the user, and request explicit approval to transition `status: reviewed` and set `reviewed_on: YYYY-MM-DD` (logging in `KB Log <X>.md` only if opted in via `AGENTS.md`).
