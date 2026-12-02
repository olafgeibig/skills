# Verification, TurboVault-Native Lint, and Retrieval

Use this reference for two-tier epistemic verification (Knowledge Grounding and Constraint Satisfaction), the 100% TurboVault-native Lint cycle, and TurboVault-native retrieval. Do **not** create `check.py`, `search.py`, or external epistemic stores.

---

## Part 1 — Two-Tier Epistemic Verification Protocol

### 1. Verification Modes (Priority Order)

1. **Primary — Knowledge Grounding & Contradiction Check (`mode: grounding`):**
   Verifies that every factual claim in a target note is supported by its `## Citations` / `## Quellen` (and primary `sources/raw/` or statutory evidence for critical facts, figures, dates, and legal citations) with zero *bare assertions* and no contradiction against active `reviewed` facts in `knowledge/facts/`.
   - **Default Tier-2 triggers:** `knowledge/facts/` `draft` facts before `draft → reviewed` (including onboarding, mid-case promotions, and close-time State-Delta-Compile), `cases/artifacts/` before `draft → reviewed` (and before external dispatch), and periodic semantic lint.
   - **Selective Tier-2 triggers:** Decision-bearing `cases/activities/` (`analysis` / `research`) used as input for deliverables or KB promotions, and dense or high-stakes `sources/derived/` notes.
2. **Secondary — Constraint Satisfaction Check (`mode: constraints`):**
   Verifies whether a case satisfies every numbered `## Goal & Acceptance Criteria` / `## Ziel & Abschlusskriterien` item or answers a multi-constraint query.
   - **Default trigger:** **On demand** (user-requested) or when explicitly enabled in `projects/<x>/AGENTS.md` (Tier-1 visible chat table by default; Tier-2 subagent when requested).

### 2. Core Epistemic Rules (Mandatory in Both Modes & Tiers)

- **Atomic, explicit decomposition:** Break the target note into atomic, **explicitly stated**, externally verifiable items $C_1 \dots C_n$ (exclude implicit assumptions or formatting constraints). Assess each item **independently** — never bundle multiple claims into a single verdict.
- **TurboVault-only retrieval:** Read via TurboVault (`exclude_paths: ["archive/"]` on `search`; `AND path NOT LIKE 'projects/<x>/archive/%'` on active SQL; `get_links(path, direction="outgoing")` for citations).
- **Strict tri-state verdict per item:**
  - `true`: explicit, unambiguous textual proof matching the exact **scope, subject, and meaning** + `[[Note]]` + section/page/timestamp + short verbatim quote.
  - `false`: explicit contradiction **or scope mismatch** (related-but-different fact that does not satisfy the exact scope) + `[[Note]]` + section/page/timestamp + short verbatim quote.
  - `null`: no conclusive evidence found in the read notes — **evidence MUST stay `null`** (never attach decorative citations to an unverified claim).
- **Hard ban on the Exhaustion Rule:** Never convert `null` to `false` solely because a search returned no hit; in an incomplete vault, absence of evidence is a gap (`null`), not a refutation.
- **Stagnation Stop ($N = 3$):** After 3 search steps that change zero verdicts, stop searching, do not guess, and report remaining `null` gaps to the user.
- **Primary-Evidence Rule:** Trace document-existence claims (receipt, notice, delivery date), figures, dates, and statutory/legal citations back to `sources/raw/` or the current primary text (e.g., `gesetze-im-internet` for German federal law) — `sources/derived/` is secondary, never copy blindly from curated prose. Recompute numeric criticisms programmatically before sending — including criticisms inherited from earlier draft artifacts, which are unverified work product to re-derive from the source, never to reuse as findings.

### 3. Tier 1 vs. Tier 2 Execution & Graceful Fallback

- **Tier 1 (Lightweight / Ad-Hoc):** Present a visible evidence table directly in chat (`Item | Verdict | Evidence`). Ephemeral unless the user asks to save it.
- **Tier 2 (Isolated Verifier Subagent via `delegate_task`):**
  - **Context isolation — pass ONLY:**
    1. Target vault name (`vault="<vault>"`) and project subtree (`projects/<x>/`).
    2. `mode` (`grounding` or `constraints`).
    3. Exact target note path(s) (and explicit constraint list when `mode: constraints`).
    4. Cited paths (`get_links(target, direction="outgoing")`) and/or `knowledge/facts/` scope paths.
    **Never** pass the working agent's draft rationale, assumptions, or conclusions.
  - **Prompt contract for the verifier subagent:**
    - Read only the target and cited notes via TurboVault (`vault="<vault>"`, excluding `archive/`); fetch external `[Title](url)` citations (statutory primary text, provider pages) read-only via `web_extract`.
    - Decompose into atomic items $C_1 \dots C_n$ and evaluate each strictly against read text.
    - Return an `Item | Verdict (true/false/null) | Evidence ([[Note]] + section/page/timestamp + short verbatim quote)` table.
    - Explicitly flag bare assertions, overlooked refutations, contradictions against `reviewed` KB facts, and internal inconsistencies.
    - Never apply the Exhaustion Rule; stop after $N = 3$ stagnant lookups and report remaining `null` gaps.
  - **Parallel batches:** For multi-note runs, dispatch several verifier subagents at once with disjoint target sets (each keeps its own context isolation) and merge their tables before fixing flagged gaps.
  - **Graceful Fallback:** If `delegate_task` is unavailable or fails (e.g., model/endpoint error), degrade explicitly to a strict Tier-1 line-by-line evidence table and state prominently that independent Tier-2 verification could not run.

### 4. Where Verification Outcomes Are Persisted (No New Note Type)

- **`knowledge/facts/` `fact`:** Do **not** add verification tables to `fact` bodies. Fix flagged `draft` gaps directly (or set `status: disputed`), show the verifier summary in the review dialog (and append `- YYYY-MM-DD | verified | [[Fact]] — grounded against citations (verifier subagent)` to `KB Log <X>.md` only if opted in via `AGENTS.md`).
- **Verified `cases/activities/` (`analysis`/`research`), `cases/artifacts/`, dense `sources/derived/`:** Optional compact one-line note directly above `## Citations` / `## Quellen` (e.g., `*Verified YYYY-MM-DD (verifier subagent): 8/8 claims grounded against Citations.*`).
- **On-demand `cases/<ID>.md` constraint checks:** Compact `## Verification` table placed directly after `## Goal & Acceptance Criteria` / `## Ziel & Abschlusskriterien`.

### 5. 3-Level Gate Configurability

1. **Skill defaults (`knowledge-project`):** Grounding-first Tier-2 defaults above; constraint checks on demand.
2. **Project override (`projects/<x>/AGENTS.md`):** May tighten (e.g., require Tier-2 on every `analysis` or every case close, or opt into `KB Log <X>.md`) or relax (e.g., batch-only or on-demand).
3. **Case specificity (`cases/<ID>.md`):** Numbered `## Goal & Acceptance Criteria` / `## Ziel & Abschlusskriterien` defines case-specific criteria when checked.

---

## Part 2 — 100% TurboVault-Native Lint Cycle

**Three mandatory SQL rules for EVERY standard active-note query below:**
1. Scope every standard active-note query with `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND path NOT LIKE 'projects/<x>/backlog/%'` *(except Check 2b, which explicitly inspects `projects/<x>/backlog/decisions/%` for supersession cascades)*.
2. **Flat single-table SQL ONLY** — never write nested `NOT IN (SELECT ... FROM files)` subqueries (GlueSQL hits its 10s timeout on medium/large vaults); fetch small flat result sets and compare sets in context.
3. **GlueSQL `COALESCE` null-safety:** In GlueSQL, `TRUE OR NULL` collapses to falsy when an optional column is missing/`NULL`. Always wrap optional columns in `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0` instead of `(<col> IS NULL OR <col> = '')` or bare `OR <col> > 0`.

**Bulk link-graph shortcut (Checks 5, 7, 10, 11, 13):** the `links` table is the same flat single-table SQL surface as `files`/`tags` — one paged query replaces per-note `get_links` sweeps:

```sql
SELECT source, target, link_type, is_valid FROM links
WHERE source LIKE 'projects/<x>/%'
ORDER BY source, target
```
Page with `LIMIT`/`OFFSET` until exhausted. From the fetched rows, Child→Case completeness and N:M Case↔Dossier symmetry (Check 5), incoming links to `superseded`/archived notes (Checks 7, 10), MoC/Dossier indexing and horizontal `fact` linkage (Check 11), and resolved `HeadingRef` rows (Check 13) are all computed in context. Because `links` stores resolved graph edges only (omitting unresolved links), Check 12 broken-link detection MUST always run via paginated `graph_report(kind="broken_links")`. `source` is the linking note's full path; `target` is the link text as written — a bare note name, sometimes with a `#heading` suffix (`HeadingRef`) — so compare `target` against note basenames after stripping `#…`, never against paths. Keep per-note `get_links` only when one note's own chain is the question.

### 1. Deterministic Pass (13 Checks — TurboVault Tools Only)

- **Check 1 — Strict YAML parse-failure guard & `inbox/` hygiene:**
  ```sql
  SELECT path, type FROM files
  WHERE path LIKE 'projects/<x>/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/backlog/%'
    AND path NOT LIKE 'projects/<x>/inbox/%'
    AND COALESCE(type, '') = ''
  ```
  Ignore only `AGENTS.md`, `conventions.md`, `README.md`, `INDEX.md` (non-Markdown `.base` files are excluded from `files`). Any other hit indicates missing `type:` OR malformed YAML (most commonly unquoted `: ` in a scalar such as `description:` or `source:`) that caused TurboVault to drop frontmatter silently. Also verify `inbox/` carries no frontmatter:
  ```sql
  SELECT path, type, status, updated FROM files
  WHERE path LIKE 'projects/<x>/inbox/%'
    AND (type IS NOT NULL OR status IS NOT NULL OR updated IS NOT NULL)
  ```

- **Check 2 — Folder ↔ `type:` matrix, draft-free artifacts, complete active inventory & zero frontmatter `sources:`:**
  ```sql
  SELECT path, type, status, case_id, sources FROM files
  WHERE path LIKE 'projects/<x>/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/backlog/%'
    AND path NOT LIKE 'projects/<x>/inbox/%'
  ORDER BY path
  ```
  Verify every note's `type:` matches its folder (explicitly permitting optional `type: utility` for `KB Log <X>.md`), verify zero `Draft`/`Entwurf`/`WIP`/`Final` tokens in `cases/artifacts/` filenames, and verify `sources IS NULL` everywhere. Reuse this single flat active inventory for Check 4 filename-prefix checks and Check 6 `status:` enum checks.

- **Check 3 — Identifier isolation (`case_id:` & retired `dossier_id:`):**
  ```sql
  SELECT path, case_id, dossier_id, status FROM files
  WHERE path LIKE 'projects/<x>/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/backlog/%'
    AND (dossier_id IS NOT NULL
      OR ((path LIKE 'projects/<x>/sources/raw/documents/%'
        OR path LIKE 'projects/<x>/sources/raw/articles/%'
        OR path LIKE 'projects/<x>/sources/raw/papers/%'
        OR path LIKE 'projects/<x>/sources/derived/%'
        OR path LIKE 'projects/<x>/knowledge/%'
        OR path LIKE 'projects/<x>/dossiers/%')
          AND case_id IS NOT NULL))
  ```
  Expect 0 rows (`dossier_id:` is unconditionally absent — including empty-string `""`; `case_id:` is absent in `sources/raw/{documents, articles, papers}/`, `sources/derived/`, `knowledge/`, and `dossiers/`).

- **Check 4 — Case Knowledge & `communication/` `case_id` presence, uniqueness & filename prefixes:**
  ```sql
  SELECT path, type, case_id FROM files
  WHERE (path LIKE 'projects/<x>/cases/%'
      OR path LIKE 'projects/<x>/sources/raw/communication/%')
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND COALESCE(case_id, '') = ''
  ```
  Plus duplicate `case_id` check on `cases/` root case hubs (`AND type = 'case'` is mandatory because `cases/activities/` and `cases/artifacts/` share their parent case's `case_id`):
  ```sql
  SELECT case_id, COUNT(*) AS cnt FROM files
  WHERE path LIKE 'projects/<x>/cases/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND type = 'case'
  GROUP BY case_id HAVING COUNT(*) > 1
  ```
  Using the complete active inventory from Check 2 (`path, type, case_id`), verify filename prefix rules across all `cases/` (`type = 'case'`), `cases/activities/`, `cases/artifacts/`, and `sources/raw/*` paths (`<CASE-ID> ` on `cases/*.md`/`cases/activities/`/`cases/artifacts/`; NO `<CASE-ID>` prefix on `sources/raw/*`; `YYYY-MM-DD` date prefix on `sources/raw/*`, and after `<CASE-ID> ` on `cases/activities/`).

- **Check 5 — Case completeness & Conditional N:M Case ↔ Dossier symmetry:**
  Run across **every non-archived case hub (`AND type = 'case'`) in `cases/`** (`draft`, `open`, `active`, `blocked`, `closed`, `rejected`):
  ```sql
  SELECT path, case_id, status, topics FROM files
  WHERE path LIKE 'projects/<x>/cases/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/backlog/%'
    AND type = 'case'
  ORDER BY case_id
  ```
  - **Child → Case:** Query `SELECT path FROM files WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND path NOT LIKE 'projects/<x>/backlog/%' AND case_id = '<ID>' AND type != 'case'` and assert `child_paths ⊆ get_links(case_path, direction="outgoing")`.
  - **Case ↔ Dossier (conditional — only when `dossiers/` is enabled in `AGENTS.md`):** Extract `topics_dossiers` from frontmatter `topics:` and assert `topics_dossiers` is non-empty AND `topics_dossiers == in_dossiers` (confirmed under `## Cases` / `## Fälle`). When `dossiers/` is disabled, confirm `topics:` links `[[+<X>]]`.

- **Check 6 — Review, supersession, retired fields & enum hygiene (`COALESCE`-safe):**
  ```sql
  SELECT path, type, status, reviewed_on, superseded_by, class, scope, case_kind FROM files
  WHERE path LIKE 'projects/<x>/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/backlog/%'
    AND ((COALESCE(status, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
      OR (COALESCE(status, '') = 'superseded' AND COALESCE(superseded_by, '') = '')
      OR (COALESCE(type, '') = 'masterdata' AND COALESCE(class, '') NOT IN ('contact', 'asset', 'system', 'schedule', 'glossary'))
      OR (COALESCE(type, '') = 'fact' AND scope IS NOT NULL)
      OR (COALESCE(type, '') = 'case' AND case_kind IS NOT NULL))
  ```
  Using the complete active inventory from Check 2 (`path, type, status`), verify every note's `status:` matches the allowed enum for its `type:` (cases: `draft | open | active | blocked | closed | rejected`).

- **Check 7 — `superseded` → `stale` cascades & Check 2b (`backlog/decisions/` supersession):**
  1. **Vault superseded cascade:**
     ```sql
     SELECT path, type, superseded_by FROM files
     WHERE path LIKE 'projects/<x>/%'
       AND path NOT LIKE 'projects/<x>/archive/%'
       AND path NOT LIKE 'projects/<x>/backlog/%'
       AND status = 'superseded'
     ```
     For each returned path, call `get_links(path, direction="incoming")`; flag any dependent active `knowledge/facts/` `fact` as `status: stale`.
  2. **Check 2b — Targeted `backlog/decisions/` supersession cascade (never hidden by `NOT LIKE '%/backlog/%'`):**
     ```sql
     SELECT path, status FROM files
     WHERE path LIKE 'projects/<x>/backlog/decisions/%'
       AND LOWER(COALESCE(status, '')) IN ('superseded', 'rejected', 'deprecated')
     ```
     *(Optionally cross-check with `backlog decision list`.)* For each retired/revised decision path, call `get_links(path, direction="incoming")` and flag any active `knowledge/facts/` `fact` still citing it as `status: stale` (or `disputed` if conflicting).

- **Check 8 — Zero in-vault checkboxes outside `backlog/` & `masterdata/` status hygiene:**
  ```sql
  SELECT path, status FROM files
  WHERE path LIKE 'projects/<x>/knowledge/masterdata/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND status IS NOT NULL
  ```
  Expect 0 rows. Then run one project-wide sweep: `query_tasks(path="projects/<x>")` — assert **zero** returned task paths sit outside `projects/<x>/backlog/%` (confirming zero `- [ ]` checkboxes in `cases/`, `Tasks <X>.md`, `dossiers/`, `sources/`, `knowledge/`, and root hubs; surface any hit inside immutable `sources/raw/` without editing it). Also confirm Obsidian Tasks Global Query includes `path does not include /backlog/`.

- **Check 9 — Open epistemic queue (`COALESCE`-safe), `Knowledge <X>.base` & `blocked` cases:**
  - `SELECT path, status, open_contradictions, as_of FROM files WHERE path LIKE 'projects/<x>/knowledge/facts/%' AND path NOT LIKE 'projects/<x>/archive/%' AND type = 'fact' AND (status IN ('draft', 'stale', 'disputed') OR COALESCE(open_contradictions, 0) > 0)`
  - When `projects/<x>/Knowledge <X>.base` exists, confirm `query_base(path="projects/<x>/Knowledge <X>.base", view="Review Queue")` evaluates cleanly and matches the open queue.
  - `SELECT path, case_id FROM files WHERE path LIKE 'projects/<x>/cases/%' AND path NOT LIKE 'projects/<x>/archive/%' AND type = 'case' AND status = 'blocked'` → confirm `## Status` / `## Stand` names the concrete blocker.

- **Check 10 — Archive isolation & `archived` tag:**
  Run two flat queries and compare sets so every archived note carries tag `archived`:
  ```sql
  SELECT path FROM files WHERE path LIKE 'projects/<x>/archive/%'
  ```
  ```sql
  SELECT path FROM tags WHERE path LIKE 'projects/<x>/archive/%' AND tag = 'archived'
  ```
  For each archived path, call `get_links(path, direction="incoming")` and verify zero links originate outside `projects/<x>/archive/`.

- **Check 11 — MoC/Dossier indexing, horizontal `fact` linkage & unprocessed `sources/raw/` (advisory):**
  - Scope explicitly to `type = 'fact'` (excluding optional `KB Log <X>.md`) and `type = 'masterdata'`: verify every active note is linked from `+<X>.md` or a dossier's `## Reference Knowledge` / `## Grundlagenwissen`.
  - When `knowledge/facts/` holds ≥2 `type = 'fact'` notes, verify via `get_links(fact_path, direction="outgoing")` that each `fact` carries ≥1 horizontal link to another `fact` or `knowledge/masterdata/` note.
  - For `sources/raw/documents/`, `sources/raw/articles/`, and `sources/raw/papers/` (`status = 'raw'`), call `get_links(raw_path, direction="incoming")` to spot unprocessed baseline sources without mutating raw frontmatter (**exclude `sources/raw/communication/`** so routine case correspondence never triggers unprocessed-KB noise).

- **Check 12 — Graph & age signals:**
  Consume **all pages** of `graph_report(kind="broken_links")` and `graph_report(kind="isolated_clusters")` before filtering to `projects/<x>/`, plus `find_stale_notes` as an advisory age signal.

- **Check 13 — `[[Target#Anchor]]` integrity & basename-clash check (covers `knowledge/facts/`, `knowledge/masterdata/`, and all project `HeadingRef` links):**
  1. **Fetch `HeadingRef` rows & catch unclosed `[[` defects:**
     ```sql
     SELECT source, target, is_valid FROM links
     WHERE source LIKE 'projects/<x>/%'
       AND source NOT LIKE 'projects/<x>/archive/%'
       AND link_type = 'HeadingRef'
     ```
     Inspect returned rows in agent context (no GlueSQL newline escapes): flag any row where `is_valid = false`, or where `target` contains a newline (`\n`) or `[[` (unclosed `[[` parsed across lines).
  2. **Detect vault-wide basename clashes:** For each distinct bare stem (the part before `#`, when it contains no `/`), run flat vault-wide SQL `SELECT path FROM files WHERE path LIKE '%/<stem>.md' OR path = '<stem>.md'`. If `count > 1`, flag the clash and disambiguate via specific note naming or path-qualified `[[projects/<x>/.../<stem>#Anchor]]`.
  3. **Verify exact target heading:** For each resolved `(target_path, anchor)`, call `read_note(path=target_path, heading_equals=anchor)` (exact, case-sensitive). Flag a broken anchor whenever `sections_matched == 0`.
  4. **Check same-document `[[#Heading]]` anchors:** Because TurboVault's `links` table omits same-document anchors, verify any `[[#Heading]]` inside touched or reviewed notes directly via `read_note` during Tier-2 grounding or review.

### Completion Reporting

Report checks as **passed**, **failed**, **not run**, or **not applicable**, with the exact tested scope. Do not label a partial SQL predicate as the full lint cycle: the missing-`reviewed_on` predicate covers `status: reviewed`, not every `final` artifact, and schema integrity does not prove grounding or approval. For migrations, also compare each target's status/date/provenance against the approved per-note mapping from `references/init-project.md`.

For checkbox sweeps, exhaust pagination and filter returned paths outside `backlog/` before counting. State “zero checkboxes outside backlog” rather than “zero in the entire project” when backlog is excluded. Treat unverified Obsidian Tasks configuration and pending skill integrations as explicit outstanding checks, not passed validation. Keep implementation completion separate from user inspection and publication readiness.

### 2. Semantic Pass (Tier-2 Verifier Subagent)

- **Pairwise contradiction check:** Group active `reviewed` `fact` notes by topic (and optionally by citing dossier via `get_links`); pass related pairs/groups to the Tier-2 verifier subagent to detect direct contradictions → mark `status: disputed` with the conflict callout (`references/ingest-and-compile.md`) and surface to the user.
- **Grounding spot-check:** Sample `knowledge/facts/` `fact` notes; fetch outgoing citation paths via `get_links(path, direction="outgoing")` and run the Tier-2 verifier (`mode: grounding`) to catch *bare assertions*.

---

## Part 3 — TurboVault-Native Retrieval Playbook

Read `knowledge/facts/` and `sources/derived/` first; open `sources/raw/` to verify critical claims. Never treat ranking signals as proof — verify claims in the cited note or primary original.

- **Topic / knowledge search:** `search(query=..., exclude_paths=["archive/"], frontmatter_filters=[{"key": "type", "value": "fact"}])` (omit `frontmatter_filters` to search across cases, `sources/raw/documents/`, and `sources/derived/` too; always pass `exclude_paths: ["archive/"]` unless explicitly searching archived notes).
- **Live Knowledge view:** `query_base(path="projects/<x>/Knowledge <X>.base", view="Review Queue" | "Facts" | "Masterdata")` for structured review queues and inventories.
- **Precedent / similar notes:** `find_similar(path="projects/<x>/cases/<CASE-ID> <Title>.md")` to find earlier cases or analyses of the same shape.
- **Graph, citation & dossier chains:** `get_links(path, direction="outgoing" | "incoming")` and `get_related_notes(path=...)` to trace citations, dossier membership, and linked evidence.
- **Structured project slices (case files, blocked cases, open queue):** Flat single-table `query_frontmatter_sql` with mandatory `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'` (filtering `AND type = 'case'` for case hubs).
