# Triage, Ingest, and Compile (Sources and Knowledge)

Use this reference when triaging `inbox/`, ingesting `sources/`, or compiling `knowledge/facts/` and `knowledge/claims/`. Wiki notes carry no `case_id`, no `dossier_id`, and no `scope`. Binding parameters, folder matrix, OKF v0.3 rules, and the four host-routing hooks are defined in `SKILL.md`. Masterdata: `references/masterdata.md`. Archiving and fan-out: `references/archive-and-revise.md`. Grounding, Core Wiki Lint (Checks 1–14), and retrieval trust: `references/verify-and-lint.md`.

All SQL below uses the Core scope predicate from `SKILL.md` (Binding Contract), rendered literally. A `<subpath>` line repeats once per `exclude_subpaths` entry.

## 1. Three-Layer Triage → Sinks

### Intake Discipline (Inbox-First vs. Ad-Hoc)

- **Default route:** `inbox/` drops (zero frontmatter) enter Triage, which classifies inputs and routes them across the three sink layers below. A note written by a capture skill (`document-intake`) is the exception: it already carries the source fields (`description`, `source`, `sha256`, `source_date`, optional `source_kind`/`scan_issues`, plus the stage-1-only `suggested_cases`), because that schema is owned here — see *The inbox handover* in `SKILL.md`.
- **Ad-hoc direct creation:** allowed **only** when the user explicitly specifies the target sink/path. If the user asks to store something ad hoc without naming a target, ask whether to run Triage or which sink to target rather than guessing.
- **Raw preservation & multi-sink fan-out:** substantive external inputs, communications, and braindumps are preserved immutably in `sources/` first and can feed **multiple sinks** in one triage pass (for example, one invoice → `sources/documents/` + a project accounting delta sink + `knowledge/claims/`/`facts/` or `backlog/`). Purely operational reminders with zero evidentiary value may route directly to `backlog/` without creating a `sources/braindumps/` stub.
- If unsure, leave the item in `inbox/`. An unclassified `inbox/` item carries no frontmatter; a capture-skill note carries the source fields and nothing else.

### Composed Sink Registry

| Layer | Owner | Sinks | Governance |
|---|---|---|---|
| **1. Base Sinks** | `project-wiki` | `sources/{documents,communication,online,braindumps}/`, `knowledge/{facts,claims,masterdata}/`, `Bookmarks <X>.md` | Always active wherever `project-wiki` is bound; zero `cases/` or `backlog/` assumptions |
| **2. Workflow Sinks** | Host `Projektskill` (`dossier-project`, `product-project`, `cs-project`) via Inbox Delegation Hook | Case hubs, `cases/activities/`, `cases/artifacts/`, `dossiers/`, `domains/`, `backlog/` (or host-specific KB sinks) | Selected by the host skill when `inbox/` or `sources/` yields case-, deliverable-, or task-bound material |
| **3. Project Delta Sinks** | `Project AGENTS.md` (overflow → `conventions.md`) | Project-local structured targets (for example invoice/bank reconciliation ledgers or registers) | Declared concisely as `Input → Zielablage → Regel/Skript`; originals stay immutable in `sources/` |

### Layer-1 Base Sink Routing

| Input kind | Destination | Rule |
|---|---|---|
| Pure external pointer or bookmark | `Bookmarks <X>.md` | Append the link; remove the inbox item |
| Stable lookup data (contact, asset, system, schedule, glossary) | `knowledge/masterdata/` | `type: masterdata` with `class:`, OKF `status:` (`draft \| stable \| deprecated`), `review_state:` (`unverified \| reviewed \| stale`), `reviewed_on:` — zero `evidence_quality:` (`references/masterdata.md`); user-entered enters `stable`/`reviewed`, agent-proposed enters `draft`/`unverified` |
| Record document (contract, notice, invoice, appraisal, report, deed) | `sources/documents/` | `type: raw`, `raw_type: document`, `YYYYMMDD <Title>.md` |
| Correspondence, call/meeting transcript, chat, fax | `sources/communication/` | `type: raw`, `raw_type: communication`, `YYYYMMDD <Title>.md`; zero `case_id:` (host links immediately from Case) |
| Web article, online doc, repo, paper, API output | `sources/online/` | `type: raw`, `raw_type: online`, `<Title> YYYYMMDD.md`; `retrieved:` required |
| Verbatim user monologue, braindump, `grill-me` log | `sources/braindumps/` | `type: raw`, `raw_type: braindump`, `YYYYMMDD <Title>.md` |
| Timeless finding, rule, or synthesis | `sources/` → `knowledge/facts/` + `knowledge/claims/` | Compile directly via Two-Stage Absorb Check; no intermediate derived folder |
| Case events, deliverables, tasks, dossiers, backlog items | Inbox Delegation Hook (Layer 2) | Hand to host workflow routing rules |

### Quick Knowledge Routing

| Shape | Target |
|---|---|
| Lookup value others cite (address, identifier, channel, account, fixed date) | `knowledge/masterdata/` |
| Atomic verifiable claim, metric, rule, or property | `knowledge/claims/<CLM-ID> <Short Claim Title>.md` (`status: draft`, `review_state: unverified`) linked via `fact:` to its parent Fact hub |
| Topic-level synthesis, executive summary, or cross-claim comparison table | `knowledge/facts/<Fact Title>.md` (Option 2a Synthesis Hub + embedded ```` ```base ```` under `## Claims`) |
| Procedure, status, task, or event | Host workflow via the Inbox Delegation Hook; not a wiki note |

### Reclassifying a Note

1. Update `type:`, `raw_type:`/`status:`/`review_state:`, `fact:` (for claims), headings, and `tags:` (plus `topics:` in legacy shared vaults) in the same visit. Quote any YAML scalar containing `: `.
2. Move with TurboVault `move_note`, renaming if the target folder's naming rule differs (`YYYYMMDD <Title>.md` for `sources/{documents,communication,braindumps}/`, `<Title> YYYYMMDD.md` for `sources/online/`, `<CLM-ID> <Short Claim Title>.md` for `knowledge/claims/`).
3. Repair `HeadingRef` links and raw-text references to the old basename. Notify the host through the Reverse Fan-Out Hook if host notes link to it. Then run Core Wiki Lint (Checks 1–14) and `graph_report(kind="broken_links")`.

## 2. Step 1 — Ingest Raw (`sources/`)

### The Inbox Handover (Capture Skill → `sources/documents/`)

The source schema is owned by `project-wiki` and nowhere else. A project skill may define its own note classes (`case`, `dossier`, `domain`, `activity`), but the frontmatter of anything under `sources/` — and of the inbox note that becomes a source — comes from `SKILL.md`'s Folder Matrix; a capture skill (`document-intake`) fills those fields and never invents new ones.

What a capture note carries in `inbox/`: `description`, `source`, `sha256`, `source_date` (the document's own date, never the scan date), optional `source_kind` (free lowercase genre hint: `letter`, `invoice`, `certificate`, `bescheid`), optional `scan_issues` (short strings describing capture defects — never empty; absence asserts a clean capture), and stage-1-only `suggested_cases` (a proposal, dropped at ingest). No `created:`, no `document_type:`.

At ingest, `project-wiki` owns the transformation: `type: raw`, `raw_type:` by sink, `conversion_status:`, `source_date:` kept, `scan_issues:` carried over verbatim, `suggested_cases:` dropped, and the body left exactly as captured (no scan provenance or capture narrative). A `case_id:`/`cases:` binding is never written onto the raw note — the host Case cites it from its own `## Log` / `## Stand`.

All four `sources/` subfolders (`documents/`, `communication/`, `online/`, `braindumps/`) are **lazy** (created only with their first note) and share one uniform schema:

- **Template:** `assets/template-raw.md` (`type: raw`, `raw_type: document | communication | online | braindump`, `conversion_status: complete | incomplete`).
- **Required & optional fields:**
  - `source_date: YYYY-MM-DD` — date of the underlying original (required on `document`, `communication`, `braindump`; optional on `online`; no `published:` alias).
  - `retrieved: YYYY-MM-DD` — required on `online` and mailbox pulls without `.eml`.
  - `updated: YYYY-MM-DD` — standard note modification timestamp.
  - `source: "..."` — quoted relative original path (`document`, `.eml`), URL (`online`), or mailbox/recorder ref (`communication`, `braindump`). Never store an absolute path.
  - `sha256: "..."` — required when backed by a local file or `.eml` export (`cp -n` into the project's original store, run `shasum -a 256`); omit for pasted text, live URLs, or oral braindumps.
  - Optional: `source_kind:` (free-form lowercase hint such as `contract`, `invoice`, `letter`, `bescheid`, `email`, `transcript`, `article`, `docs`, `repo`, `paper`, `api`, `monologue`, `grill-me`), `scan_issues:` (list of short strings naming what is doubtful about the capture — never empty; absence asserts a clean capture whose page image was read without finding), and on `communication` only: `messages:` (thread identity/dedup list) and `attachment:` (wikilinks to `sources/documents/` notes once `sha256` matches).
  - **Forbidden on `type: raw`:** zero `status:`, zero `review_state:`, zero `created:`, zero `published:`, zero `case_id:`, zero `dossier_id:`, zero `document_type:`, zero `suggested_cases:`, zero `sources:` array, zero processing flags. The genre lives in `source_kind`, not in a second field.
- **Name:** `YYYYMMDD <Short Title>.md` for `sources/{documents,communication,braindumps}/` (compact dashless `source_date`), and `<Short Title> YYYYMMDD.md` for `sources/online/` (compact dashless date suffix using `retrieved`, or `source_date` when appropriate, grouping multiple immutable snapshots of the same online resource alphabetically without overwriting prior citations). Never use a `<CASE-ID>` prefix; existing legacy `YYYY-MM-DD <Title>.md` filenames remain tolerated.
- **Normalise the surface only:** keep the body verbatim. Check seals and signatures on the image, not only the OCR text. Render form checkboxes as `☐`/`☑`/`☒` glyphs, never as Markdown `- [ ]` task syntax.
- **Immutable:** never edit a `sources/` note after ingest, and never archive one. Sole scoped exception (Hard Rule 5): a growing communication thread under `sources/communication/` may be regenerated in place from a complete newer `.eml` export via `scripts/eml_to_md.py` (`references/communication-ingest.md`, never deleting earlier messages). Find unprocessed sources through `get_links(raw_path, direction="incoming")`.
- **Incomplete guard:** never compile claims or facts from incomplete scans, paywalled captures, or truncated extracts. Set `conversion_status: incomplete`, add a warning directly under H1, request the complete original, and include the path in the Review-Escalation Hook payload if unresolved at batch end.

## 3. Step 2 — Readiness Filter, Empirical Trigger, Two-Stage Absorb Check, and 4-Way Delta-Compile

Timeless knowledge compiles directly `sources/ → knowledge/claims/ + knowledge/facts/` (no intermediate derived layer and no separate workflow ceremony for direct source ingests). Case-bound extracts, research, and analyses belong in host `cases/activities/`. On standalone Git-backed vaults with `write_backend: git`, prefer `batch_execute` so a new raw source + its claims + its Fact hub land in one atomic commit.

### Blocker & Workflow Readiness Filter

For workflow-originated candidates, the host workflow applies its own readiness filter (for example `decided` ADR / `Done` ticket / admissible empirical `cases/activities/` observation in `product-project`, or `Promote to KB` / Case-Close audit in `dossier-project`) and passes the candidate together with its primary `sources/` or admissible empirical `cases/activities/` citations. This skill rejects any candidate if any blocker holds:

1. **Transient or workflow-bound:** valid only while one host item is open (a deadline, a one-off tactic, a transient status).
2. **Open hypothesis or unimplemented plan:** an exploratory option, an unresolved trade-off, an activity recommendation/interpretation, or a change not yet decided or implemented.
3. **Weak or unverified source:** backed only by an `incomplete` or truncated capture, hearsay, an ungrounded assumption, or a non-empirical activity fragment missing any of the three admissibility criteria.
4. **Unsettled draft without stable sub-facts:** an active dispute or a working document in flux with no usable concrete figures.

**Provisional claims from evolving sources:** concrete intermediate figures from an evolving informal or community document (for example preliminary estimates or community valuations) enter as `review_state: unverified` (`status: draft`, `evidence_quality: low`, or `medium` for an authoritative official draft) with an explicit caveat such as *"preliminary per version YYYY-MM-DD; final version pending"*, citing the source in `## Citations` (never in a frontmatter `sources:` array). A properly caveated provisional claim can be grounded and reviewed to keep the review queue clean. When the final version of the same source arrives, update the claim in place, recalculate `evidence_quality:`, reset `review_state: unverified` (`status: draft`), and clear `reviewed_on:`. Reserve `review_state: disputed` and `### CTR-xx` for simultaneous multi-source conflicts or ambiguous supersession.

**Primary-evidence carry-over:** always carry the underlying `sources/` or admissible empirical `cases/activities/` citations into body `## Citations` (`- **<Type>:** [[Target#Heading]] — "<quote>"`) alongside any host-side link, keeping `sources IS NULL` and zero `source_count:` in frontmatter.

### Activity → KB `State-Delta` Update Trigger (Empirical Citations)

Verbose CLI smoke logs, benchmark tables, and local code inspections stay in `cases/activities/` (or host-designated evidence notes in non-case hosts such as `cs-project`) — **never** duplicate them into `sources/` or `knowledge/`.

1. **Admissibility criteria (all 3 required for an empirical citation):**
   - **Reproducible method / locator:** Exact command, script, or local repository file + line range (for example `colab --logtostderr new -s smoke-t4 --gpu T4` or `colab_cli/client.py:L120-L155`).
   - **Execution timestamp & environment context:** Date/time, tool version, and relevant host/account context (for example `2026-12-04 11:27 CET`, `google-colab-cli 0.8.0`, `olaf.geibig@gmail.com`).
   - **Verbatim observed output:** Exact measured values, HTTP status codes, or exit codes (for example `Usage rate: 1.32/hr`, `POST 503 Service Unavailable`).
   - **Boundary:** Interpretations, hypotheses, and design recommendations inside the same activity do **not** qualify as empirical citations.
2. **Immediate `State-Delta` trigger:** When a Case activity yields an admissible empirical observation or code inspection that (a) resolves an explicit gap in an existing claim/fact, (b) supersedes an older estimate, or (c) contradicts an existing `reviewed` claim, invoke Stage (a)–(c) 4-Way Delta-Compile **immediately** without waiting for Case close (observed behavior is already realized ground truth, not an unimplemented plan). Cite `- **Empirical:** [[<Activity>#<Plain Heading>]] — "<1–2 line verbatim quote>"` in `## Citations` (eligible for Expedited Tier-2 Grounding), plus any independent supplementary sources; derive `evidence_quality:` (`medium` if an uncorroborated empirical measurement alone, `high` if combined with independent confirmation).
3. **Citation & `validate_vault` parity:** Cite `[[<Activity>#<Plain Heading>]]` via body wikilinks (zero `sources:` frontmatter array). Run Check 7, Check 13 (`read_note(heading_equals=...)`), and `validate_vault(checks=["sources", "stale", "lifecycle"])`.

### Two-Stage Absorb Check & Topic-First Decomposition

Compile in three strict stages so multi-Fact findings are routed cleanly and claim prose never duplicates into parent Facts:

#### Stage (a) — Topic-Fact Routing (SQL first)

Scan existing `knowledge/facts/` titles and descriptions before writing anything (better recall for synonyms and mixed-language titles than lexical search alone):

```sql
SELECT path, description, status, review_state, as_of FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/facts/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND type = 'fact'
ORDER BY path
```

Supplement with `search(query=..., exclude_paths=["<wiki_root_prefix>archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])` and `find_similar` once `knowledge/facts/` exceeds about 60–80 notes.

- Decompose source insights into atomic, explicit, verifiable propositions. Map them onto topic, concept, rule, or component Fact hubs — never onto 1:1 source summaries.
- Create a new `type: fact` Synthesis Hub (`assets/template-fact.md`) only for a central concept, rule, or component not covered by an existing hub, and link it from `<entry_hub>` (and from any host hub that indexes it). Check aliases across existing facts before creating a file.
- Synthesis hubs over a dense cluster stay plain `type: fact` notes (there is no `type: moc` inside `knowledge/facts/`). Propose a split or higher-level synthesis hub when a section links more than about 7–10 facts or a Fact's claim count exceeds ~8–10 atomic claims.

#### Stage (b) — Atomic Claim Delta-Compile (`knowledge/claims/`)

For each touched Fact hub, retrieve its existing atomic claims using **both** graph and SQL (never rely on prose inside the Fact note, which holds no claim prose in Option 2a):

1. `get_links("<fact_path>", direction="incoming")` (keep paths under `<wiki_root_prefix>knowledge/claims/`), and
2. Flat GlueSQL (must guard `fact` with `COALESCE` on mixed vaults):

   ```sql
   SELECT path, claim_id, description, evidence_quality, status, review_state, as_of FROM files
   WHERE path LIKE '<wiki_root_prefix>knowledge/claims/%'
     AND path NOT LIKE '<wiki_root_prefix>archive/%'
     AND path NOT LIKE '<wiki_root_prefix><subpath>%'
     AND type = 'claim'
     AND COALESCE(fact, '') LIKE '%<Fact Title>%'
   ORDER BY claim_id
   ```

To mint a new `claim_id`, query all existing `claim_id` values across `<wiki_root_prefix>knowledge/claims/%` (and `archive/` so retired IDs are never reused) and assign the next project-wide unique 3-digit zero-padded ID (`CLM-001`, `CLM-002`, …). Name the file `<CLM-ID> <Short Claim Title>.md` (comma-free, no `<Short Fact Stem> - ` prefix) and write `description:` as a direct one-sentence proposition without `"Atomic claim — "`.

Reconcile each atomic insight via **4-Way Delta-Compile**:

1. **Confirm** (claim satisfied, `## Statement` unchanged): append the additional independent supporting source to `## Citations` using a typed section-anchored bullet (`- **<Type>:** [[<Target>#<Plain Heading>]] — "<1–2 line quote>"`, or `[[Source]] — "<quote>"` for short single-section raw sources lacking `##` headings), re-evaluate `evidence_quality:` from `## Citations` (`high` requires `>= 2` independent primary/official/empirical sources — never circular secondary copies, contextual baselines, or conflicting sources; composite claims inherit the weakest component level unless split), bump `as_of:`, and keep `review_state: reviewed`, `status: stable`, and `reviewed_on:` unchanged.
2. **Expand or refine:** rewrite `## Statement` and `## Citations` in place to the current state; re-derive `evidence_quality:`, update `as_of:` and `generated` (block YAML: `by: agent`, `at: "..."`), reset `review_state: unverified`, `status: draft`, and clear `reviewed_on:`.
3. **Contradict:** never silently overwrite a `reviewed` claim. Keep `status: stable`, set `review_state: disputed`, clear `reviewed_on:`, increment `open_contradictions:`, add the conflicting source to `## Citations`, and add `### CTR-xx <Short Contradiction Title>` under `## Contradictions` **inside the affected claim note only** (zero duplicate `CTR-xx` prose in the parent Fact; **never** encode a contradiction as a `verified[]` event):

   ```markdown
   ## Contradictions

   ### CTR-01 <Short Contradiction Title>
   > [!warning] Disputed — awaiting human resolution
   > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
   > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
   > - **Resolution needed:** Which claim reflects current truth?
   ```

   Surface the disputed claim to the user. IDs (`CTR-01`, `CTR-02`, …) are append-only within the claim and never reused.
4. **New:** create from `assets/template-claim.md` (`status: draft`, `review_state: unverified`, `fact: "[[<Parent Fact Title>]]"`, `evidence_quality:` derived from `## Citations`, block-YAML `generated`, `verified: []`, zero `sources:` array, zero `source_count:`). Do **not** add individual claim files to `<entry_hub>` (only parent Fact hubs belong on the MoC).

- **Review horizon (`stale_after:`):** Orthogonal to `evidence_quality` ("check again" != "weak/false"; OKF §5.5). Set `stale_after: "YYYY-MM-DD"` on a claim or synthesis fact only when the subject itself is time-bound or volatile — regardless of `high | medium | low` quality (for example dynamic/unpublished pricing, quotas, or capacity limits; fast-moving CLI/tool flags or benchmarks; contractual or statutory expiry dates). Omit `stale_after` (or leave `""`) for stable, timeless architecture or domain rules — never invent an artificial expiry date.

#### Stage (c) — Selective Fact Synthesis Refresh (`Option A`)

Edit the parent `knowledge/facts/` Synthesis Hub **only** when its topic-level `## Summary`, optional cross-claim comparative table, `## Related`, or synthesis `## Citations` must change:

- Parent Fact `review_state` tracks **synthesis review independently**: adding a new `grounded` detail claim does **not** reset a `reviewed` parent Fact to `unverified`, nor trigger `verified[]` drift.
- Re-flag the parent Fact (`review_state: unverified`, `status: draft`, clear `reviewed_on:`) only when `## Summary` or a comparison table substantively changes — or flag it (`review_state: stale` / `disputed`, keeping `status: stable`) if a child claim supporting its synthesis becomes `stale` or `disputed`.
- Never copy atomic claim sentences or `### CTR-xx` blocks into the parent Fact; the embedded ```` ```base ```` block under `## Claims` surfaces all linked claims live in Obsidian.

If the host opts in to a `KB Log <X>.md` (`type: utility`), append one dated entry per compile or verification step. Otherwise `Knowledge <X>.base` and TurboVault `audit_log` track changes.

### Resolving a Claim `### CTR-xx` Block

Once a human settles a disputed claim:

1. Update `## Statement`, `## Citations`, `evidence_quality:`, and `as_of:` to the resolved truth.
2. Delete the resolved `### CTR-xx` block (remove `## Contradictions` when empty) without reusing the ID, and decrement `open_contradictions:` (`0`).
3. Record the clarification in `## Citations` (e.g., `- **Primary Clarification:** User clarification (YYYY-MM-DD) — "..."`).
4. On explicit human sign-off, set `review_state: reviewed`, `status: stable`, `reviewed_on: YYYY-MM-DD`, and append a block-YAML entry (`by: "human:<id>"`, `at: "YYYY-MM-DDTHH:MM:SSZ"`) to `verified[]` (update `generated` only if the text was agent-edited before human sign-off).

### Cross-Layer Fan-Out After a Fact or Claim Correction

A corrected claim or fact is not finished until the new value reaches every dependent current-state layer:

- sibling or dependent claims and facts that cite or derive from the value (`## Statement`, `## Summary`, comparison tables, `## Citations`);
- `+<X>` entries and other wiki hubs (when Fact titles/summaries changed);
- host-owned notes that restate the value. Hand them over through the Reverse Fan-Out Hook (`references/archive-and-revise.md`, Section 3).

Leave immutable `sources/` originals and historical log entries untouched. Cite the explicit user clarification in `## Citations`. Verify with a residual sweep for the old value; only deliberate historical mentions may remain.

### Horizontal Enrichment

A compile is not done until new or changed Fact hubs link horizontally to related facts and masterdata, inline or under `## Related`. When a new topic fact appears, add see-also links from two or three related facts where meaningful. A non-substantive see-also link keeps `review_state: reviewed` and `reviewed_on:`.

## 4. Step 3 — Tier-2 Grounding, Single Human Review Gate, and Escalation

- **Tier-2 Grounding (`unverified → grounded`):** Run isolated Tier-2 grounding (`references/verify-and-lint.md`, Part 1, `mode: grounding`) on new or substantively changed `unverified` claims and facts, individually or as a batch (using Expedited Tier-2 Grounding for claims citing admissible empirical `cases/activities/` sections). When every atomic item scores `true` against `complete` primary citations or admissible empirical sections with zero contradictions against `reviewed` knowledge, advance `review_state: unverified → grounded`, `status: draft → stable`, append a block-YAML entry (`by: agent`, `at: "YYYY-MM-DDTHH:MM:SSZ"`) to `verified[]` (if `generated.at` is newer or no agent verification exists), and leave `reviewed_on:` empty.
- **Single Human Review Gate (`grounded → reviewed`):** Emit the **Standardized Grounding Spot-Check Briefing** (`references/verify-and-lint.md` §4a: ephemeral risk-ordered compact chat table `disputed → low → medium → high`, 1–2 line verbatim quotes) alongside the `Knowledge <X>.base` Review Queue state and request explicit approval. Only on explicit human approval promote the approved claims (`review_state: reviewed`, `status: stable`, `reviewed_on: YYYY-MM-DD`, append a block-YAML entry `by: "human:<id>"` / `at: "YYYY-MM-DDTHH:MM:SSZ"` to `verified[]`; parent Fact `review_state` stays independent under `Option A`). Never self-approve.
- **Review-Escalation Hook (batch/compile gaps only):**
  - Clean ingests settle quietly in `knowledge/claims/` and `knowledge/facts/` (`unverified` or `grounded`) and appear in `Knowledge <X>.base` — **zero** Backlog ticket is created.
  - Issues found during interactive chat/research are surfaced directly in chat.
  - When a batch compile/triage leaves unresolved gaps (`incomplete` raw sources, Tier-2 Grounding `null`/`false`, `disputed` conflicts, `stale` cascades, or expired `stale_after`), emit the **Review-Escalation Hook** payload (`{items: [{path, reason, summary}]}`) so the host bundles them into at most one open unmilestoned `fact-review` ticket (or prints them in chat for non-Backlog hosts).
