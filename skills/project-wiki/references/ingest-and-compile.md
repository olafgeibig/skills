# Triage, Ingest, and Compile (Sources and Knowledge)

Use this reference when triaging `inbox/`, ingesting `sources/`, or compiling `knowledge/facts/`. Wiki notes carry no `case_id`, no `dossier_id`, and no `scope`. Binding parameters, folder matrix, and the four host-routing hooks are defined in `SKILL.md`. Masterdata: `references/masterdata.md`. Archiving and fan-out: `references/archive-and-revise.md`. Grounding and retrieval trust: `references/verify-and-lint.md`.

All SQL below uses the Core scope predicate from `SKILL.md` (Binding Contract), rendered literally. A `<subpath>` line repeats once per `exclude_subpaths` entry.

## 1. Three-Layer Triage → Sinks

### Intake Discipline (Inbox-First vs. Ad-Hoc)

- **Default route:** `inbox/` drops (zero frontmatter) enter Triage, which classifies inputs and routes them across the three sink layers below.
- **Ad-hoc direct creation:** allowed **only** when the user explicitly specifies the target sink/path. If the user asks to store something ad hoc without naming a target, ask whether to run Triage or which sink to target rather than guessing.
- **Raw preservation & multi-sink fan-out:** substantive external inputs, communications, and braindumps are preserved immutably in `sources/` first and can feed **multiple sinks** in one triage pass (for example, one invoice → `sources/documents/` + a project accounting delta sink + `knowledge/facts/` or `backlog/`). Purely operational reminders with zero evidentiary value may route directly to `backlog/` without creating a `sources/braindumps/` stub.
- If unsure, leave the item in `inbox/`. `inbox/` items carry no frontmatter.

### Composed Sink Registry

| Layer | Owner | Sinks | Governance |
|---|---|---|---|
| **1. Base Sinks** | `project-wiki` | `sources/{documents,communication,online,braindumps}/`, `knowledge/facts/`, `knowledge/masterdata/` (explicit user instruction only), `Bookmarks <X>.md` | Always active wherever `project-wiki` is bound; zero `cases/` or `backlog/` assumptions |
| **2. Workflow Sinks** | Host `Projektskill` (`dossier-project`, `product-project`, `cs-project`) via Inbox Delegation Hook | Case hubs, `cases/activities/`, `cases/artifacts/`, `dossiers/`, `backlog/` (or host-specific KB sinks) | Selected by the host skill when `inbox/` or `sources/` yields case-, deliverable-, or task-bound material |
| **3. Project Delta Sinks** | `Project AGENTS.md` (overflow → `conventions.md`) | Project-local structured targets (for example invoice/bank reconciliation ledgers or registers) | Declared concisely as `Input → Zielablage → Regel/Skript`; originals stay immutable in `sources/` |

### Layer-1 Base Sink Routing

| Input kind | Destination | Rule |
|---|---|---|
| Pure external pointer or bookmark | `Bookmarks <X>.md` | Append the link; remove the inbox item |
| Stable lookup data (contact, asset, system, schedule, glossary) | `knowledge/masterdata/` | `type: masterdata` with `class:`; no `status:` (`references/masterdata.md`); explicit user instruction only |
| Record document (contract, notice, invoice, appraisal, report, deed) | `sources/documents/` | `type: raw`, `raw_type: document`, `YYYY-MM-DD <Title>.md` |
| Correspondence, call/meeting transcript, chat, fax | `sources/communication/` | `type: raw`, `raw_type: communication`, `YYYY-MM-DD <Title>.md`; zero `case_id:` (host links immediately from Case) |
| Web article, online doc, repo, paper, API output | `sources/online/` | `type: raw`, `raw_type: online`, `YYYY-MM-DD <Title>.md`; `retrieved:` required |
| Verbatim user monologue, braindump, `grill-me` log | `sources/braindumps/` | `type: raw`, `raw_type: braindump`, `YYYY-MM-DD <Title>.md` |
| Timeless finding, rule, or synthesis | `sources/` → `knowledge/facts/` directly | Compile directly; no intermediate derived folder |
| Case events, deliverables, tasks, dossiers, backlog items | Inbox Delegation Hook (Layer 2) | Hand to host workflow routing rules |

### Quick Fact Routing

| Shape | Target |
|---|---|
| Lookup value others cite (address, identifier, channel, account, fixed date) | `knowledge/masterdata/` |
| Lasting rule, verified finding, or stable property | `knowledge/facts/` (`status: unverified`) and `Knowledge <X>.base` |
| Procedure, status, task, or event | Host workflow via the Inbox Delegation Hook; not a wiki note |

### Reclassifying a Note

1. Update `type:`, `raw_type:`/`status:`, headings, and `topics:` in the same visit. Quote any YAML scalar containing `: `.
2. Move with TurboVault `move_note`, renaming if the target folder's naming rule differs.
3. Repair `HeadingRef` links and raw-text references to the old basename. Notify the host through the Reverse Fan-Out Hook if host notes link to it. Then run Core Wiki Lint and `graph_report(kind="broken_links")`.

## 2. Step 1 — Ingest Raw (`sources/`)

All four `sources/` subfolders (`documents/`, `communication/`, `online/`, `braindumps/`) are **lazy** (created only with their first note) and share one uniform schema:

- **Template:** `assets/template-raw.md` (`type: raw`, `raw_type: document | communication | online | braindump`, `conversion_status: complete | incomplete`).
- **Required & optional fields:**
  - `source_date: YYYY-MM-DD` — date of the underlying original (required on `document`, `communication`, `braindump`; optional on `online`; no `published:` alias).
  - `retrieved: YYYY-MM-DD` — required on `online` and mailbox pulls without `.eml`.
  - `updated: YYYY-MM-DD` — standard note modification timestamp.
  - `source: "..."` — quoted relative original path (`document`, `.eml`), URL (`online`), or mailbox/recorder ref (`communication`, `braindump`). Never store an absolute path.
  - `sha256: "..."` — required when backed by a local file or `.eml` export (`cp -n` into the project's original store, run `shasum -a 256`); omit for pasted text, live URLs, or oral braindumps.
  - Optional: `source_kind:` (free-form lowercase hint such as `contract`, `invoice`, `email`, `transcript`, `article`, `docs`, `repo`, `paper`, `api`, `monologue`, `grill-me`), and on `communication` only: `messages:` (thread identity/dedup list) and `attachment:` (wikilinks to `sources/documents/` notes once `sha256` matches).
  - **Forbidden on `type: raw`:** zero `status:`, zero `created:`, zero `published:`, zero `case_id:`, zero `dossier_id:`, zero `sources:` array, zero processing flags.
- **Name:** `YYYY-MM-DD <Short Title>.md` (using `source_date`, or `retrieved` on `online` when `source_date` is absent; never a `<CASE-ID>` prefix).
- **Normalise the surface only:** keep the body verbatim. Check seals and signatures on the image, not only the OCR text. Render form checkboxes as `☐`/`☑`/`☒` glyphs, never as Markdown `- [ ]` task syntax.
- **Immutable:** never edit a `sources/` note after ingest, and never archive one. Sole scoped exception (Hard Rule 5): a growing email thread under `sources/communication/` may be regenerated in place from a complete newer `.eml` export via `eml_to_md.py` (never deleting earlier messages). Find unprocessed sources through `get_links(raw_path, direction="incoming")`.
- **Incomplete guard:** never compile facts from incomplete scans, paywalled captures, or truncated extracts. Set `conversion_status: incomplete`, add a warning directly under H1, request the complete original, and include the path in the Review-Escalation Hook payload if unresolved at batch end.

## 3. Step 2 — Readiness Filter, Absorb Check, and 4-Way Delta-Compile

Timeless facts compile directly `sources/ → knowledge/facts/` (no intermediate derived layer and no separate workflow ceremony for direct source ingests). Case-bound extracts, research, and analyses belong in host `cases/activities/`.

### Blocker & Workflow Readiness Filter

For workflow-originated candidates, the host workflow applies its own readiness filter (for example `decided` ADR / `Done` ticket in `product-project`, or `Promote to KB` / Case-Close audit in `dossier-project`) and passes the candidate together with its primary `sources/` citations. This skill rejects any candidate if any blocker holds:

1. **Transient or workflow-bound:** valid only while one host item is open (a deadline, a one-off tactic, a transient status).
2. **Open hypothesis or unimplemented plan:** an exploratory option, an unresolved trade-off, or a change not yet decided or implemented.
3. **Weak or unverified source:** backed only by an `incomplete` or truncated capture, hearsay, or an ungrounded assumption.
4. **Unsettled draft without stable sub-facts:** an active dispute or a working document in flux with no usable concrete figures.

**Provisional facts from evolving sources:** concrete intermediate facts from an evolving single-source document (for example preliminary measurements or valuations) enter as `status: unverified` with an explicit caveat such as *"preliminary per version YYYY-MM-DD; final version pending"*, citing the source in `sources/`. A properly caveated provisional fact can be grounded and reviewed to keep the review queue clean. When the final version of the same source arrives, update the fact in place, reset `status: unverified`, and clear `reviewed_on:`. Reserve `disputed` and `### CTR-xx` for simultaneous multi-source conflicts or ambiguous supersession.

**Primary-evidence carry-over:** always carry the underlying `sources/` citations into `## Citations` alongside any host-side link.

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
2. **Expand or refine:** rewrite the body in place to the current state only; update `## Citations` and `as_of:`; reset `status: unverified` and clear `reviewed_on:`.
3. **Contradict:** never silently overwrite a `reviewed` fact.
   - Whole-note or non-anchored conflict: set `status: disputed`, clear `reviewed_on:`, add the conflicting source to `## Citations`, insert the callout directly under H1, and surface it to the user.

     ```markdown
     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth?
     ```

   - Scoped conflict on opt-in `### CLM-xx` anchors: keep `status: reviewed` and `reviewed_on:`, increment `open_contradictions:`, add `### CTR-xx <Short Title>` under `## Contradictions`, and surface it to the user.
4. **New:** create from `assets/template-fact.md` (`status: unverified`, no `scope:`, no `dossier_id:`), and link it from `<entry_hub>` and from any host hub that should index it.

If the host opts in to a `KB Log <X>.md` (`type: utility`), append one dated entry per compile or verification step. Otherwise `Knowledge <X>.base` and TurboVault `audit_log` track changes.

### Cross-Layer Fan-Out After a Fact Correction

A corrected fact is not finished until the new value reaches every dependent current-state layer:

- other facts that cite the claim (their `description:`, summary, `CLM` sections, and `## Citations`);
- `+<X>` entries and other wiki hubs;
- host-owned notes that restate the value. Hand them over through the Reverse Fan-Out Hook (`references/archive-and-revise.md`, Section 3).

Leave immutable `sources/` originals and historical log entries untouched. Cite the explicit user clarification in `## Citations`, for example `User clarification (YYYY-MM-DD)`. Verify with a residual sweep for the old value; only deliberate historical mentions may remain.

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

## 4. Step 3 — Tier-2 Grounding, Single Human Review Gate, and Escalation

- **Tier-2 Grounding (`unverified → grounded`):** Run isolated Tier-2 grounding (`references/verify-and-lint.md`, Part 1, `mode: grounding`) on new or substantively changed `unverified` facts, individually or as a batch. When every atomic claim scores `true` against `complete` primary citations with zero contradictions against `reviewed` facts, advance `status: grounded` (leaving `reviewed_on:` empty).
- **Single Human Review Gate (`grounded → reviewed`):** Present the verifier summary and `Knowledge <X>.base` Review Queue state to the user and request explicit approval. Only on explicit human approval set `status: reviewed` and `reviewed_on: YYYY-MM-DD`. Never self-approve.
- **Review-Escalation Hook (batch/compile gaps only):**
  - Clean ingests settle quietly in `knowledge/facts/` (`unverified` or `grounded`) and appear in `Knowledge <X>.base` — **zero** Backlog ticket is created.
  - Issues found during interactive chat/research are surfaced directly in chat.
  - When a batch compile/triage leaves unresolved gaps (`incomplete` raw sources, Tier-2 Grounding `null`/`false`, `disputed` conflicts, or `stale` cascades), emit the **Review-Escalation Hook** payload (`{items: [{path, reason, summary}]}`) so the host bundles them into at most one open unmilestoned `fact-review` ticket (or prints them in chat for non-Backlog hosts).
