# Ingest, Derive, and Compile (Sources and Knowledge)

Use this reference when triaging `inbox/`, ingesting `sources/raw/`, deriving `sources/derived/`, or compiling `knowledge/facts/`. Wiki notes carry no `case_id`, no `dossier_id`, and no `scope`. Binding parameters, folder matrix, and the three host-routing hooks are defined in `SKILL.md`. Masterdata: `references/masterdata.md`. Archiving and fan-out: `references/archive-and-revise.md`. Grounding: `references/verify-and-lint.md`.

All SQL below uses the Core scope predicate from `SKILL.md` (Binding Contract), rendered literally. A `<subpath>` line repeats once per `exclude_subpaths` entry.

## 1. Triage and Routing

| Input kind | Destination | Rule |
|---|---|---|
| Pure external pointer or bookmark | `Bookmarks <X>.md` | Append the link; remove the inbox item |
| Stable lookup data (contact, asset, system, schedule, glossary) | `knowledge/masterdata/` | `type: masterdata` with `class:`; no `status:` (`references/masterdata.md`) |
| Record document (contract, notice, invoice, appraisal, report, deed) | `sources/raw/documents/` | `YYYY-MM-DD <Title>.md`; no case identifier |
| Web article, blog post, online doc, converted README | `sources/raw/articles/` | Same naming; outside record storage |
| Scientific paper, study, e-book, research PDF | `sources/raw/papers/` | Same naming |
| Large or unstructured source feeding several topics | `sources/raw/` → `sources/derived/` (`extract`, `research`, `analysis`) → `knowledge/facts/` | Derive only when an intermediate adds value |
| Structured timeless primary source (short notice, statute, authoritative text) | `sources/raw/` → `knowledge/facts/` directly | Default path; no redundant derived wrapper |
| Timeless research | `knowledge/facts/` (or `sources/derived/` `research` when multi-source) | Never duplicate 1:1 |
| Communication, case events, tasks, dossiers, backlog items | Inbox delegation hook | Leave in `inbox/` until the host routes it |

If unsure, leave the item in `inbox/`. `inbox/` items carry no frontmatter.

### Quick Fact Routing

| Shape | Target |
|---|---|
| Lookup value others cite (address, identifier, channel, account, fixed date) | `knowledge/masterdata/` |
| Lasting rule, verified finding, or stable property | `knowledge/facts/` (`status: draft`) and `Knowledge <X>.base` |
| Procedure, status, task, or event | Host workflow via the inbox delegation hook; not a wiki note |

### Reclassifying a Note

1. Update `type:`, `status:`, headings, and `topics:` in the same visit. Quote any YAML scalar containing `: `.
2. Move with TurboVault `move_note`, renaming if the target folder's naming rule differs.
3. Repair `HeadingRef` links and raw-text references to the old basename. Notify the host through the reverse fan-out hook if host notes link to it. Then run Core Wiki Lint and `graph_report(kind="broken_links")`.

## 2. Step 1 — Ingest Raw (`sources/raw/`)

- Template: `assets/template-document.md` (`type: document` or `transcript`, `status: raw`).
- Name: `YYYY-MM-DD <Short Title>.md`. The date is the date on the document, not the scan date. Record receipt or delivery separately.
- Folder by origin: `documents/` for record-storage items, `articles/` for web and online material, `papers/` for research material kept outside record storage.
- Recorded meetings and calls: `type: transcript`, in the folder that matches the origin. Whether a communication-type source is filed under `sources/raw/communication/` is a host decision.
- **File held:** copy into the project's original store (`cp -n`), run `shasum -a 256`, and record a relative `source:` (quoted if it contains `: `) plus `sha256:`. Never store an absolute path.
- **Pasted text:** there is no file and no checksum. Record `source:` as quoted prose naming where the original lives.
- **Normalise the surface only:** keep the body verbatim. Check seals and signatures on the image, not only the OCR text.
- **Immutable:** never edit a `raw` note after ingest, and never add processing flags. Find unprocessed sources through `get_links(raw_path, direction="incoming")`.
- **Incomplete guard:** never compile facts from incomplete scans, paywalled captures, or truncated extracts. Set `status: incomplete`, add a warning directly under H1, and request the complete original.

## 3. Step 2 — Derive (`sources/derived/`, only when needed)

Skip `sources/derived/` by default when a structured raw source compiles directly into topic-oriented facts without losing traceability. Create a derived note only for:

- very large or unstructured primary sources that feed several topics, or
- cross-source syntheses and comparisons (`type: analysis`).

- Template: `assets/template-derived.md` (`type: extract | research | analysis`, `status: current`, `as_of: YYYY-MM-DD`).
- Name: `YYYY-MM-DD <Title>.md`, or `<Title>.md` for timeless analyses.
- Provenance in body `## Citations` (or `## Quellen`) above any footer:

  ```markdown
  ## Citations

  - [[2026-04-12 Land Register Extract]] — section 3, "entry text ..."
  - [Statute §14](https://example.org/statute) — two-year exemption from the event date
  ```

- Secondary status: `sources/derived/` is derived work. Critical facts, dates, figures, and statutory clauses still trace to `sources/raw/` or to a primary URL.
- Grounding and anchors: every substantive claim cites a source. Section, page, timestamp, or short verbatim quote anchors are mandatory for large raw sources.
- **Pre-close superseding check:**

  ```sql
  SELECT path, status, superseded_by FROM files
  WHERE path LIKE '<wiki_root_prefix>sources/derived/%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  ORDER BY path
  ```

  If the new note replaces an older one, set the older note to `status: superseded` with `superseded_by: "[[...]]"`, call `get_links(old_path, direction="incoming")`, and flag every dependent active `knowledge/facts/` note as `status: stale`.
- For dense or high-stakes sources, run a grounding check (`references/verify-and-lint.md`, Part 1).

## 4. Step 3 — Gate A, Absorb Check, and 4-Way Delta-Compile

### Gate A — Blocker Filter

The host workflow decides when a candidate is offered, for example at a decision or when the item that realized it closes. The host passes the candidate together with its primary `sources/raw/` citations. This skill then rejects the candidate if any blocker holds:

1. **Transient or workflow-bound:** valid only while one host item is open (a deadline, a one-off tactic, a transient status).
2. **Open hypothesis or unimplemented plan:** an exploratory option, an unresolved trade-off, or a change not yet decided or implemented.
3. **Weak or unverified source:** backed only by an incomplete or truncated capture, hearsay, or an ungrounded assumption.
4. **Unsettled draft without stable sub-facts:** an active dispute or a draft in flux with no usable concrete figures.

**Provisional facts from evolving sources:** concrete intermediate facts from a draft (for example preliminary measurements or valuations) enter as `status: draft` with an explicit caveat such as *"preliminary per draft YYYY-MM-DD; final version pending"*, citing the draft in `sources/raw/`. A properly caveated provisional fact should pass Gate B to keep the review queue clean. When the final version of the same source arrives, update the fact in place and reset `status: draft`. Reserve `disputed` and `### CTR-xx` for simultaneous multi-source conflicts or ambiguous supersession.

**Primary-evidence carry-over:** always carry the underlying `sources/raw/` citations into `## Citations` alongside any host-side link.

### Mandatory Absorb Check (SQL first)

Before writing, scan existing fact titles and descriptions. This gives better recall for synonyms and mixed-language titles than lexical search alone:

```sql
SELECT path, description, status, as_of FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/facts/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND type = 'fact'
ORDER BY path
```

Supplement with `search(query=..., exclude_paths=["<wiki_root_prefix>archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])` and `find_similar` once `knowledge/facts/` exceeds about 60–80 notes.

### Topic-First Decomposition

- Decompose source insights into atomic, explicit, verifiable claims. Map them onto topic, concept, rule, or property facts, never onto 1:1 source summaries.
- Create a new fact only for a central concept, rule, or component. On overlap, enrich the existing topic fact.
- Synthesis hubs over a dense cluster stay plain `type: fact` notes. There is no `type: moc` inside `knowledge/facts/`. Navigation runs from the entry hub to a hub fact to its detail facts.
- Propose a synthesis fact or a split when a section links more than about 7–10 facts, when about 4–5 facts form a tight cluster, or when one fact exceeds about 150–200 lines or more than 8 `### CLM-xx` anchors.
- Check aliases across existing facts before creating a file, so different terms aggregate into one canonical note.

### 4-Way Delta-Compile

Reconcile each atomic claim with the existing facts:

1. **Confirm** (satisfied, body unchanged): append the source to `## Citations`, bump `as_of:`, and keep `status: reviewed` and `reviewed_on:` unchanged.
2. **Expand or refine:** rewrite the body in place to the current state only; update `## Citations` and `as_of:`; reset `status: draft` and clear `reviewed_on:`.
3. **Contradict:** never silently overwrite a `reviewed` fact.
   - Whole-note or non-anchored conflict: set `status: disputed`, add the conflicting source to `## Citations`, insert the callout directly under H1, and surface it to the user.

     ```markdown
     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth?
     ```

   - Scoped conflict on opt-in `### CLM-xx` anchors: keep `status: reviewed` and `reviewed_on:`, increment `open_contradictions:`, add `### CTR-xx <Short Title>` under `## Contradictions`, and surface it to the user.
4. **New:** create from `assets/template-fact.md` (`status: draft`, no `scope:`, no `dossier_id:`), and link it from `<entry_hub>` and from any host hub that should index it.

If the host opts in to a `KB Log <X>.md` (`type: utility`), append one dated entry per compile or verification step. Otherwise `Knowledge <X>.base` and TurboVault `audit_log` track changes.

### Cross-Layer Fan-Out After a Fact Correction

A corrected fact is not finished until the new value reaches every dependent current-state layer:

- other facts that cite the claim (their `description:`, summary, `CLM` sections, and `## Citations`);
- `+<X>` entries and other wiki hubs;
- host-owned notes that restate the value. Hand them over through the reverse fan-out hook (`references/archive-and-revise.md`, Section 3).

Leave immutable `sources/raw/` originals and historical log entries untouched. Cite the explicit user clarification in `## Citations`, for example `User clarification (YYYY-MM-DD)`. Verify with a residual sweep for the old value; only deliberate historical mentions may remain.

### Opt-In Claim and Contradiction Anchors

For dense, high-stakes, or frequently cited facts, structure claims and scoped disputes with stable H3 headings. Simple notes keep a bulleted `## Facts` section.

```markdown
## Facts

### CLM-01 <Short Claim Title>
Atomic, grounded claim statement...

## Contradictions

### CTR-01 <Short Contradiction Title>
> [!warning] Disputed (affects `CLM-01`)
> - **Existing claim:** ...
> - **Conflicting claim:** ...
```

- **ID and heading stability:** use zero-padded IDs (`CLM-01`, `CTR-01`) followed by one space and a concise title. IDs are append-only; never reuse or renumber a retired ID. Treat cited heading titles as immutable. Before any rename or split, find citing `HeadingRef` links:

  ```sql
  SELECT source, target FROM links
  WHERE link_type = 'HeadingRef'
    AND (target LIKE '<Fact Basename>#CLM-01 %'
      OR target LIKE '%/<Fact Basename>#CLM-01 %')
  ```

  The trailing space keeps `#CLM-01` from matching `#CLM-010`.
- **Targeted retrieval:** `read_note(path=..., heading_equals="CLM-01 <Short Claim Title>", heading_level=3)`.
- **Resolving a `CTR-xx`:** once a human settles it, update the `CLM-xx` to the current truth, delete the resolved `CTR-xx` block (remove `## Contradictions` when empty), record the clarification in `## Citations`, never reuse the ID, and decrement `open_contradictions:`.

### Horizontal Enrichment

A compile is not done until new or changed facts link horizontally to related facts and masterdata, inline or under `## Related`. When a new topic fact appears, add see-also links from two or three related facts where meaningful. A non-substantive see-also link keeps `reviewed` and `reviewed_on:`.

## 5. Step 4 — Grounding and Human Approval

- Run the Tier-2 grounding check (`references/verify-and-lint.md`, Part 1, `mode: grounding`) on new or substantively changed drafts, individually or as a batch, before asking for approval.
- Fix flagged bare assertions or mark conflicts `disputed`. Present the verifier summary and the `Knowledge <X>.base` Review Queue state to the user.
- Request explicit approval. Only then set `status: reviewed` and `reviewed_on: YYYY-MM-DD`. Create no approval on the agent's own judgement.
