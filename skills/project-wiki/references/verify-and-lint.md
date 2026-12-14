# Verification, Core Wiki Lint, and Retrieval

Use this reference for grounding verification, the Core Wiki Lint cycle (Checks 1–14), `validate_vault` / `okf_validate` checks, and the TurboVault retrieval trust playbook. Do **not** create `check.py`, `search.py`, or any external epistemic store. Workflow lints (cases, dossiers, backlog, communication links) belong to the host skill and are not repeated here.

---

## Part 1 — Grounding Verification (`mode: grounding`)

### 1. Mode and Triggers

- **Only mode in the core:** `grounding`. It verifies that every factual claim in a target `knowledge/claims/` or `knowledge/facts/` note is supported by its `## Citations` (tracing critical facts, figures, dates, and legal citations to `sources/` `type: raw`, `conversion_status: complete` text, or to an admissible `cases/activities/` or host-designated empirical section per Hard Rule 4), with zero bare assertions and no contradiction against active `reviewed` knowledge.
- **Default Tier-2 triggers (agent-executed):**
  - `knowledge/claims/` and `knowledge/facts/` `review_state: unverified` notes to advance `unverified → grounded` (`status: draft → stable`) before human review (`grounded → reviewed`);
  - periodic semantic lint when invoked by the user or agent.
- Host workflows may add triggers for their own deliverables. Constraint checks against a host's acceptance criteria are owned by the host.

### 2. Core Epistemic Rules (Tier 1 and Tier 2)

- **Atomic decomposition:** break the target into atomic, **explicitly stated**, externally verifiable items $C_1 \dots C_n$. Exclude implicit assumptions and formatting. Assess each item independently; never bundle claims into one verdict.
- **TurboVault-only retrieval:** search with `exclude_paths: ["<wiki_root_prefix>archive/"]`, read active notes, and use `get_links(path, direction="outgoing")` for citations.
- **`analyze_grounding` is not a full citation check.** In shared vaults without `.turbovault.yaml`, TurboVault `4.1.0`/`4.2.0` counts only `[text](url)` Markdown links under a `## Citations` heading, never `[[wikilinks]]`. In standalone vaults with `.turbovault.yaml` (`immutable:`), it counts body `[[wikilinks]]` pointing into `immutable:` `sources/` folders, **but** ignores `cases/activities/` empirical links and section-level `#Heading` anchors. The `## Citations` body is the authoritative citation list; `get_links(target, direction="outgoing")` resolves the internal targets named there (alongside `topics:` and `fact:`). Use `analyze_grounding` at most as an optional claim-decomposition aid.
- **Tri-state verdict per item:**
  - `true`: explicit, unambiguous textual proof matching the exact scope, subject, and meaning, with `[[Note]]`, a section, page, or timestamp, and a short verbatim quote.
  - `false`: explicit contradiction or a scope mismatch (related but different), with the same evidence format.
  - `null`: no conclusive evidence in the notes read. Evidence stays `null`; never attach a decorative citation to an unverified claim.
- **No exhaustion rule:** never convert `null` to `false` because a search returned nothing. In an incomplete vault, absence of evidence is a gap.
- **Stagnation stop ($N = 3$):** after three search steps that change no verdict, stop, do not guess, and report the remaining `null` gaps.
- **Primary-evidence rule:** trace document-existence claims, figures, dates, legal citations, and empirical measurements to `sources/` (`type: raw`, `conversion_status: complete`), the current primary text, or an admissible `cases/activities/` section meeting Hard Rule 4's three criteria. Recompute numeric claims programmatically before relying on them, including figures inherited from earlier versions.
- **Three-way separation (Hard Rule 4):** `grounded` proves source faithfulness only — never source authority/current applicability and never human approval (`reviewed`).

### 3. Tier 1 vs. Tier 2 Execution

- **Tier 1 (ad hoc):** present a visible table in chat (`Item | Verdict | Evidence`). It is ephemeral unless the user asks to save it.
- **Tier 2 (isolated verifier subagent via `delegate_task`):**
  - **Pass only:** the vault name (`vault="<vault>"`), the wiki subtree (`<wiki_root_prefix>`), `mode: grounding`, the exact target path(s), and the cited paths (`get_links(target, direction="outgoing")`) and related claim/fact paths in scope. Never pass the working agent's rationale, assumptions, or conclusions.
  - **Verifier contract:** read the target and cited notes via TurboVault (excluding `archive/`); fetch external `[Title](url)` citations read-only via `web_extract`; decompose into atomic items; return an `Item | Verdict | Evidence` table; flag bare assertions, overlooked refutations, contradictions with `reviewed` knowledge, and internal inconsistencies; never apply the exhaustion rule; stop after three stagnant lookups.
  - **Parallel batches:** for multi-note runs, dispatch several verifiers with disjoint target sets and merge their tables before fixing gaps.
  - **Graceful fallback:** if `delegate_task` is unavailable, degrade to a strict Tier-1 evidence table and state prominently that independent Tier-2 verification did not run.

#### Expedited Tier-2 Grounding (Empirical Activity Citations)

When verifying a claim or fact whose `## Citations` rely on an `**Empirical:**` `cases/activities/` (or host-designated evidence) section:

1. **Admissibility & boundary check:** confirm the cited `[[<Activity>#<Section>]]` (or host-designated evidence note in non-case hosts such as `cs-project`) has `status != "superseded"` and satisfies all three Hard Rule 4 criteria — (a) reproducible command/script or local repo file + line range, (b) execution timestamp + tool/host/account context, and (c) verbatim observed output/exit codes — and reject any attempt to ground interpretations, hypotheses, or design recommendations as empirical evidence (`false` / scope rejection).
2. **Verbatim measurement check:** compare the target's `## Statement` and `description:` directly against the cited activity section's observed numbers, hardware specs, status codes, and scope (using `read_note(heading_equals=...)` plus surrounding activity summary/table if needed for method/timestamp confirmation).
3. **Programmatic arithmetic recomputation:** recompute every derived figure programmatically (for example `200 / 1.32 = 151.52h`, `200 / 2.73 = 73.26h`, `200 / 0.08 = 2500.00h`) and verify that `evidence_quality:` obeys the weakest-link rule (uncorroborated empirical measurement alone or composite `1`-source + `1`-empirical calculation = `medium`; empirical measurement + independent external/official confirmation = `high`; any informal `low` input caps the claim at `low` unless split).
4. **Zero external web search required:** self-observed system behavior grounded by an admissible activity requires no external web lookup; optional supplementary sources listed in `## Citations` are checked locally against `sources/` if present.
5. **Outcome:** on 100 % match with zero contradictions against `reviewed` knowledge, advance `review_state: unverified → grounded` (`status: draft → stable`, leaving `reviewed_on:` empty) and append a block-YAML verification entry (`by: agent`, `at: "YYYY-MM-DDTHH:MM:SSZ"`) to `verified[]`.

### 4. Where Verification Outcomes Live (no new note type)

- **`knowledge/claims/` and `knowledge/facts/`:** no verification tables inside note bodies. When 100 % of atomic items score `true` against `complete` primary citations (or admissible empirical `cases/activities/` sections) with zero conflicts:
  - Set `review_state: grounded`, `status: stable` (leaving `reviewed_on:` empty).
  - Append a block-YAML entry (`by: agent`, `at: "YYYY-MM-DDTHH:MM:SSZ"`) to `verified[]` (ensuring `max(verified[].at) >= generated.at` so `validate_vault(checks=["lifecycle"])` sees zero review drift).
  - Keep parent `knowledge/facts/` `review_state` independent (`Option A`): grounding a child claim never resets or mutates a `reviewed` parent Fact's `review_state` unless synthesis prose changed or a conflict/staleness emerged.
- Otherwise fix flagged gaps directly, set `review_state: disputed` (`status: stable`, `open_contradictions:` + `### CTR-xx` inside the affected claim note only; never encode contradictions in `verified[]`), or emit a `grounding_gap` item via the Review-Escalation Hook. Show the verifier summary in the review dialog. Append `- YYYY-MM-DD | verified | [[Note]] — grounded against citations` to `KB Log <X>.md` only when the host opted in.

### 4a. Standardized Grounding Spot-Check Briefing (`grounded → reviewed`)

To scale human sign-off (`1–2 minutes` per Fact across ~4–6 claims without opening up to ~10 full raw documents), emit a compact **Spot-Check Briefing** directly in chat alongside the `Knowledge <X>.base` Review Queue summary (ephemeral chat surface; source evidence already lives in `knowledge/claims/*.md`, so never create a separate briefing note):

1. **Risk-ordered compact chat table:** Sort rows strictly by risk regardless of claim ID order — **(1) `disputed` (`open_contradictions > 0`) first** (always **Blocker** at top regardless of `evidence_quality`), **(2) `low`** (requires explicit accept/caveat/hold decision), **(3) `medium`** (single primary/official source, uncorroborated empirical measurement, or 1+1 composite claim), **(4) `high`** (`>= 2` independent primary, official, or empirical sources). Include 1–2 line verbatim quotes (using `[...]` if trimmed) matching `## Citations`:

   | Claim | Quality | Verbatim Spot-Check | Action |
   |---|---|---|---|
   | `CLM-xxx`: `<concise proposition>` | `disputed` (`CTR-01`) | [[Source A#Heading]] — `"..."` vs. [[Source B#Heading]] — `"..."` | Resolve Blocker |
   | `CLM-yyy`: `<concise proposition>` | `low` | **Community:** [[Source C#Heading]] — `"..."` | Accept w/ caveat / Hold? |
   | `CLM-www`: `<concise proposition>` | `medium` | **Empirical:** [[Activity#Heading]] — `"..."` | Approve |
   | `CLM-zzz`: `<concise proposition>` | `high` | **Primary Official:** [[Source D#Heading]] — `"..."` (+ [[Source E#Heading]]) | Approve |

   For complex `disputed` (`### CTR-xx`) conflicts, place one short detail bullet directly below the table rather than expanding cells.

2. **Granular claim promotion & authority preservation:** Agents **never** self-approve `review_state: reviewed`, set `reviewed_on:`, or append `human:<id>` to `verified[]`. Only upon explicit user approval (per claim, batch, or table row):
   - On each **explicitly approved** `knowledge/claims/*.md`: set `review_state: reviewed` (keeping `status: stable`), set `reviewed_on: YYYY-MM-DD`, update `updated: YYYY-MM-DD`, and append a block-YAML entry (`by: "human:<id>"`, `at: "YYYY-MM-DDTHH:MM:SSZ"`) to `verified[]` (`generated.at <= max(verified[].at)`).
   - Claims placed on hold stay `review_state: grounded` (`status: stable`); rejected claims move to `review_state: unverified` (`status: draft`) or `status: deprecated` (`+ superseded_by:`) as directed.
   - Keep parent `knowledge/facts/` `review_state` **independent (`Option A` synthesis review)**: approving child claims does **not** auto-promote an unreviewed parent Fact to `reviewed`, and does **not** dirty an already-`reviewed` parent Fact unless its `## Summary`/comparison table changed or a supporting child claim turned `disputed` / `stale`.

### 5. Configurability

1. **Skill default:** grounding for `unverified → grounded` before human review (`grounded → reviewed`); no other automatic triggers.
2. **Project override (`Project AGENTS.md`):** may tighten or relax the triggers.

---

## Part 2 — Core Wiki Lint

### Rules for Every Query

1. **Scope:** every Core query uses the positive-list Core scope predicate in `SKILL.md` (Binding Contract) — covering `sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md` (default `INDEX.md`), and `Bookmarks %.md`, excluding `archive/`. No `exclude_subpaths` list is needed; host-owned folders are ignored automatically. Exceptions: Check 12 and Check 13 scan `<wiki_root_prefix>%` minus `<wiki_root_prefix>archive/%` across the full project vault.
2. **Flat single-table SQL only.** Never write nested `NOT IN (SELECT … FROM files)` subqueries, which hit GlueSQL's timeout on medium vaults. On mixed vaults, never run unguarded `['key']` or `LIKE` against nullable map/list columns (`generated`, `verified[]`): filter flat materialized scalars (`review_state`, `evidence_quality`, `stale_after`), or guard `generated['by']` / `CAST(verified AS TEXT)` with `CASE WHEN <col> IS NOT NULL THEN ... ELSE '' END` (or filter by `type = 'claim'` in a subquery first).
3. **`COALESCE` null safety:** wrap optional columns as `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0`. Never write `(<col> IS NULL OR <col> = '')`, a bare `OR <col> > 0`, or a bare `<nullable_col> <= '...'` (use `COALESCE(stale_after, '9999-12-31') <= '<TODAY>'`; GlueSQL drops rows where a nullable `OR` branch evaluates `NULL <= ...`).

**Bulk link-graph shortcut (Checks 3, 5, 7, 11, 13, 14):** the `links` table is flat SQL too. One paged query replaces many `get_links` calls:

```sql
SELECT source, target, link_type, is_valid FROM links
WHERE source LIKE '<wiki_root_prefix>%'
  AND source NOT LIKE '<wiki_root_prefix>archive/%'
ORDER BY source, target
```

Page with `LIMIT`/`OFFSET` until exhausted. `links` stores resolved edges only, so broken-link detection must run through paginated `graph_report(kind="broken_links")` (Check 12). `source` is the full path of the linking note; `target` is the link text as written, a bare note name that may carry a `#heading` suffix. Compare `target` to basenames after stripping `#…`, never to paths.

### Rendering Examples (executable)

Two bindings rendered literally. Binding A is a shared vault; binding B is a standalone/vault-root wiki.

Binding A — `wiki_root: projects/epistemic-kb-projects/`, `exclude_subpaths: [backlog/, cases/, dossiers/]`:

```sql
SELECT path FROM files
WHERE path LIKE 'projects/epistemic-kb-projects/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/archive/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/backlog/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/cases/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/dossiers/%'
```

Binding B — `wiki_root: .` (or `""`), `wiki_root_prefix: ""`, `exclude_subpaths: [backlog/, cases/]`:

```sql
SELECT path FROM files
WHERE path LIKE '%'
  AND path NOT LIKE 'archive/%'
  AND path NOT LIKE 'backlog/%'
  AND path NOT LIKE 'cases/%'
```

### The Checks

Checks 1–13 retain baseline numbering; Check 14 adds Claim-Hub & OKF integrity. Host-owned checks are not part of the core.

**Check 1 — YAML parse guard & inbox hygiene.** Every non-inbox wiki note (including `<entry_hub>.md`, default `INDEX.md`, which carries `type: moc`) has a `type:`. Notes missing it usually have an unquoted `: ` in a scalar, which makes TurboVault drop the frontmatter silently.

```sql
SELECT path, type FROM files
WHERE (path LIKE '<wiki_root_prefix>sources/%'
    OR path LIKE '<wiki_root_prefix>knowledge/%'
    OR path = '<wiki_root_prefix><entry_hub>.md'
    OR path LIKE '<wiki_root_prefix>Bookmarks %.md')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND COALESCE(type, '') = ''
```

Expect 0 rows. Inbox notes carry no classification or lifecycle frontmatter (`type`, `status`, `updated`); unclassified drops carry zero frontmatter, while a capture-skill note (`document-intake`) carries the source fields only — see *The Inbox Handover* in `references/ingest-and-compile.md` §2:

```sql
SELECT path, type, status, updated FROM files
WHERE path LIKE '<wiki_root_prefix>inbox/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND (type IS NOT NULL OR status IS NOT NULL OR updated IS NOT NULL)
```

Expect 0 rows.

**Check 2 — Folder ↔ `type:` / `raw_type:` matrix, `status:`/`review_state:` enums & `sources IS NULL`.** Inventory of all active wiki notes (reused by Checks 4, 6, and 8):

```sql
SELECT path, type, raw_type, conversion_status, status, review_state, claim_id, evidence_quality, fact, sources, description FROM files
WHERE (path LIKE '<wiki_root_prefix>sources/%'
    OR path LIKE '<wiki_root_prefix>knowledge/%'
    OR path = '<wiki_root_prefix><entry_hub>.md'
    OR path LIKE '<wiki_root_prefix>Bookmarks %.md')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
ORDER BY path
```

Positive-list scoping automatically excludes host-owned files (`AGENTS.md`, `conventions.md`, `cases/`, `domains/`, `dossiers/`, `backlog/`, etc.).

Compare in context against the matrix in `SKILL.md` (`sources IS NULL` across **every** active wiki note — provenance lives exclusively in body `## Citations`):

- `sources/{documents,communication,online,braindumps}/` → `type = 'raw'`, 1:1 `raw_type` match (`document | communication | online | braindump`), `conversion_status IN ('complete', 'incomplete')`, `status IS NULL`, `review_state IS NULL`, `sources IS NULL`.
- Any active note matching `%/sources/raw/%` or `%/sources/derived/%` is a **failure** (unless exempted by an active host Legacy `v3.0.x` Guard).
- `knowledge/facts/` → `type = 'fact'` (optional `utility` for an opted-in `KB Log <X>.md`; `type: moc` is invalid here); OKF `status IN ('draft', 'stable', 'deprecated')`, `review_state IN ('unverified', 'grounded', 'reviewed', 'stale', 'disputed')`, `sources IS NULL`.
- `knowledge/claims/` → `type = 'claim'`, `status IN ('draft', 'stable', 'deprecated')`, `review_state IN ('unverified', 'grounded', 'reviewed', 'stale', 'disputed')`, `evidence_quality IN ('high', 'medium', 'low')`, `fact` non-empty, unique `claim_id`, `sources IS NULL`.
- `knowledge/masterdata/` → `type = 'masterdata'`; `class IN ('contact', 'asset', 'system', 'schedule', 'glossary')`; OKF `status IN ('draft', 'stable', 'deprecated')`, `review_state IN ('unverified', 'reviewed', 'stale')`, `evidence_quality IS NULL`, `sources IS NULL`.
- Root hubs → `moc` (entry hub) and `bookmarks` (`Bookmarks <X>.md`). Host-owned root utilities rendered by a workflow skill (`Tasks <X>.md` / `Aufgaben <X>.md`, `Chronology <X>.md` / `Chronologie <X>.md`, both `type: utility`) are legitimate: report them to the host rather than flagging them as a wiki defect. Their content rules belong to the workflow skill's lint.

**Check 3 — Identifier isolation.** Wiki notes carry no `case_id` and no `dossier_id`, unconditionally (covering `sources/communication/` too, except on Legacy `v3.0.x` Guard projects):

```sql
SELECT path, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND (case_id IS NOT NULL OR dossier_id IS NOT NULL)
```

Expect 0 rows. An empty `case_id: ""` also counts as a violation: delete the line.

**Check 4 — Filename, Claim ID & description conventions.** Using the Check 2 inventory (plus `archive/` claim IDs to prevent ID reuse):

- `sources/{documents,communication,braindumps}/` notes match `YYYYMMDD <Title>.md` and `sources/online/` notes match `<Title> YYYYMMDD.md` (legacy `YYYY-MM-DD <Title>.md` filenames remain tolerated across all `sources/` subfolders), without any `<CASE-ID>` prefix.
- No `Draft`, `Entwurf`, `WIP`, or `Final` token appears in any filename under `knowledge/facts/` or `knowledge/claims/`.
- Every `knowledge/claims/` note matches `<CLM-ID> <Short Claim Title>.md` (`CLM-001`, `CLM-002`, …, 3-digit zero-padded, comma-free, no `<Short Fact Stem> - ` prefix), its `claim_id:` equals the filename's `<CLM-ID>` prefix, `claim_id` is unique across the project, and `description:` does **not** start with `"Atomic claim — "`.

**Check 5 — Completeness & backlinks.**

- **Entry-hub indexing:** `<entry_hub>.md` (or a host hub) links every `knowledge/facts/` Synthesis Hub — **never** individual `knowledge/claims/` notes (preventing hub bloat). `.base`-navigated folders (`sources/` via `Sources <X>.base`, `knowledge/masterdata/` via `Knowledge <X>.base` `Masterdata` view) do **not** require `topics: ["[[<entry_hub>]]"]` or direct links from `<entry_hub>.md` in standalone/embedded vaults, though curated masterdata links remain allowed. Fetch `<entry_hub>.md` outgoing links and compare against parent `fact` basenames:

  ```sql
  SELECT source, target FROM links
  WHERE source = '<wiki_root_prefix><entry_hub>.md'
  ORDER BY target
  ```

- **Horizontal fact linkage:** when `knowledge/facts/` holds two or more facts, each `fact` links to at least one other fact or masterdata note:

  ```sql
  SELECT source, target FROM links
  WHERE source LIKE '<wiki_root_prefix>knowledge/facts/%'
    AND source NOT LIKE '<wiki_root_prefix>archive/%'
  ORDER BY source, target
  ```

- **Unprocessed raw sources:** a `complete` raw source with no active incoming link has not been compiled or linked yet. Find candidates with the query below, then call `get_links(path, direction="incoming")` on each, **discard any source starting with `<wiki_root_prefix>archive/%`**, and report rows with `0` remaining active edges as advisory unprocessed candidates (zero processing flags added to raw frontmatter):

  ```sql
  SELECT path, raw_type, conversion_status FROM files
  WHERE path LIKE '<wiki_root_prefix>sources/%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND path NOT LIKE '<wiki_root_prefix><subpath>%'
    AND conversion_status = 'complete'
  ```

**Check 6 — Gates, enums, `(status, review_state)` coupling, required fields & retired keys (`COALESCE`-safe).**

Two fields carry no SQL predicate here because their shape is a list, so read them by eye when a raw note is suspected: `suggested_cases:` must be gone after ingest (it is a stage-1 proposal, not a source property) and `scan_issues:` must never be an empty list — a capture either has something to say or leaves the field out.

```sql
SELECT path, type, raw_type, conversion_status, status, review_state, claim_id, evidence_quality, source_count, fact, stale_after, created, published, source_date, source, document_type, retrieved, reviewed_on, superseded_by, class, scope FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND ((COALESCE(type, '') = 'raw' AND (
          status IS NOT NULL
       OR review_state IS NOT NULL
       OR created IS NOT NULL
       OR published IS NOT NULL
       OR document_type IS NOT NULL
       OR COALESCE(conversion_status, '') NOT IN ('complete', 'incomplete')
       OR COALESCE(raw_type, '') NOT IN ('document', 'communication', 'online', 'braindump')
       OR (COALESCE(raw_type, '') IN ('document', 'communication', 'braindump') AND COALESCE(source_date, '') = '')
       OR (COALESCE(raw_type, '') = 'online' AND COALESCE(retrieved, '') = '')
       OR COALESCE(source, '') = ''))
    OR (COALESCE(type, '') IN ('fact', 'claim') AND (
          COALESCE(status, '') NOT IN ('draft', 'stable', 'deprecated')
       OR COALESCE(review_state, '') NOT IN ('unverified', 'grounded', 'reviewed', 'stale', 'disputed')
       OR (COALESCE(status, '') != 'deprecated' AND (
             (COALESCE(review_state, '') = 'unverified' AND COALESCE(status, '') != 'draft')
          OR (COALESCE(review_state, '') != 'unverified' AND COALESCE(status, '') != 'stable')))))
    OR (COALESCE(type, '') = 'claim' AND (
          COALESCE(claim_id, '') = ''
       OR COALESCE(fact, '') = ''
       OR COALESCE(evidence_quality, '') NOT IN ('high', 'medium', 'low')
       OR source_count IS NOT NULL))
    OR (COALESCE(type, '') IN ('fact', 'claim') AND COALESCE(review_state, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
    OR (COALESCE(type, '') IN ('fact', 'claim') AND COALESCE(status, '') = 'deprecated' AND COALESCE(superseded_by, '') = '')
    OR (COALESCE(type, '') = 'masterdata' AND (
          COALESCE(class, '') NOT IN ('contact', 'asset', 'system', 'schedule', 'glossary')
       OR COALESCE(status, '') NOT IN ('draft', 'stable', 'deprecated')
       OR COALESCE(review_state, '') NOT IN ('unverified', 'reviewed', 'stale')
       OR (COALESCE(status, '') != 'deprecated' AND (
             (COALESCE(review_state, '') = 'unverified' AND COALESCE(status, '') != 'draft')
          OR (COALESCE(review_state, '') IN ('reviewed', 'stale') AND COALESCE(status, '') != 'stable')))
       OR (COALESCE(review_state, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
       OR evidence_quality IS NOT NULL))
    OR (COALESCE(type, '') IN ('fact', 'claim') AND scope IS NOT NULL))
```

Expect 0 rows. Also verify in context from the Check 2 / Check 6 results that `sources IS NULL` holds everywhere, any non-empty `stale_after` is a valid `YYYY-MM-DD` ISO date (omitted or empty `""` is valid as OKF §11.2 null), and `verified[]` on `fact` / `claim` uses block-YAML entries (`by: agent` / `by: "human:<id>"`) and never encodes contradictions (`### CTR-xx` lives strictly in `review_state: disputed` + `open_contradictions:` inside the claim body). *(Note: if a `deprecated` claim/fact is retired outright without a replacement, leave `superseded_by: ""` and archive it immediately per `references/archive-and-revise.md` rather than writing a non-resolving sentinel string, which triggers a `validate_vault(checks=["lifecycle"])` warning under Check 14.)*

**Check 7 — `deprecated` & external/empirical `superseded` → `stale` cascade.**

1. **Internal wiki deprecations:**
   ```sql
   SELECT path, type, superseded_by FROM files
   WHERE path LIKE '<wiki_root_prefix>%'
     AND path NOT LIKE '<wiki_root_prefix>archive/%'
     AND path NOT LIKE '<wiki_root_prefix><subpath>%'
     AND type IN ('fact', 'claim')
     AND status = 'deprecated'
   ```
2. **External decisions & empirical activity supersessions (Host Check 2b / External Supersession Hook):** Process every path passed from host Check 2b (`superseded` / `rejected` / `deprecated` `backlog/decisions/` and `status: superseded` empirical `cases/activities/` notes — or host-designated empirical evidence notes). If Core Wiki Lint runs standalone without a host lint pass, fetch active claims and facts with the Core scope predicate plus their outgoing edges from the `links` table:
   ```sql
   SELECT path, type FROM files
   WHERE (path LIKE '<wiki_root_prefix>knowledge/claims/%'
       OR path LIKE '<wiki_root_prefix>knowledge/facts/%')
     AND path NOT LIKE '<wiki_root_prefix>archive/%'
     AND path NOT LIKE '<wiki_root_prefix><subpath>%'
     AND type IN ('claim', 'fact')
     AND COALESCE(status, '') != 'deprecated'
   ORDER BY path
   ```
   ```sql
   SELECT source, target FROM links
   WHERE (source LIKE '<wiki_root_prefix>knowledge/claims/%'
       OR source LIKE '<wiki_root_prefix>knowledge/facts/%')
     AND source NOT LIKE '<wiki_root_prefix>archive/%'
   ORDER BY source, target
   ```
   Keep active rows from the first query, resolve any cited target outside `sources/` and `knowledge/` (such as `cases/activities/` or decision notes regardless of `evidence_quality`), and verify its `status` is not `superseded`, `rejected`, or `deprecated`.
3. **Cascade (`claims` + affected `facts`):** For each returned `deprecated` or external `superseded` path, call `get_links(path, direction="incoming")`. Set every dependent active `knowledge/claims/` and `knowledge/facts/` note to `review_state: stale` (keeping `status: stable` and `reviewed_on:` unchanged until human re-review per Hard Rule 1). Whenever a `knowledge/claims/` note becomes `stale`, also inspect its parent `fact:` Synthesis Hub (`Option A`): if the Fact's `## Summary` or comparison table relies on that stale claim, set the parent Fact to `review_state: stale` (keeping `status: stable` and `reviewed_on:`). Complement in standalone vaults with `validate_vault(checks=["lifecycle", "stale"])`.

**Check 8 — Zero checkboxes & masterdata OKF hygiene.**

```sql
SELECT path, status, review_state, evidence_quality FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/masterdata/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND (evidence_quality IS NOT NULL
    OR COALESCE(review_state, '') NOT IN ('unverified', 'reviewed', 'stale'))
```

Expect 0 rows. Then run `query_tasks(path="<wiki_root>")` (use the vault root when `wiki_root` is `.`). Filter the returned task paths in context: keep those that start with `<wiki_root_prefix>` and are not under `archive/` or any `exclude_subpaths` entry. Expect zero. A hit inside `sources/` is reported but not edited.

**Check 9 — Open epistemic queue, Knowledge base & agent-executed housekeeping.**

1. Open queue query across `knowledge/facts/`, `knowledge/claims/`, and `knowledge/masterdata/` (substitute `<TODAY>` with literal `YYYY-MM-DD`):

```sql
SELECT path, type, evidence_quality, status, review_state, open_contradictions, as_of, stale_after, updated FROM files
WHERE (path LIKE '<wiki_root_prefix>knowledge/facts/%'
    OR path LIKE '<wiki_root_prefix>knowledge/claims/%'
    OR path LIKE '<wiki_root_prefix>knowledge/masterdata/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND COALESCE(status, '') != 'deprecated'
  AND ((type IN ('fact', 'claim') AND (
          review_state IN ('unverified', 'grounded', 'stale', 'disputed')
       OR COALESCE(open_contradictions, 0) > 0
       OR (COALESCE(stale_after, '') != '' AND COALESCE(stale_after, '9999-12-31') <= '<TODAY>')))
    OR (type = 'masterdata' AND review_state IN ('unverified', 'stale')))
ORDER BY type, path
```

Run `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")` and `view="Claims"`. Both must evaluate cleanly, and `"Review Queue"` must match the query above.

2. Advisory `incomplete` raw scan:

```sql
SELECT path, raw_type, conversion_status, updated FROM files
WHERE path LIKE '<wiki_root_prefix>sources/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND type = 'raw'
  AND conversion_status = 'incomplete'
```

3. Aging `unverified` housekeeping scan (substitute `<YYYY-MM-DD minus 30d>` with the literal ISO date 30 days before today):

```sql
SELECT path, type, status, review_state, updated FROM files
WHERE (path LIKE '<wiki_root_prefix>knowledge/facts/%'
    OR path LIKE '<wiki_root_prefix>knowledge/claims/%')
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND type IN ('fact', 'claim')
  AND COALESCE(status, '') != 'deprecated'
  AND review_state = 'unverified'
  AND updated < '<YYYY-MM-DD minus 30d>'
```

4. Bundle actionable items (`stale`, `disputed`, `open_contradictions > 0`, aging `unverified`, `incomplete` raw, expired `stale_after`) into the **Review-Escalation Hook** payload (`{items: [{path, reason, summary}]}`) and hand it to the host skill (or print it in chat for non-Backlog hosts).

**Check 10 — Archive isolation & `archived` tag.**

```sql
SELECT path FROM files
WHERE path LIKE '<wiki_root_prefix>archive/%'
```

```sql
SELECT path FROM tags
WHERE path LIKE '<wiki_root_prefix>archive/%'
  AND tag = 'archived'
```

Compare the two sets: every archived path must carry the tag. For each archived path, `get_links(path, direction="incoming")` must return zero links from outside `<wiki_root_prefix>archive/`.

**Check 11 — Host-edge residue after deprecation/supersession.** For every path returned by Check 7 or archived under Check 10, run `get_links(path, direction="incoming")`:

- sources under `<wiki_root_prefix>archive/` → ignore;
- sources under this wiki (not excluded) → must be repointed; this is a failure until fixed;
- active incoming links outside the wiki positive list (`sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md`, `Bookmarks %.md`) → host-owned; list them as the fan-out list for the host (Reverse Fan-Out Procedure, Step 4).

**Check 12 — Graph health (wiki root, no `exclude_subpaths` filter).** Consume **all pages** of `graph_report(kind="broken_links")` and `graph_report(kind="isolated_clusters")`. Keep entries whose path starts with `<wiki_root_prefix>` and does not start with `<wiki_root_prefix>archive/`. Do not filter out `exclude_subpaths`: broken links in host-owned notes under the wiki root are reported too, to the host. When evaluating `isolated_clusters` / orphans in standalone or embedded vaults, do **not** flag `.base`-navigated folders (`sources/`, `knowledge/masterdata/`) as orphans merely for lacking `topics: ["[[<entry_hub>]]"]` — active graph integrity relies on `claims → fact`, `facts ← <entry_hub>.md`, `cases ↔ domains/dossiers`, and `sources ← citations`. `find_stale_notes` is an advisory age signal over the same scope.

**Check 13 — `HeadingRef` integrity, section-anchor policy & basename clashes (wiki root, no `exclude_subpaths` filter).**

1. Fetch the heading references:

   ```sql
   SELECT source, target, is_valid FROM links
   WHERE source LIKE '<wiki_root_prefix>%'
     AND source NOT LIKE '<wiki_root_prefix>archive/%'
     AND link_type = 'HeadingRef'
   ```

   Flag every row with `is_valid = false`, whose `target` contains a newline or an unclosed `[[`, or whose `#Heading` anchor still carries inline Markdown backticks. Atomic claims are targeted directly as `[[CLM-xxx ...]]` (never via `[[Fact#CLM-xx]]` heading refs).
2. Detect basename clashes vault-wide (`SELECT path FROM files WHERE path NOT LIKE '<wiki_root_prefix>archive/%' AND (path LIKE '%/<stem>.md' OR path = '<stem>.md')` for each distinct unqualified stem). More than one row means a clash.
3. Verify each resolved `(target_path, anchor)` with `read_note(path=target_path, heading_equals=anchor)` (exact, case-sensitive, expecting `sections_matched == 1`). Because TurboVault strips inline Markdown backticks when indexing `heading_equals`, write `#Heading` anchors as plain text without inline backticks (1:1 parity).
4. **Section-anchor coverage vs. single-section exemption:** For every active claim citation in `## Citations` (using bulk `links` / `read_note`), require `[[<Target>#<Plain Heading>]] — "<quote>"` whenever the cited `sources/` or `cases/activities/` note contains `##` (H2+) subsections. Exempt short single-section raw notes (`sources/online/` or `sources/braindumps/` lacking `##` subsections), which may cite `[[Source]] — "<verbatim quote>"` without forcing synthetic `#H1` anchors (preserving `immutable:` on `sources/`). Flag any `L<start>–L<end>` citation anchor that lacks a `sha256:`-pinned immutable local target (never sole anchor on unpinned `sources/online/` captures lacking `sha256:`).
5. Same-document `[[#Heading]]` anchors are not in the `links` table. Verify them with `read_note` during grounding.

**Check 14 — Claim-Hub & OKF Integrity.**

1. **Parent Fact target integrity:** For every active note in `knowledge/claims/`, confirm its `fact:` wikilink resolves via `get_links(claim_path, direction="outgoing")` to an existing active `type: fact` note under `<wiki_root_prefix>knowledge/facts/`.
2. **Option 2a zero-duplication check:** Inspect `knowledge/facts/` notes to confirm they act as Synthesis Hubs (`## Summary`, optional comparison table, embedded ```` ```base ```` under `## Claims`) with **zero duplicated claim prose** (`### CLM-xx` blocks) and **zero `### CTR-xx` contradiction blocks** (`### CTR-xx` lives strictly inside `knowledge/claims/*.md`).
3. **TurboVault OKF & Drift Checks:** Run `validate_vault(checks=["sources", "stale", "lifecycle"])` (in standalone vaults; in shared vaults filter findings to `<wiki_root_prefix>`). Expect 0 errors/warnings for uningested raw notes in `immutable:` folders (detected via body wikilinks), unflagged `stale_after <= today()`, missing `superseded_by` on `status: deprecated`, or unflagged `generated.at > max(verified[].at)` review drift (`sources` frontmatter array remains `NULL`). Optionally run `okf_validate` on `knowledge/` (`conformant: true`).

### Completion Reporting

Report each check (1–14) as **passed**, **failed**, **not run**, or **not applicable**, with the exact tested scope. A partial predicate is not the full cycle. Schema integrity does not prove grounding, source authority, or human approval. Zero checkboxes are reported as "zero outside the excluded subpaths", never as "zero in the vault". Treat unverified configuration as an outstanding check.

**Legacy `v3.0.x` Guard pass-through:** When a host workflow declares an active Legacy `v3.0.x` Guard (unmigrated legacy `v3.0.x` project, or unmigrated shared-vault project prior to Option B standalone migration), unmigrated `sources/raw/`, `sources/derived/`, `type: document | transcript`, and legacy `status`-only `fact` notes report under Checks 2, 4, 5, 6, 9, and 14 as `not applicable (legacy guard)` / `known legacy exceptions`, not `failed`.

---

## Part 3 — TurboVault Retrieval Playbook & Trust Grading

Read `knowledge/facts/` for topic synthesis and `knowledge/claims/` for atomic claims (`Fact ↔ Claims` via `get_links` or `query_frontmatter_sql`); open `sources/` (`type: raw`) to verify critical figures, dates, deadlines, and legal citations. Keep **retrieval ranking**, **status / review_state labels**, **`evidence_quality`**, and **source authority / current applicability** strictly distinct — never treat search rank as proof.

### Mandatory Retrieval Trust Behavior

Always inspect `status`, `review_state`, `evidence_quality`, `open_contradictions`, `as_of`, `stale_after`, and `## Citations` before relying on any `type: claim` or `type: fact` note. Prefer `reviewed` first, then `grounded`:

| Lifecycle & Epistemic State | Required agent behavior |
|---|---|
| `review_state: reviewed` (`status: stable`, `open_contradictions == 0`) | Authoritative current state within its scope, `evidence_quality`, and `as_of` / `stale_after` validity. Still spot-check primary `sources/` for high-stakes figures, deadlines, and legal citations. |
| `review_state: grounded` (`status: stable`) | Usable in synthesis and answers, **must** include an explicit inline or footer disclosure naming `evidence_quality` (`high`, `medium`, or `low`) and stating that the claim is agent-grounded against `[[Source]]` and not yet human-reviewed. |
| `review_state: unverified` (`status: draft`) | **Never** present as established truth. Either verify against its citations / `sources/` first, or mark explicitly as an unverified extract. |
| `review_state: stale` (`status: stable`) or `stale_after <= today()` | Do not present as current established knowledge. **Must** re-verify against the superseding source or host decision record before use, or warn the user explicitly that the claim is stale. |
| `review_state: disputed` or `open_contradictions > 0` | Expose both conflicting claims with their sources (`### CTR-xx`); **never** silently pick one side as settled. |
| `status: deprecated` | Follow `superseded_by:` for current state; cite only when discussing historical state explicitly. |

### Evaluate dynamic views versus persisted knowledge

Before replacing persisted prose with an embedded Base or transclusion:

1. Use one representative fact and a distinctive claim phrase as the probe. Compare the current note with the candidate representation without changing the live standard prematurely.
2. Test Obsidian rendering and full-text search separately. Record whether the phrase returns the parent fact, a child note, both, or neither, and whether the result supplies the context needed to interpret the claim.
3. Read the parent through TurboVault `read_note`, search the phrase through the configured vault search, and evaluate the Base through `query_base`. Test any context-dependent expression in both its embedded and standalone use; report actual results rather than inferring parity from the UI.
4. Compare readability, citation navigation, grounding access, file-count growth, and maintenance cost.
5. Keep untested behavior as an open evaluation item before promoting a proposed schema or rendering contract.

### Retrieval Tools

- **Topic & claim search:** `search(query=..., exclude_paths=["<wiki_root_prefix>archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])` for Synthesis Hubs, or `{"key": "type", "value": "claim"}` (or omit filter to search facts, claims, and raw sources together).
- **Fact ↔ Claims traversal:** `get_links(fact_path, direction="incoming")` (filter to `knowledge/claims/`) or `query_frontmatter_sql` with `WHERE type = 'claim' AND COALESCE(fact, '') LIKE '%<Fact Title>%'`.
- **Live Knowledge view:** `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue" | "Claims" | "Weak Claims" | "Facts" | "Masterdata")`. Note: `query_base` evaluates `.base` files only, never embedded ```` ```base ```` blocks inside `.md` files.
- **Similar notes:** `find_similar(path=...)` to find earlier notes of the same shape.
- **Graph and citation chains:** `get_links(path, direction="outgoing" | "incoming")` and `get_related_notes(path=...)`.
- **Structured slices:** flat `query_frontmatter_sql` with the Core scope predicate (`COALESCE`-guarded on nullable scalars; use `CASE WHEN <col> IS NOT NULL THEN ... ELSE '' END` if filtering `generated['by']` or `CAST(verified AS TEXT)` across mixed note types).
