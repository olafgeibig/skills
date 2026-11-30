# Ingest, Distill, and Compile (Project Knowledge)

Use this reference when triaging `inbox/`, routing quick facts, ingesting immutable `raw/` evidence, distilling `knowledge/distilled/`, or compiling **Project Knowledge** (`knowledge/kb/` `fact`). Notes under `knowledge/` carry **no `case_id`**, **no `dossier_id`**, and **no `scope`**.

For user-owned lookup data (`knowledge/masterdata/`), load `references/masterdata.md`. For case-bound work (`cases/`, `activities/`, `artifacts/`), load `references/case-and-dossier-workflow.md`. For email/letter filing, load `references/correspondence.md`.

## 1. Triage & Intake Routing

Quick captures or unprocessed drops land in `inbox/` without frontmatter. Route each item using this table (leave in `inbox/` if unsure):

| Input kind | Destination | Rule |
|---|---|---|
| Pure external pointer / bookmark | `Bookmarks <X>.md` | Append link and remove inbox item |
| Stable user-owned lookup data (contact, asset, upcoming schedule) | `knowledge/masterdata/` | `type: masterdata`, `class: contact \| asset \| schedule`; omit `status:`, zero checkboxes (`references/masterdata.md`) |
| Case original (arrived letter, `.eml` thread, appraisal, transcript) | `activities/raw/` (`YYYY-MM-DD <Title>.md`, NO `<CASE-ID>` prefix) | `case_id:` required; originals stay in place permanently — never moved on close |
| Short oral case event or brief case decision (no raw file) | `activities/` (`<CASE-ID> YYYY-MM-DD <Title>.md`, `type: note`) | Or single bullet in `cases/<ID>.md` `## Log` if trivial (brake on note inflation) |
| Project-wide baseline doc (will, deed, contract, standing extract) | `knowledge/raw/` (`YYYY-MM-DD <Title>.md`, no `case_id`) | Directly on arrival (even if obtained during a case); link it from the case and relevant dossier `## Key Documents`/`## Dokumente` |
| Very large or unstructured timeless source feeding multiple topics (long appraisal, contract, deed, multi-source legal analysis) | `knowledge/raw/` → `knowledge/distilled/` (`extract \| research \| analysis`) → `knowledge/kb/` | Use `distilled/` only when an intermediate extract or cross-source `analysis` adds real value — never duplicate 1:1 into `kb/` |
| Structured timeless primary source (concise notice, statutory rule, short authoritative text) | `knowledge/raw/` → `knowledge/kb/` (direct, topic-first) | **Default path:** compile directly into thematic `kb/fact` notes without a redundant `distilled/` wrapper |
| Timeless legal/factual research conducted during a case | Directly into `knowledge/kb/` (`fact`, or `knowledge/distilled/` `research` if multi-source/large) | Link from the case and relevant dossier(s) rather than isolating timeless knowledge inside a finite case |
| New bounded matter that can close | `cases/<CASE-ID> <Title>.md` | Open case linked to ≥1 dossier (`references/case-and-dossier-workflow.md`) |
| New never-ending subject area | `dossiers/<Title>.md` | Open dossier hub (`references/case-and-dossier-workflow.md`) |

## 2. Quick Facts from the User & Reclassifying a Note

### Quick Fact Routing

| Shape | Target |
|---|---|
| Lookup value others cite (address, file number, channel, account, upcoming date) | `knowledge/masterdata/` (`references/masterdata.md`) |
| Lasting rule, legal finding, or verified property/estate fact | `knowledge/kb/` (`type: fact`, `status: draft`) + `KB Log <X>.md` |
| Current status or blocker of a case | `## Status` / `## Stand` of that case (2–4 sentences) |
| Short happening with no document | One line in that case's `## Log` (or `activities/` `type: note` only if substantive) |
| Task | `## Tasks` / `## Aufgaben` of the case it serves (newest on top) — never outside `cases/` |

### Reclassifying a Note

1. Update `type:`, `status:`, headings, `case_id:` (add/remove), and `topics:` in the same visit. Quote any YAML scalar containing `: `.
2. Move with TurboVault `move_note` (rename if the target folder's filename prefix rule differs).
3. Update the parent case's `## Log` / `## Deliverables` (`## Ergebnisse`) or dossier(s)' `## Cases` (`## Fälle`), repair any HeadingRefs or renamed links (raw-text sweep for old basename), and run TurboVault-native lint + `graph_report(kind="broken_links")` (`references/verify-and-lint.md`).

## 3. Step 1 — Ingest Raw (`knowledge/raw/` & `activities/raw/`)

- Use `assets/template-document.md` (`type: document` or `type: transcript`, `status: raw`).
- Name with a date prefix: `YYYY-MM-DD <Short Title>.md` (date **on** the document or recording, not scan date; record receipt/delivery separately in the case). `activities/raw/` never carries a `<CASE-ID>` filename prefix.
- **File held?** Copy into the project's original store (`cp -n`), compute `shasum -a 256`, and record relative `source:` (never absolute; quote if containing `: `) and `sha256:`. If the user points to "the newest file in Downloads", verify content before converting.
- **`.eml` export:** Follow `references/correspondence.md` (`scripts/eml_to_md.py`, SHA-256 attachment matching, thread extension).
- **Pasted text:** No file, no checksum; record `source:` as quoted prose naming where the original lives.
- **Normalise surface only:** Keep body verbatim; check evidentiary marks (seal, signature, certification) from the image, not just OCR text; render document checkboxes (forms, questionnaires) as `☐`/`☑`/`☒` glyphs — never Markdown `- [x]` task syntax, which the project-wide `query_tasks` sweep surfaces and `raw/` immutability then forbids fixing; link attachments only on matching SHA-256.
- **Immutable & zero processing flags:** Never edit a `raw` note after ingest (only exception: extending a growing email thread from a complete newer `.eml` export). Never add processing flags to raw frontmatter — discover unprocessed raw sources via `get_links(raw_path, direction="incoming")`.
- **Incomplete / truncated / paywall source guard:** Never compile `kb/fact` notes from incomplete scans, missing email attachments (`references/correspondence.md`), paywalled web captures, or truncated extracts. Set `status: incomplete` at ingest, add a top warning, and request the complete original.

## 4. Step 2 — Distill (`knowledge/distilled/`, Only When Needed)

Skip `knowledge/distilled/` by default whenever a structured raw source compiles directly into topic-oriented `knowledge/kb/` notes without losing traceability. Create a `knowledge/distilled/` note **only** for:
- Very large or unstructured primary sources (long appraisals, deeds, contracts, multi-topic legal research) feeding multiple topics; or
- Cross-source syntheses and comparisons (`type: analysis`).

- Use `assets/template-distilled.md` (`type: extract | research | analysis`, `status: current`, `as_of: YYYY-MM-DD`, no `case_id:`, no `dossier_id:`, optional `superseded_by:`).
- Filename: `YYYY-MM-DD <Title>.md` *(or `<Title>.md` for timeless topic analyses)*.
- Record provenance in body `## Citations` (English) / `## Quellen` (German) at the bottom of the body (above any optional `Topics:` footer):
  ```markdown
  ## Quellen

  - [[2026-04-12 Grundbuchauszug Weidenbruch 22]] — Abt. II, S. 3, "Auflassungsvormerkung ..."
  - [GNotKG KV 14110](https://www.gesetze-im-internet.de/gnotkg/anlage_1.html) — Befreiungsfrist 2 Jahre ab Erbfall
  ```
- **Why Obsidian `[[Wikilinks]]`:** They keep frontmatter slim, preserve Obsidian auto-rename and filename spaces, and resolve to full vault-relative paths via TurboVault `get_links`. (Do not force `%20`-encoded relative Markdown paths for TurboVault `4.1.0` OKF v0.1 `parse_citations` regex compatibility.)
- **Grounding & anchor rule:** Every substantive claim must trace to a source in `## Citations` / `## Quellen`. Section, page, timestamp, or short verbatim quote anchors are **mandatory** when citing large or multi-section raw sources and optional only for short atomic notes. Separate verified facts from assumptions; never inject ungrounded parametric knowledge.
- **Proactive pre-close superseding check:** Before finalizing a new `knowledge/distilled/` note, search `knowledge/distilled/` (`exclude_paths: ["archive/"]`). If it replaces an older note, set the older note to `status: superseded` + `superseded_by: "[[...]]"`, then call `get_links(old_path, direction="incoming")` and flag every dependent active `knowledge/kb/` `fact` as `status: stale` (logged in `KB Log <X>.md`).
- For dense or high-stakes sources, optionally run a Tier-2 grounding check (`references/verify-and-lint.md`).

## 5. Step 3 — Topic-First 4-Way Delta-Compile into `knowledge/kb/`

**Mandatory pre-query before writing:** Run flat single-table SQL + BM25 search:

```sql
SELECT path, status, as_of FROM files
WHERE path LIKE 'projects/<x>/knowledge/kb/%'
  AND path NOT LIKE 'projects/<x>/archive/%'
  AND type = 'fact'
ORDER BY path
```

plus `search(query=..., exclude_paths=["archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])`.

Decompose source insights into atomic, explicit, verifiable claims and map them onto **topic/concept/rule/property** `fact` notes (never 1:1 source summaries):

- **Topic-first & page threshold:** Create a new `fact` note only for a central concept, legal rule, or recurring property/estate topic — never for passing mentions. Default on overlap is **enriching an existing topic `fact`**.
- **Canonicalize aliases & bundle companion sources:** Check synonyms/aliases across existing `fact` notes before creating a new file so different terms aggregate into one canonical note; compile companion sources together.

Reconcile each atomic claim against existing `fact` notes:

1. **Confirm (Satisfied, body unchanged):** Append source to `## Citations` / `## Quellen`, bump `as_of:`, **keep `status: reviewed` and `reviewed_on:` untouched**, and log one line in `KB Log <X>.md`.
2. **Expand / Refine:** Rewrite body in place to current state only, update `## Citations` / `## Quellen` and `as_of:`, reset `status: draft` and clear `reviewed_on:`, and log in `KB Log <X>.md`.
3. **Contradict (Refuted):** Never silently overwrite a `reviewed` fact.
   - **Whole-note or non-anchored conflict:** Set `status: disputed`, add the conflicting source to `## Citations` / `## Quellen`, insert the conflict callout directly under H1, log in `KB Log <X>.md`, and surface to the user:
     ```markdown
     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth?
     ```
   - **Scoped claim conflict (on opt-in `### CLM-xx <Short Title>` notes):** When only a subset of claims is contested while sibling claims remain verified, preserve `status: reviewed` + `reviewed_on:`, increment integer `open_contradictions:` in frontmatter, add `### CTR-xx <Short Title>` under `## Contradictions` / `## Widersprüche` with the conflict callout referencing `CLM-xx`, log in `KB Log <X>.md`, and surface to the user.
4. **New (Unknown):** Create from `assets/template-fact.md` (`status: draft`, no `scope:`, no `dossier_id:`, body `## Citations` / `## Quellen`), link from `+<X>.md` and relevant dossier(s)' `## Reference Knowledge` / `## Grundlagenwissen`, and log in `KB Log <X>.md`.

- **Cross-layer fan-out after any fact correction:** Updating a canonical `kb/fact` is not complete until the corrected state propagates to every dependent current-state layer: other `kb/fact` notes citing the claim (their `description:`, summary, `CLM` sections, `## Citations` / `## Quellen`), `dossiers/` link descriptions, `+<X>.md` MoC entries, active `cases/` (`## Status` / `## Stand`, `## Tasks` / `## Aufgaben`), and active `activities/` / `artifacts/` that restate the current value. Leave immutable `raw/` originals and historical chronology entries in `cases/` `## Log` untouched (only clarify or link supersession if needed). Use consistent wording across updated notes; cite an explicit user clarification in `## Citations` / `## Quellen` (e.g., `User clarification (<YYYY-MM-DD>)` / `Klärung <Person> (<YYYY-MM-DD>)`). Verify the fan-out with a residual sweep for the old value (only deliberate historical mentions remain) and the standard validation checks (`query_tasks`, `graph_report`, flat SQL type integrity).

### Opt-in Claim & Contradiction Heading Anchors (`kb/fact`)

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
- **Resolution lifecycle for `### CTR-xx`:** Once a human resolves a contradiction, update the affected `CLM-xx` claim to current truth, **delete** the resolved `### CTR-xx` block (preserving current-state-only body; remove `## Contradictions` / `## Widersprüche` when empty), log the resolution in `KB Log <X>.md`, keep the retired `CTR-xx` ID unused, and decrement `open_contradictions:` (set `0` or omit when zero disputes remain).

**Post-compile horizontal enrichment pass:** A compile is not done until new or updated `kb/fact` notes link **horizontally** to related `kb/fact` and `knowledge/masterdata/` notes (inline or under `## Related` / `## Verwandte Fakten`). When adding a new topic `fact`, add concise see-also cross-links in 2–3 closely related existing `kb/fact` notes where meaningful (adding a non-substantive see-also link under `## Related` / `## Verwandte Fakten` with zero claim/body substance change preserves `reviewed` and `reviewed_on:`).

## 6. Step 4 — Pre-Review Grounding Check & Human Approval

- Run the Tier-2 verifier subagent (`references/verify-and-lint.md`, `mode: grounding`) over new or substantively modified `draft` facts (individually or as a batch) against their `## Citations` / `## Quellen` and active `reviewed` facts **before** asking the user to approve `draft → reviewed`.
- Fix any flagged bare assertions or surface conflicts (`disputed`), and append a one-line `verified` entry to `KB Log <X>.md`:
  `- YYYY-MM-DD | verified | [[Fact]] — grounded against citations (verifier subagent)`
- Request explicit user approval to transition `status: reviewed` and set `reviewed_on: YYYY-MM-DD`.
