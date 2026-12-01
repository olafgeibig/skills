# Verification and TurboVault-Native Lint

Use this reference for two-tier epistemic verification (Knowledge Grounding and Constraint Satisfaction) and the 100% TurboVault-native Lint cycle. Do **not** create `check.py` or external epistemic stores.

---

## Part 1 — Two-Tier Epistemic Verification Protocol

### 1. Verification Modes (Priority Order)

1. **Primary — Knowledge Grounding & Contradiction Check (`mode: grounding`):**
   Verifies that every factual claim in a target note is supported by its `## Citations` / `## Quellen` (and primary `sources/raw/` evidence for critical facts, figures, and dates) with zero *bare assertions* and no contradiction against active `reviewed` facts in `knowledge/facts/`.
   - **Default Tier-2 triggers:** `knowledge/facts/` `draft` facts before `draft → reviewed` (including mid-case/close promotions), `cases/product/` `CON-x` drafts before `EVA` (`complex`) and `CON` before `draft → reviewed` (`medium`), `cases/artifacts/` and `cases/product/` `SPEC` before `draft → reviewed`, and periodic semantic lint.
   - **Selective Tier-2 triggers:** Decision-bearing `cases/activities/` (`analysis` / `research`) used as input for deliverables, evaluations, specs, or KB promotions, and dense or high-stakes `sources/derived/` notes.
2. **Secondary — Constraint Satisfaction Check (`mode: constraints`):**
   Verifies whether candidate solutions or a case satisfy every `requirement` constraint or numbered `## Goal & Acceptance Criteria` item.
   - **Default trigger:** **On demand** (user-requested) or when explicitly enabled in `projects/<x>/AGENTS.md` (Tier-1 visible chat table by default; Tier-2 subagent when requested).

### 2. Core Epistemic Rules (Mandatory in Both Modes & Tiers)

- **Atomic, explicit decomposition:** Break the target note into atomic, **explicitly stated**, externally verifiable items $C_1 \dots C_n$ (exclude implicit assumptions or formatting constraints). Assess each item **independently** — never bundle multiple claims into a single verdict.
- **TurboVault-only retrieval:** Read via TurboVault (`exclude_paths: ["archive/"]` on `search`; `AND path NOT LIKE 'projects/<x>/archive/%'` on SQL; `get_links(path, direction="outgoing")` for citations).
- **Strict tri-state verdict per item:**
  - `true`: explicit, unambiguous textual proof matching the exact **scope, subject, and meaning** + `[[Note]]` + section/timestamp + short verbatim quote.
  - `false`: explicit contradiction **or scope mismatch** (related-but-different fact that does not satisfy the exact scope, e.g., attributing a single-model result to all models of that size) + `[[Note]]` + section/timestamp + short verbatim quote.
  - `null`: no conclusive evidence found in the read notes — **evidence MUST stay `null`** (never attach decorative citations to an unverified claim).
- **Hard ban on the Exhaustion Rule:** Never convert `null` to `false` solely because a search returned no hit; in an incomplete vault, absence of evidence is a gap (`null`), not a refutation.
- **Stagnation Stop ($N = 3$):** After 3 search steps that change zero verdicts, stop searching, do not guess, and report the remaining `null` gaps to the user.
- **Primary-Evidence Rule:** Critical figures, dates, existence claims, and compliance/legal citations must be traced back to `sources/raw/` or the authoritative primary text (`sources/derived/` is secondary) — never copied blindly from curated prose. Recompute numeric claims/criticisms programmatically — including those inherited from earlier draft artifacts or notes, which are unverified work product to re-derive from the source, never to reuse as findings.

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
    - Read only the target and cited notes via TurboVault (`vault="<vault>"`, excluding `archive/`); fetch external `[Title](url)` citations (standards, vendor specs, statutory primary text) read-only via `web_extract`.
    - Decompose into atomic items $C_1 \dots C_n$ and evaluate each strictly against read text.
    - Return an `Item | Verdict (true/false/null) | Evidence ([[Note]] + section/timestamp + short verbatim quote)` table.
    - Explicitly flag bare assertions, overlooked refutations, contradictions against `reviewed` KB facts, and internal inconsistencies.
    - Never apply the Exhaustion Rule; stop after $N = 3$ stagnant lookups and report remaining `null` gaps.
  - **Parallel batches:** For multi-note runs, dispatch several verifier subagents at once with disjoint target sets (each keeps its own context isolation) and merge their tables before fixing flagged gaps.
  - **Graceful Fallback:** If `delegate_task` is unavailable or fails (e.g. model/endpoint error), degrade explicitly to a strict Tier-1 line-by-line evidence table and state prominently that independent Tier-2 verification could not run.

### 4. Where Verification Outcomes Are Persisted (No New Note Type)

- **`knowledge/facts/` `fact`:** Do **not** add verification tables to `fact` bodies. Fix flagged `draft` gaps directly (or set `status: disputed`), show the verifier summary in the review dialog (and append `- YYYY-MM-DD | verified | [[Fact]] — grounded against citations (verifier subagent)` to `KB Log <X>.md` only if opted in via `AGENTS.md`).
- **Verified `cases/activities/` (`analysis`/`research`), `cases/artifacts/`, `cases/product/` `SPEC`:** Optional compact one-line note directly above `## Citations` / `## Quellen` (e.g., `*Verified YYYY-MM-DD (verifier subagent): 8/8 claims grounded against Citations.*`).
- **On-demand `cases/<ID>.md` or `evaluation` constraint checks:** Compact `## Verification` table placed directly inside the existing note (`cases/<ID>.md` after `## Goal & Acceptance Criteria`, or inside `evaluation` `## Comparison` / `## Rationale`).

### 5. 3-Level Gate Configurability

1. **Skill defaults (`product-project`):** Grounding-first Tier-2 defaults above; constraint checks on demand.
2. **Project override (`projects/<x>/AGENTS.md`):** May tighten (e.g., require Tier-2 on every `analysis`, `evaluation`, or `complex` case `done`, or opt into `KB Log <X>.md`) or relax (e.g., batch-only or on-demand).
3. **Case specificity (`cases/<ID>.md`):** Numbered `## Goal & Acceptance Criteria` defines case-specific criteria when checked.

---

## Part 2 — 100% TurboVault-Native Lint Cycle

**Three mandatory SQL rules for EVERY query below:**
1. Scope every active-note query with `WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'`.
2. **Flat single-table SQL ONLY** — never write nested `NOT IN (SELECT ... FROM files)` subqueries (GlueSQL hits its 10s timeout on medium/large vaults); fetch small flat result sets and compare sets in context.
3. **GlueSQL `COALESCE` null-safety:** In GlueSQL, `TRUE OR NULL` collapses to falsy when an optional column is missing/`NULL`. Always wrap optional columns in `COALESCE(<col>, '') = ''` or `COALESCE(<col>, 0) > 0` instead of `(<col> IS NULL OR <col> = '')` or bare `OR <col> > 0`.

**Bulk link-graph shortcut (Checks 2, 4, 9, 10, 12):** the `links` table is the same flat single-table SQL surface as `files`/`tags` — one paged query replaces per-note `get_links` sweeps:

```sql
SELECT source, target, link_type, is_valid FROM links
WHERE source LIKE 'projects/<x>/%'
ORDER BY source, target
```
Page with `LIMIT`/`OFFSET` until exhausted (`source` is the linking note's full path; `target` is the raw link text as written, sometimes with a `#heading` suffix for `HeadingRef`). Because `links` stores resolved graph edges only (omitting unresolved links), Check 11 broken-link detection MUST run via paginated `graph_report(kind="broken_links")`. Keep per-note `get_links` when inspecting one note's own chain.

### 1. Deterministic Pass (12 Checks — TurboVault Tools Only)

- **Check 1 — Strict-YAML `type IS NULL` guard:**
  ```sql
  SELECT path, type FROM files
  WHERE path LIKE 'projects/<x>/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND path NOT LIKE 'projects/<x>/inbox/%'
    AND COALESCE(type, '') = ''
  ```
  Ignore only `AGENTS.md`, `conventions.md`, `README.md`, `INDEX.md` (non-Markdown `.base` files are excluded from `files`). Any other hit indicates missing `type:` OR malformed YAML (most commonly unquoted `: ` in `description:` or `source:`) that caused TurboVault to drop frontmatter silently. Quote **every** YAML scalar containing `: `.

- **Check 2 — Superseded cascades (`→ stale`):**
  ```sql
  SELECT path, type, superseded_by FROM files
  WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'
    AND status = 'superseded'
  ```
  For each returned path, call `get_links(path, direction="incoming")`. Any active `knowledge/facts/` `fact` still referencing it becomes `status: stale`; any active `spec` whose `evaluation` is `superseded` becomes `status: stale`.

- **Check 3 — Identifier isolation & missing `case_id`:**
  1. Missing `case_id` across ALL `cases/` folders (`cases/*.md`, `cases/activities/`, `cases/artifacts/`, `cases/product/`) and `sources/raw/communication/`:
     ```sql
     SELECT path, type FROM files
     WHERE (path LIKE 'projects/<x>/cases/%'
         OR path LIKE 'projects/<x>/sources/raw/communication/%')
       AND path NOT LIKE 'projects/<x>/archive/%'
       AND COALESCE(case_id, '') = ''
     ```
  2. Unexpected `case_id` in non-case folders (`sources/raw/{documents, articles, papers}/`, `sources/derived/`, `knowledge/`):
     ```sql
     SELECT path, case_id FROM files
     WHERE (path LIKE 'projects/<x>/sources/raw/documents/%'
         OR path LIKE 'projects/<x>/sources/raw/articles/%'
         OR path LIKE 'projects/<x>/sources/raw/papers/%'
         OR path LIKE 'projects/<x>/sources/derived/%'
         OR path LIKE 'projects/<x>/knowledge/%')
       AND path NOT LIKE 'projects/<x>/archive/%'
       AND case_id IS NOT NULL
     ```
     Expect 0 rows.

- **Check 4 — Case completeness, draft-free artifacts & zero stray checkboxes:**
  For active case hubs (`AND type = 'case'` is mandatory because `cases/{activities,artifacts,product}/` share `cases/`):
  ```sql
  SELECT path, case_id, status FROM files
  WHERE path LIKE 'projects/<x>/cases/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND type = 'case'
    AND status IN ('draft', 'open', 'active')
  ```
  For each `open` / `active` case, query all active child files with that `case_id` (`WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%' AND case_id = '<ID>' AND type != 'case'`) and compare against `get_links(case_path, direction="outgoing")`; alert on any unlinked file. Verify zero `Draft`/`Entwurf`/`WIP`/`Final` tokens in `cases/artifacts/` filenames. Then run a project-wide sweep `query_tasks(path="projects/<x>")` and assert **every** returned task path is a non-`draft` `type = 'case'` root file directly under `projects/<x>/cases/` (confirming zero checkboxes in `sources/`, `knowledge/`, `cases/activities/`, `cases/artifacts/`, `cases/product/`, root hubs, and `status = 'draft'` cases; surface any hit inside immutable `sources/raw/` without editing `raw/`). Verify `Tasks`/`Aufgaben <X>.md` scopes strictly to `^projects/<x>/cases/[^/]+$`.

- **Check 5 — Review, decision & supersession date/link gates (`COALESCE`-safe):**
  ```sql
  SELECT path, type, status, reviewed_on, decided_on, superseded_by FROM files
  WHERE path LIKE 'projects/<x>/%' AND path NOT LIKE 'projects/<x>/archive/%'
    AND ((COALESCE(status, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
      OR (COALESCE(type, '') = 'evaluation' AND COALESCE(status, '') = 'decided' AND COALESCE(decided_on, '') = '')
      OR (COALESCE(status, '') = 'superseded' AND COALESCE(superseded_by, '') = ''))
  ```
  *(Covers `fact`, `artifact`, `spec`, and `medium`-flow `concept` notes with `status: reviewed`.)*

- **Check 6 — Mandatory scalar `cases/product/` relations (`medium` vs. `complex`) & enum hygiene:**
  Run two flat queries and validate in context:
  ```sql
  SELECT case_id, case_kind, status FROM files
  WHERE path LIKE 'projects/<x>/cases/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND type = 'case'
  ```
  ```sql
  SELECT path, type, case_id, status, requirement, concept, evaluation FROM files
  WHERE path LIKE 'projects/<x>/cases/product/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
  ```
  - For `complex` cases: require `concept.requirement`, `evaluation.requirement`, `spec.concept`, and `spec.evaluation`.
  - For `medium` cases: require `spec.concept` only; `concept.requirement` and `spec.evaluation` are omitted, and zero `requirement`/`evaluation` notes may exist under that `case_id`.
  - Check valid enums: `fact.scope` (`domain` | `solution`), `requirement.origin` (`feature` | `problem` | `compliance` | `initiative`), `case.case_kind` (`simple` | `medium` | `complex`), `case.status` (`draft` | `open` | `active` | `done` | `rejected`), `concept.status` (`draft` | `reviewed` | `evaluated`), `spec.implementation_status` (`planned` | `in-progress` | `implemented` or empty), and `masterdata.class` (`people` | `system` | `schedule` | `glossary`).

- **Check 7 — `knowledge/masterdata/` checkbox & status hygiene:**
  ```sql
  SELECT path, status, class FROM files
  WHERE path LIKE 'projects/<x>/knowledge/masterdata/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND status IS NOT NULL
  ```
  And run `query_tasks(path="projects/<x>/knowledge/masterdata")` confirming zero checkboxes.

- **Check 8 — Open epistemic queue (`COALESCE`-safe) & `Knowledge <X>.base`:**
  ```sql
  SELECT path, scope, status, open_contradictions, as_of FROM files
  WHERE path LIKE 'projects/<x>/knowledge/facts/%'
    AND path NOT LIKE 'projects/<x>/archive/%'
    AND type = 'fact'
    AND (status IN ('draft', 'stale', 'disputed') OR COALESCE(open_contradictions, 0) > 0)
  ```
  When `projects/<x>/Knowledge <X>.base` exists, confirm `query_base(path="projects/<x>/Knowledge <X>.base", view="Review Queue")` evaluates cleanly and matches the open queue.

- **Check 9 — Archive isolation:**
  Query `SELECT path FROM files WHERE path LIKE 'projects/<x>/archive/%'`. For each archived path, call `get_links(path, direction="incoming")` and verify zero links originate outside `projects/<x>/archive/`.

- **Check 10 — MoC index completeness, horizontal `fact` linkage & unprocessed `sources/raw/` (advisory):**
  - Compare active `knowledge/facts/` `fact` and `knowledge/masterdata/` files against `get_links("projects/<x>/+<X>.md", direction="outgoing")` to surface unindexed KB notes.
  - Once `knowledge/facts/` holds ≥2 facts, check `get_links(fact_path, direction="outgoing")` to ensure each `fact` carries at least one horizontal link to another `knowledge/facts/` or `knowledge/masterdata/` note (preventing vertical source-summary silos).
  - Advisory: For `sources/raw/documents/`, `sources/raw/articles/`, and `sources/raw/papers/` files with `status = 'raw'`, call `get_links(raw_path, direction="incoming")` — zero links from `sources/derived/` or `knowledge/facts/` identifies unprocessed raw sources without mutating raw frontmatter (**exclude `sources/raw/communication/`**).

- **Check 11 — Graph & age signals:**
  Consume all pages of `graph_report(kind="broken_links")` and `graph_report(kind="isolated_clusters")` (filtered to `projects/<x>/`), plus `find_stale_notes` as an advisory age signal.

- **Check 12 — `[[Target#Anchor]]` integrity & basename-clash check (covers `knowledge/facts/`, `knowledge/masterdata/`, and all project `HeadingRef` links):**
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

### 2. Semantic Pass (Tier-2 Verifier Subagent / Agent Audit)

- **Pairwise contradiction check:** Group active `reviewed` `fact` notes by `scope` and topic; pass related pairs/groups to the Tier-2 verifier subagent to detect direct contradictions → mark `status: disputed` with the conflict callout (`references/ingest-and-compile.md`) and surface to the user.
- **Grounding spot-check:** Sample `knowledge/facts/` `fact` notes; fetch outgoing citation paths via `get_links(path, direction="outgoing")` and run the Tier-2 verifier (`mode: grounding`) to catch *bare assertions*.
