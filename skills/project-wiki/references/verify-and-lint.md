# Verification, Core Wiki Lint, and Retrieval

Use this reference for grounding verification, the Core Wiki Lint cycle, and the TurboVault retrieval playbook. Do **not** create `check.py`, `search.py`, or any external epistemic store. Workflow lints (cases, dossiers, backlog, communication) belong to the host skill and are not repeated here.

---

## Part 1 — Grounding Verification (`mode: grounding`)

### 1. Mode and Triggers

- **Only mode in the core:** `grounding`. It verifies that every factual claim in a target note is supported by its `## Citations` (and by primary `sources/raw/` text for critical facts, figures, dates, and legal citations), with zero bare assertions and no contradiction against active `reviewed` facts.
- **Default Tier-2 triggers:**
  - `knowledge/facts/` drafts before `draft → reviewed` (onboarding, promotions, and every compile batch);
  - dense or high-stakes `sources/derived/` notes;
  - periodic semantic lint.
- Host workflows may add triggers for their own deliverables. Constraint checks against a host's acceptance criteria are owned by the host.

### 2. Core Epistemic Rules (Tier 1 and Tier 2)

- **Atomic decomposition:** break the target into atomic, **explicitly stated**, externally verifiable items $C_1 \dots C_n$. Exclude implicit assumptions and formatting. Assess each item independently; never bundle claims into one verdict.
- **TurboVault-only retrieval:** search with `exclude_paths: ["<wiki_root_prefix>archive/"]`, read active notes, and use `get_links(path, direction="outgoing")` for citations.
- **Tri-state verdict per item:**
  - `true`: explicit, unambiguous textual proof matching the exact scope, subject, and meaning, with `[[Note]]`, a section, page, or timestamp, and a short verbatim quote.
  - `false`: explicit contradiction or a scope mismatch (related but different), with the same evidence format.
  - `null`: no conclusive evidence in the notes read. Evidence stays `null`; never attach a decorative citation to an unverified claim.
- **No exhaustion rule:** never convert `null` to `false` because a search returned nothing. In an incomplete vault, absence of evidence is a gap.
- **Stagnation stop ($N = 3$):** after three search steps that change no verdict, stop, do not guess, and report the remaining `null` gaps.
- **Primary-evidence rule:** trace document-existence claims, figures, dates, and legal citations to `sources/raw/` or the current primary text. `sources/derived/` is secondary. Recompute numeric claims programmatically before relying on them, including figures inherited from earlier drafts.

### 3. Tier 1 vs. Tier 2 Execution

- **Tier 1 (ad hoc):** present a visible table in chat (`Item | Verdict | Evidence`). It is ephemeral unless the user asks to save it.
- **Tier 2 (isolated verifier subagent via `delegate_task`):**
  - **Pass only:** the vault name (`vault="<vault>"`), the wiki subtree (`<wiki_root_prefix>`), `mode: grounding`, the exact target path(s), and the cited paths (`get_links(target, direction="outgoing")`) and fact paths in scope. Never pass the working agent's rationale, assumptions, or conclusions.
  - **Verifier contract:** read the target and cited notes via TurboVault (excluding `archive/`); fetch external `[Title](url)` citations read-only via `web_extract`; decompose into atomic items; return an `Item | Verdict | Evidence` table; flag bare assertions, overlooked refutations, contradictions with `reviewed` facts, and internal inconsistencies; never apply the exhaustion rule; stop after three stagnant lookups.
  - **Parallel batches:** for multi-note runs, dispatch several verifiers with disjoint target sets and merge their tables before fixing gaps.
  - **Graceful fallback:** if `delegate_task` is unavailable, degrade to a strict Tier-1 evidence table and state prominently that independent Tier-2 verification did not run.

### 4. Where Verification Outcomes Live (no new note type)

- **`knowledge/facts/`:** no verification tables in fact bodies. Fix flagged gaps directly, or set `status: disputed`. Show the verifier summary in the review dialog. Append `- YYYY-MM-DD | verified | [[Fact]] — grounded against citations` to `KB Log <X>.md` only when the host opted in.
- **Verified `sources/derived/` (dense notes):** an optional one-line note directly above `## Citations`, for example `*Verified YYYY-MM-DD (verifier subagent): 8/8 claims grounded against Citations.*`

### 5. Configurability

1. **Skill default:** grounding before `draft → reviewed`; no other triggers.
2. **Project override (`Project AGENTS.md`):** may tighten (for example, require verification on every derived note) or relax the triggers.

---

## Part 2 — Core Wiki Lint

### Rules for Every Query

1. **Scope:** every query starts from the Core scope predicate in `SKILL.md` (Binding Contract). Each `<subpath>` line repeats once per `exclude_subpaths` entry. Exceptions: Check 12 and Check 13 use the wiki-root scope without `exclude_subpaths`.
2. **Flat single-table SQL only.** Never write nested `NOT IN (SELECT … FROM files)` subqueries, which hit GlueSQL's timeout on medium vaults. Fetch small flat result sets and compare them in context.
3. **`COALESCE` null safety:** wrap optional columns as `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0`. Never write `(<col> IS NULL OR <col> = '')` or a bare `OR <col> > 0`.

**Bulk link-graph shortcut (Checks 3, 5, 7, 11, 13):** the `links` table is flat SQL too. One paged query replaces many `get_links` calls:

```sql
SELECT source, target, link_type, is_valid FROM links
WHERE source LIKE '<wiki_root_prefix>%'
  AND source NOT LIKE '<wiki_root_prefix>archive/%'
ORDER BY source, target
```

Page with `LIMIT`/`OFFSET` until exhausted. `links` stores resolved edges only, so broken-link detection must run through paginated `graph_report(kind="broken_links")` (Check 12). `source` is the full path of the linking note; `target` is the link text as written, a bare note name that may carry a `#heading` suffix. Compare `target` to basenames after stripping `#…`, never to paths.

### Rendering Examples (executable)

Two bindings rendered literally. Binding A is a shared vault; binding B is a vault-root wiki.

Binding A — `wiki_root: projects/epistemic-kb-projects/`, `exclude_subpaths: [backlog/, cases/, dossiers/]`:

```sql
SELECT path FROM files
WHERE path LIKE 'projects/epistemic-kb-projects/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/archive/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/backlog/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/cases/%'
  AND path NOT LIKE 'projects/epistemic-kb-projects/dossiers/%'
```

Binding B — `wiki_root: .`, `wiki_root_prefix: ""`, `exclude_subpaths: [wiki/, analysis/]`:

```sql
SELECT path FROM files
WHERE path LIKE '%'
  AND path NOT LIKE 'archive/%'
  AND path NOT LIKE 'wiki/%'
  AND path NOT LIKE 'analysis/%'
```

### The Checks

Checks are numbered as in the `knowledge-project` baseline so that cross-references remain stable. Host-owned checks from the baseline are not part of the core.

**Check 1 — YAML parse guard & inbox hygiene.** Every non-inbox note has a `type:`. Notes missing it usually have an unquoted `: ` in a scalar, which makes TurboVault drop the frontmatter silently. Ignore `AGENTS.md`, `conventions.md`, and `INDEX.md` at the wiki root.

```sql
SELECT path, type FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND path NOT LIKE '<wiki_root_prefix>inbox/%'
  AND path NOT LIKE '<wiki_root_prefix>AGENTS.md'
  AND path NOT LIKE '<wiki_root_prefix>conventions.md'
  AND path NOT LIKE '<wiki_root_prefix>INDEX.md'
  AND COALESCE(type, '') = ''
```

Expect 0 rows. Inbox must carry no frontmatter:

```sql
SELECT path, type, status, updated FROM files
WHERE path LIKE '<wiki_root_prefix>inbox/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND (type IS NOT NULL OR status IS NOT NULL OR updated IS NOT NULL)
```

Expect 0 rows.

**Check 2 — Folder ↔ `type:` matrix, `status:` enums & `sources IS NULL`.** Inventory of all active wiki notes (this result is reused by Checks 4, 6, and 8):

```sql
SELECT path, type, status, sources FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND path NOT LIKE '<wiki_root_prefix>inbox/%'
  AND path NOT LIKE '<wiki_root_prefix>AGENTS.md'
  AND path NOT LIKE '<wiki_root_prefix>conventions.md'
  AND path NOT LIKE '<wiki_root_prefix>INDEX.md'
ORDER BY path
```

The three root-manual exclusions mirror Check 1: those files are host-owned, carry no wiki `type:`, and belong to the host skill's manual audit, not to this matrix.

Compare in context against the matrix in `SKILL.md`:

- `sources/raw/{documents,articles,papers}/` → `type` `document` or `transcript`; `status` `raw` or `incomplete`.
- `sources/derived/` → `type` `extract`, `research`, or `analysis`; `status` `current` or `superseded`.
- `knowledge/facts/` → `type` `fact` (optional `utility` for an opted-in `KB Log <X>.md`; `type: moc` is invalid here); `status` `draft`, `reviewed`, `stale`, `disputed`, or `superseded`.
- `knowledge/masterdata/` → `type` `masterdata`; `status` absent.
- Root hubs → `moc` (entry hub) and `bookmarks` (`Bookmarks <X>.md`). Host-owned root utilities rendered by a workflow skill (`Tasks <X>.md` / `Aufgaben <X>.md`, `Chronology <X>.md` / `Chronologie <X>.md`, both `type: utility`) are legitimate: report them to the host rather than flagging them as a wiki defect. Their content rules belong to the workflow skill's lint.
- `sources` must be NULL on every wiki note.

**Check 3 — Identifier isolation.** Wiki notes carry no `case_id` and no `dossier_id`, unconditionally:

```sql
SELECT path, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND (case_id IS NOT NULL OR dossier_id IS NOT NULL)
```

Expect 0 rows. An empty `case_id: ""` also counts as a violation: delete the line.

**Check 4 — Filename conventions.** Using the Check 2 inventory: raw sources under `sources/raw/{documents,articles,papers}/` are named `YYYY-MM-DD <Title>.md`; derived notes are `YYYY-MM-DD <Title>.md` or `<Title>.md`; no raw or derived filename carries a host identifier prefix; no `Draft`, `Entwurf`, `WIP`, or `Final` token appears in a fact filename.

**Check 5 — Completeness & backlinks.**

- Entry-hub indexing: every `fact` and `masterdata` note is linked from the entry hub or a host hub. Fetch the entry hub's outgoing links and compare them with the note basenames:

  ```sql
  SELECT source, target FROM links
  WHERE source = '<wiki_root_prefix><entry_hub>.md'
  ORDER BY target
  ```

- Horizontal fact linkage: when `knowledge/facts/` holds two or more facts, each `fact` links to at least one other fact or masterdata note:

  ```sql
  SELECT source, target FROM links
  WHERE source LIKE '<wiki_root_prefix>knowledge/facts/%'
    AND source NOT LIKE '<wiki_root_prefix>archive/%'
  ORDER BY source, target
  ```

- Unprocessed raw sources: a `raw` source with no incoming link has not been compiled yet. Find candidates with the query below, then call `get_links(raw_path, direction="incoming")` on each:

  ```sql
  SELECT path, status FROM files
  WHERE path LIKE '<wiki_root_prefix>sources/raw/%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND path NOT LIKE '<wiki_root_prefix><subpath>%'
    AND status = 'raw'
  ```

  This check is advisory. Report the count, and do not change the raw frontmatter.

**Check 6 — Gates, enums & retired fields (`COALESCE`-safe).**

```sql
SELECT path, type, status, reviewed_on, superseded_by, class, scope FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND ((COALESCE(status, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
    OR (COALESCE(status, '') = 'superseded' AND COALESCE(superseded_by, '') = '')
    OR (COALESCE(type, '') = 'masterdata' AND COALESCE(class, '') NOT IN ('contact', 'asset', 'system', 'schedule', 'glossary'))
    OR (COALESCE(type, '') = 'masterdata' AND status IS NOT NULL)
    OR (COALESCE(type, '') = 'fact' AND scope IS NOT NULL))
```

Expect 0 rows. `reviewed` requires `reviewed_on:`; `superseded` requires `superseded_by:`; masterdata has a valid `class` and no `status`; facts carry no `scope`.

**Check 7 — `superseded` → `stale` cascade.**

```sql
SELECT path, type, superseded_by FROM files
WHERE path LIKE '<wiki_root_prefix>%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND status = 'superseded'
```

For each returned path, call `get_links(path, direction="incoming")`. Set every dependent active `knowledge/facts/` note to `status: stale` (Hard Rule 1: no `reviewed_on:` change until a human re-reviews).

**Check 8 — Zero checkboxes & masterdata status hygiene.**

```sql
SELECT path, status FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/masterdata/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND status IS NOT NULL
```

Expect 0 rows. Then run `query_tasks(path="<wiki_root>")` (use the vault root when `wiki_root` is `.`). Filter the returned task paths in context: keep those that start with `<wiki_root_prefix>` and are not under `archive/` or any `exclude_subpaths` entry. Expect zero. A hit inside `sources/raw/` is reported but not edited.

**Check 9 — Open epistemic queue & Knowledge base.**

```sql
SELECT path, status, open_contradictions, as_of FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/facts/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND type = 'fact'
  AND (status IN ('draft', 'stale', 'disputed') OR COALESCE(open_contradictions, 0) > 0)
```

Then run `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")`. It must evaluate cleanly and match the query above.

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

**Check 11 — Host-edge residue after supersession.** For every path returned by Check 7 or archived under Check 10, run `get_links(path, direction="incoming")`:

- sources under `<wiki_root_prefix>archive/` → ignore;
- sources under this wiki (not excluded) → must be repointed; this is a failure until fixed;
- sources under an `exclude_subpaths` entry → host-owned; list them as the fan-out list for the host (Reverse Fan-Out Procedure, Step 4).

**Check 12 — Graph health (wiki root, no `exclude_subpaths` filter).** Consume **all pages** of `graph_report(kind="broken_links")` and `graph_report(kind="isolated_clusters")`. Keep entries whose path starts with `<wiki_root_prefix>` and does not start with `<wiki_root_prefix>archive/`. Do not filter out `exclude_subpaths`: broken links in host-owned notes under the wiki root are reported too, to the host. `find_stale_notes` is an advisory age signal over the same scope.

**Check 13 — `HeadingRef` integrity & basename clashes (wiki root, no `exclude_subpaths` filter).**

1. Fetch the heading references:

   ```sql
   SELECT source, target, is_valid FROM links
   WHERE source LIKE '<wiki_root_prefix>%'
     AND source NOT LIKE '<wiki_root_prefix>archive/%'
     AND link_type = 'HeadingRef'
   ```

   Flag every row with `is_valid = false`, or whose `target` contains a newline or an unclosed `[[`.
2. Detect basename clashes. Obsidian resolves an unqualified `[[Stem]]` **vault-wide**, so the candidate set must be vault-wide too — a wiki note clashing with a note outside the wiki root is a real clash. For each distinct stem (the part of the target before `#`, when it contains no `/`), run:

   ```sql
   SELECT path FROM files
   WHERE path NOT LIKE '<wiki_root_prefix>archive/%'
     AND (path LIKE '%/<stem>.md' OR path = '<stem>.md')
   ```

   More than one row means a clash. Disambiguate with a specific note name or a path-qualified link. Step 1 stays scoped to the wiki root because only wiki notes carry the `HeadingRef` rows under review; step 2 deliberately is not.
3. Verify each resolved `(target_path, anchor)` with `read_note(path=target_path, heading_equals=anchor)` (exact, case-sensitive). A broken anchor is one where `sections_matched == 0`.
4. Same-document `[[#Heading]]` anchors are not in the `links` table. Verify them with `read_note` during grounding.

### Completion Reporting

Report each check as **passed**, **failed**, **not run**, or **not applicable**, with the exact tested scope. A partial predicate is not the full cycle. Schema integrity does not prove grounding or approval. Zero checkboxes are reported as "zero outside the excluded subpaths", never as "zero in the vault". Treat unverified configuration as an outstanding check.

---

## Part 3 — TurboVault Retrieval Playbook

Read `knowledge/facts/` and `sources/derived/` first; open `sources/raw/` to verify critical claims. Never treat ranking signals as proof.

- **Topic search:** `search(query=..., exclude_paths=["<wiki_root_prefix>archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])`. Omit the filter to include derived and raw notes too.
- **Live Knowledge view:** `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue" | "Facts" | "Masterdata")`.
- **Similar notes:** `find_similar(path=...)` to find earlier notes of the same shape.
- **Graph and citation chains:** `get_links(path, direction="outgoing" | "incoming")` and `get_related_notes(path=...)`.
- **Structured slices:** flat `query_frontmatter_sql` with the Core scope predicate.
