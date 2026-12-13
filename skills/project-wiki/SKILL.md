---
name: project-wiki
description: "Use when curating vault sources, claims, and facts."
version: "3.5.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  scope: companion
  hermes:
    category: personal
    tags:
      - projects
      - knowledge-base
      - wiki
      - vault
      - epistemic
    related_skills:
      - hermes-projects
      - vault-ops
      - turbovault-use
      - dossier-project
      - product-project
---

# Project Wiki

The composed epistemic core of a project vault. It owns the **sources** (`sources/{documents,communication,online,braindumps}/` immutable primary evidence), the **knowledge** (`knowledge/facts/` `fact` Synthesis Hubs, `knowledge/claims/` atomic `claim` notes, `knowledge/masterdata/` user-owned lookup data, and the `Knowledge <X>.base` review views), layered **Triage → Sinks** routing, OKF v0.3 lifecycle/verification metadata, single-gate grounding and human review, retrieval trust grading, and archive isolation.

`project-wiki` is a **companion**, not a project type (`metadata.scope: companion`). It declares no `Containertyp`, never creates `AGENTS.md`, and has no case, dossier, or Backlog.md coupling. A host `Projektskill` (`dossier-project`, `product-project`, or a future `cs-project`) owns the workflow, writes `Project AGENTS.md`, lists both itself and `project-wiki` under `Mandatory skills`, and binds this skill through the contract below. Precedence (vault → `Projektskill` → project) is defined in `hermes-projects`.

## When to Use

- Ingest a document, communication, online capture, or braindump into `sources/`
- Triage `inbox/` drops across wiki base sinks, host workflow sinks, and project delta sinks
- Compile, update, ground, review, or dispute `knowledge/claims/` and `knowledge/facts/` notes
- Create or revise `knowledge/masterdata/` entries (only on the user's instruction)
- Supersede, mark stale, or archive wiki notes
- Run grounding checks, retrieval with trust grading, `validate_vault` / `okf_validate`, or the Core Wiki Lint

Not for: case, dossier, backlog, or ticket workflows (host skill); the multi-domain `wiki/` folder (`vault-wiki`); standalone deliverables (`authoring-project`); projects whose vault is not TurboVault-registered.

## Requirements

- A TurboVault-registered vault in the active profile (`turbovault-use`). Embedded or standalone project vaults are unregistered by default; register one only after explicit per-profile user approval (`hermes-projects`). Never register a work vault in a private profile.
- **Standalone Git-vault defaults:** Standalone Git-versioned project vaults place `.turbovault.yaml` (`assets/template-turbovault.yaml`: `immutable` on `sources/{documents,online,braindumps}` + `conventions: AGENTS.md`; `sources/communication` stays out of `immutable:` across all hosts so growing communication threads can regenerate in place via `scripts/eml_to_md.py` under Hard Rule 5) at the vault root and use `write_backend: git` in the profile's TurboVault vault config so multi-note `batch_execute` ingests commit atomically.
- **Migration policy (`Option B`):** Existing projects still hosted in shared vaults stay untouched until extracted into standalone Git vaults; upon extraction, `knowledge/facts/` migrates explicitly to Option 2a Fact Hubs + `knowledge/claims/` + OKF v0.3 frontmatter + `.turbovault.yaml`.
- A host `Projektskill` is loaded, and the project's `Project AGENTS.md` declares the binding below.

## Binding Contract

The host skill writes these parameters under `## Setup` in `Project AGENTS.md`; this skill reads them.

| Parameter | Shared vault (`akademeia`, `work`) | Standalone / embedded vault |
|---|---|---|
| `wiki_root` | `projects/<x>/` | `.` (or `""` at vault root) or `<subdir>/` |
| `wiki_root_prefix` (derived) | `projects/<x>/` | `""` at vault root, else `<subdir>/` |
| `entry_hub` | `+<X>` | `+<X>`, `INDEX`, or configured root MoC |
| `exclude_subpaths` | host-owned subpaths, e.g. `[backlog/, cases/, dossiers/]` | `[backlog/, cases/]` or host-owned subdirs |
| `parent_index` (template only) | sub-index the entry hub links to, e.g. `projects/INDEX` | omit |

Rules:

- `entry_hub` is the note name without `.md`. Templates render it as `[[{{entry_hub}}]]`.
- `wiki_root_prefix` is `wiki_root` plus a trailing slash, or the empty string when `wiki_root` is `.` or `""`. Never a leading slash.
- **Core SQL scope (literal).** Every Core query starts from this predicate block, with one `AND path NOT LIKE '<wiki_root_prefix><subpath>%'` line per `exclude_subpaths` entry:

  ```sql
  SELECT path FROM files
  WHERE path LIKE '<wiki_root_prefix>%'
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
    AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  ```

  With an empty prefix this renders as `LIKE '%'` and `NOT LIKE 'archive/%'`. Narrower queries whose first `LIKE` already starts with `<wiki_root_prefix>` keep the `archive/` and `<subpath>` lines.
- **Exception:** Check 12 (`graph_report`) and Check 13 (`HeadingRef`, basename clashes) use `<wiki_root_prefix>%` minus `<wiki_root_prefix>archive/%` **without** the `exclude_subpaths` lines.
- **Vault-root caveat:** with an empty prefix the scope covers the entire vault. Put `wiki/` (owned by `vault-wiki`) and every other non-wiki area into `exclude_subpaths`.
- **Obsidian Bases:** `template-knowledge.base` renders `file.inFolder("<wiki_root_prefix>knowledge")` and `not file.inFolder("<wiki_root_prefix>archive")`, `template-sources.base` renders `file.inFolder("<wiki_root_prefix>sources")` and `not file.inFolder("<wiki_root_prefix>archive")`, and `template-fact.md` renders `file.inFolder("<wiki_root_prefix>knowledge/claims")`. With an empty prefix: `file.inFolder("knowledge")` / `file.inFolder("sources")` / `file.inFolder("knowledge/claims")`, no leading slash.
- `LIKE` treats `_` as a wildcard. Avoid underscores in `wiki_root`, or the prefix matches neighbouring folders.

## Folder, Type, and Status Matrix

Paths are relative to `<wiki_root_prefix>`. All four `sources/` subfolders and `knowledge/claims/` are lazy (created only with their first note).

| Folder | `type:` | `status:` / Key Fields | Notes |
|---|---|---|---|
| `inbox/` | none | none — see the handover rule below | Unclassified drops carry zero frontmatter. Notes written by a capture skill (`document-intake`) are the exception: they already carry the source fields, because this skill owns that schema and the capture skill only fills it |
| `sources/documents/` | `raw` | no `status:`; `raw_type: document`, `conversion_status: complete \| incomplete`, `source_date:`, `source:`, optional `sha256:`, `source_kind:`, optional `scan_issues:` (list) | Immutable; `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:`; body carries the document only — no scan provenance, no capture narrative |
| `sources/communication/` | `raw` | no `status:`; `raw_type: communication`, `conversion_status: complete \| incomplete`, `source_date:`, optional `retrieved:`, `source:`, `sha256:`, `source_kind:`, `messages:`, `attachment:` | Immutable (except growing email thread regen); `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `case_id:`, `sources:` |
| `sources/online/` | `raw` | no `status:`; `raw_type: online`, `conversion_status: complete \| incomplete`, `retrieved:` (req.), optional `source_date:`, `source:`, `source_kind:` | Immutable; `<Title> YYYYMMDD.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:` |
| `sources/braindumps/` | `raw` | no `status:`; `raw_type: braindump`, `conversion_status: complete \| incomplete`, `source_date:`, optional `sha256:`, `source_kind:` | Immutable; `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:` |
| `knowledge/facts/` | `fact` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| grounded \| reviewed \| stale \| disputed` | Option 2a Synthesis Hub (`## Summary`, optional comparison table, embedded ```` ```base ```` under `## Claims`); `as_of:`, `created:`, `reviewed_on:`, `superseded_by:`, optional `stale_after:`, `open_contradictions:`, `generated`, `verified[]`; zero `sources:` |
| `knowledge/claims/` | `claim` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| grounded \| reviewed \| stale \| disputed`; `evidence_quality: high \| medium \| low` | `<CLM-ID> <Short Claim Title>.md` (`CLM-001`, …); `fact:`, `claim_id:`, `as_of:`, `created:`, `reviewed_on:`, `superseded_by:`, optional `stale_after:`, `open_contradictions:`, `generated`, `verified[]`; zero `sources:`, zero `source_count:` |
| `knowledge/masterdata/` | `masterdata` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| reviewed \| stale`; `reviewed_on:`; `class:` = `contact \| asset \| system \| schedule \| glossary`; zero `evidence_quality:`, zero `grounded`, zero `sources:` | Atomic 1-entity-per-file (`<Entity>.md`) with compact-register carve-out for small `system`/`glossary` tables (≤ ~15 rows); tag-based grouping per `AGENTS.md` |
| root `Bookmarks <X>.md` | `bookmarks` | none | Curated external links |
| root `Knowledge <X>.base` | Obsidian Base | — | Review Queue, Claims, Weak Claims, Facts, Masterdata views |
| root `Sources <X>.base` | Obsidian Base | — | All Sources, Documents, Communication, Online, Braindumps, Incomplete views |
| `archive/` | as retired | as retired | Tag `archived`; excluded from normal retrieval |
| root `<entry_hub>` | `moc` | — | Entry hub with `## Views` (linking `.base` files) plus parent `facts/` and `masterdata/` (never individual `claims/`) |

Common to all wiki notes: `description`, `type`, `updated`, and `tags:` (project-defined semantic tag schema per `Project AGENTS.md` or `conventions.md`; standalone and embedded vaults do **not** add mandatory `project/<x>` tags or universal `topics: ["[[<entry_hub>]]"]` on `sources/` and `knowledge/` notes). Legacy shared-vault projects (`Containertyp: vault`) retain `tags: [project/<x>]` and `topics: ["[[<entry_hub>]]"]` (`topics:` links MoCs, never tags).

### The inbox handover (capture skill → `sources/documents/`)

The source schema is owned here and nowhere else. A project skill may define its own note classes (`case`, `dossier`, `activity`), but the frontmatter of anything under `sources/` — and of the inbox note that becomes a source — comes from this table; a capture skill fills those fields, it does not invent any.

What a capture note carries in `inbox/`: `description`, `source`, `sha256`, `source_date` (the document's own date, never the scan date), optional `source_kind` (free lowercase genre hint: `letter`, `invoice`, `certificate`, `bescheid` — the field that answers "what kind of piece is this", next to `raw_type`'s "what kind of source"), optional `scan_issues`, and the stage-1-only `suggested_cases` (a proposal, dropped at ingest). No `created:`, no `document_type:` — the note's creation time is a processing artifact, and a second genre field beside `source_kind` only splits the vocabulary.

At ingest this skill owns the transformation: `type: raw`, `raw_type:` by sink, `conversion_status:`, `source_date:` kept, `scan_issues:` carried over verbatim, `suggested_cases:` dropped, and the body left exactly as captured. A `case_id:`/`cases:` binding is never written onto the raw note — the case cites it from its own `## Stand`.

### Universal Frontmatter & OKF v0.3 Rules

- **`description:` (Progressive Disclosure):** Write `description:` so an agent can decide from frontmatter alone whether the note is relevant and worth reading. Use one concise, self-contained sentence capturing the note's subject, scope, or core claim — abstract enough to characterize the whole note rather than listing details, yet concrete enough (key entity, topic, or outcome) to distinguish it from neighbouring notes. Never prefix metadata already carried by `type:`, `raw_type:`, `class:`, `case_id:`, or folder path (no `"Case <ID> — "`, `"Concept for …"`, `"Raw source: "`, `"Master data for "`, `"Atomic claim — "`, `"Dossier zu "`). Quote whenever it contains `: `.
  - *Bad:* `"Raw source: TurboVault README"` · `"Concept for <ID> — masterdata"`
  - *Good:* `"TurboVault README covering MCP tools, GlueSQL frontmatter queries, Git write backend, and .turbovault.yaml immutability."` · `"Target model for atomic masterdata notes, tag-based grouping, Base lookup views, and OKF review states."`
- Quote every YAML scalar that contains `: ` (`description`, `source`, `attachment`, and similar).
- YAML keys and values stay English. Titles, headings, and prose follow the area language in `AGENTS.md`.
- **Zero `sources:` frontmatter array:** Provenance lives exclusively in body `## Citations` (`[[Wikilinks]]` + `#Heading` anchors + verbatim quotes), never in frontmatter `sources:` (`sources IS NULL` across all active wiki notes) or duplicate `source_count:`. With `.turbovault.yaml` `immutable:`, `validate_vault(checks=["sources"])` and `analyze_grounding` track body `[[Wikilinks]]` to `sources/` automatically.
- **Claim naming & description:** Name every claim `<CLM-ID> <Short Claim Title>.md` with a project-wide unique, 3-digit zero-padded sequential ID (`CLM-001`, `CLM-002`, …), comma-free and without any `<Short Fact Stem> - ` prefix. Follow the Progressive Disclosure `description:` rule above as a direct one-sentence proposition.
- **OKF lifecycle ↔ epistemic coupling:** On active notes (`status != "deprecated"`), `review_state: unverified` couples to `status: draft`, and `review_state: grounded | reviewed | stale | disputed` couples to `status: stable` (active stale/disputed notes stay visibly flagged in the Review Queue, never hidden as `deprecated`). Retired or replaced notes set `status: deprecated` + `superseded_by:` while retaining their historical `review_state` and `reviewed_on:`.
- **OKF `generated` & `verified[]` (block YAML):** Write `generated` and `verified[]` in indented block YAML (no `{ ... }` flow mappings) using simple actors **`agent`** (or `process:<id>`) and **`human:<id>`** (for example `human:olaf` — OKF §7 requires the `human:` prefix for `human-reviewed`). Never add a redundant `review_current` boolean (`validate_vault(checks=["lifecycle"])` detects `generated.at > max(verified[].at)` drift), and **never** encode a contradiction as a `verified[]` event — contradictions stay strictly in `review_state: disputed` + `open_contradictions:` + `### CTR-xx`.
- Wiki notes never carry `case_id:`, `dossier_id:`, `scope:`, or `case_kind:`. Host identifiers stay in host folders.
- `type: raw` notes never carry `status:`, `created:`, or `published:`. (`type: fact` and `type: claim` retain `created:`.)
- Zero `- [ ]` checkboxes in `sources/`, `knowledge/`, and root hubs.

## Hard Rules

Numbering follows the `knowledge-project` baseline. Rules 7, 8, and 10 belong to the host workflow skills (`dossier-project`, `product-project`).

**Hard Rule 1 — Single human review gate & independent Fact synthesis review.** New or substantively edited claims and facts enter as `review_state: unverified` (`status: draft`, empty `reviewed_on:`). Isolated Tier-2 grounding (`mode: grounding`, 100 % `true` against `complete` primary citations) advances `review_state: unverified → grounded` (`status: draft → stable`), appends a block-YAML entry (`by: agent`, `at: "..."`) to `verified[]`, and leaves `reviewed_on:` empty. Only explicit human approval sets `review_state: reviewed`, `reviewed_on: YYYY-MM-DD`, and appends a block-YAML entry (`by: "human:<id>"`, `at: "..."`) to `verified[]`. Exception: a pure additive citation confirmation plus `as_of:` bump, or a non-substantive `## Related` link, keeps `reviewed` and `reviewed_on:`. Parent Fact `review_state` tracks **synthesis review independently (`Option A`)**: re-flagged only when `## Summary`/comparison tables change or a child claim becomes `disputed` or `stale` (adding a new `grounded` detail claim does not dirty the Fact). The host applies its readiness filter; this skill applies the blocker filter in `references/ingest-and-compile.md`.

**Hard Rule 2 — Topic-first synthesis hubs, atomic claims & contradictions.** Cut parent `knowledge/facts/` by topic, concept, rule, or component (Synthesis Hubs: `## Summary`, optional comparison table, embedded ```` ```base ```` under `## Claims`, zero claim prose duplication and zero render scripts). Store individual verifiable propositions in `knowledge/claims/*.md`. **Facts and claims express version-neutral base knowledge**: version numbers appear only as a scope or `as_of` anchor, never as release history. Apply same-source updates in place (`review_state: unverified`, `status: draft`, clear `reviewed_on:`). Never silently overwrite a `reviewed` claim on a multi-source conflict: keep `status: stable`, set `review_state: disputed` (clearing `reviewed_on:`), increment `open_contradictions:`, add `### CTR-xx <Short Title>` inside the **affected claim note only** (never in the parent Fact), and surface it to the user.

**Hard Rule 3 — Section-anchored `## Citations` & derived `evidence_quality`.** Both claims and facts cite sources under `## Citations` using typed bullets `**Empirical:**` / `**Primary Official:**` / `**Primary Report:**` / `**Community:**` / `**Project Context:**` `[[<Raw Source or Activity>#<Heading>]] — "<1–2 line verbatim quote>"` (or `[Title](url)` externally). Keep `#Heading` anchors plain without inline Markdown backticks (`read_note(heading_equals=...)` strips backticks).
- **Single-section & line-range boundaries:** Short `sources/online/` or `sources/braindumps/` notes lacking `##` (H2+) subsections may cite `[[Source]] — "<verbatim quote>"` directly without synthetic `#H1` anchors (preserving `immutable:` on `sources/`). `L<start>–L<end>` anchors are permitted **only** alongside `sha256:`-pinned immutable local files or pinned commits, never as sole anchor on unpinned `sources/online/` captures lacking `sha256:`.
- **Derived `evidence_quality` & weakest-link rule:** Keep `evidence_quality: high | medium | low` strictly orthogonal to `review_state` and `status`, derived directly from `## Citations`: **`high`** (`>= 2` **independent** primary, official, or empirical sources — never circular copies), **`medium`** (`1` authoritative primary/official source OR an uncorroborated empirical measurement alone, including composite claims whose parts each rest on `1` primary/empirical source), **`low`** (`1` informal/community/secondary report or circular copies). Derived/composite claims inherit the **weakest** component level unless split. Active conflicts stay strictly in `review_state: disputed` + `open_contradictions:` + `### CTR-xx` (Blocker-first in Spot-Check Briefings), never in `evidence_quality:` or `verified[]`.

**Hard Rule 4 — Primary evidence, empirical activities & three-way epistemic separation.** Trace critical facts, figures, dates, and legal citations to `sources/` (`type: raw`, `conversion_status: complete`), the primary text, or **admissible empirical `cases/activities/` sections** (or host-designated evidence notes in non-case hosts such as `cs-project`) strictly meeting all three admissibility criteria: **(a) reproducible command, script, or local repository file + line range**; **(b) execution timestamp + tool/host/account environment context**; and **(c) verbatim observed output/exit codes** (eligible for Expedited Tier-2 Grounding and contributing toward `evidence_quality`). **Boundary:** interpretations, hypotheses, and design recommendations inside the same activity do **not** qualify as empirical citations. Never duplicate verbose terminal logs into `sources/` or `knowledge/`. Recompute numeric claims programmatically. Run isolated Tier-2 grounding (`mode: grounding`) to advance `unverified → grounded` before human review. Never apply an exhaustion rule: `null` stays `null`, never `false`. Keep three distinct epistemic properties strictly separate: **(1) source faithfulness (`grounded`)**; **(2) source authority and current applicability**; and **(3) human approval (`reviewed`)**. None implies the others.

**Hard Rule 5 — Raw originals stay put.** Never edit a `sources/` (`type: raw`) note after ingest, and never move or archive one. Never add processing flags to raw frontmatter; find unprocessed sources through incoming links. **`scan_issues:` is not such a flag:** an optional list of short strings describing the original's capture (a page that stayed rotated, a missing sheet, an unreadable stamp, an identifier that reads two ways, handwriting to be read on the paper), set once at ingest and never used to track workflow state. An absent `scan_issues:` asserts the capture was clean and the page-image check found nothing — so the body needs neither scan provenance nor a verification clause, and a doubtful document is never silent. Render form checkboxes as `☐`/`☑`/`☒` glyphs, never as Markdown task syntax. **Scoped exception (growing communication threads):** a thread under `sources/communication/` may be regenerated in place from a complete newer `.eml` export via `scripts/eml_to_md.py` (`references/communication-ingest.md`, updating `source:`, `sha256:`, `retrieved:`, `updated:`, `messages:`, `attachment:`, never deleting earlier messages).

**Hard Rule 6 — Master data belong to the user.** Default to atomic 1-entity-per-file notes (`knowledge/masterdata/<Entity>.md`) with stable file-level `[[Wikilinks]]` (compact-register carve-out for small `system`/`glossary` lookup tables up to ~15 rows); never copy lookup values into prose. Keep `class:` as the structural facet and use project-defined `tags:` (per `AGENTS.md`) for domain grouping. Master data adopt OKF `status: draft | stable | deprecated`, `review_state: unverified | reviewed | stale`, and `reviewed_on:` (optional `verified[]` with `human:<id>`) without `evidence_quality:` or `grounded`: user-entered values enter as `status: stable`, `review_state: reviewed`; agent-proposed values (e.g., extracted from correspondence) enter as `status: draft`, `review_state: unverified` until explicit human approval. Keep zero checkboxes in masterdata.

**Hard Rule 9 — Migration preserves epistemic state (generic part).** A structural migration is a schema or path change, not a new review or approval. Preserve documented approval dates and artifact maturity. Never infer `reviewed` or `final` from age, from a closed host case, or from migration approval; list uncertain mappings for user review.

**Hard Rule 11 — Archive isolation.** Exclude `archive/` from normal search and SQL (`exclude_paths: ["<wiki_root_prefix>archive/"]`). Zero active notes may link into `archive/`. Every archived note carries the `archived` tag. Read `archive/` only on explicit request.

## Host-Routing Hooks

These four hooks are the only exchange points between `project-wiki` and the host skill.

1. **Inbox delegation hook.** Triages `inbox/` across the 3-layer **Triage → Sinks** registry: Layer 1 Base Sinks (`sources/*`, `knowledge/{facts,claims,masterdata}/`, `Bookmarks <X>.md`) stay here; Layer 2 Workflow Sinks (`cases/`, `dossiers/`, `backlog/`, any `exclude_subpaths` entry) pass to host routing; Layer 3 Project Delta Sinks route per `Project AGENTS.md` while keeping originals in `sources/`. Unsure items stay in `inbox/`.
2. **Reverse fan-out hook (wiki → host).** On any update or deprecation (`status: deprecated`) of a `knowledge/facts/`, `knowledge/claims/`, or `sources/` note: call `get_links(path, direction="incoming")`; drop `<wiki_root_prefix>archive/`; update dependent `knowledge/` links here (resetting substantive dependents to `review_state: unverified`, `status: draft`, clearing `reviewed_on:`); hand remaining incoming paths under `exclude_subpaths` to the host as a fan-out list.
3. **External supersession hook (host → wiki).** When a host detects a `superseded`, `rejected`, or `deprecated` external decision or source (for example in `backlog/decisions/` or a `status: superseded` empirical `cases/activities/` note), it passes those superseded host paths (or already-resolved active citing wiki paths) here. This skill resolves incoming active `knowledge/facts/` and `knowledge/claims/` links via Check 7 and sets each dependent claim (plus any parent Fact whose synthesis relies on it) to `review_state: stale` (keeping `status: stable` and `reviewed_on:` until re-reviewed), or `disputed` on conflict, leaving the body unchanged until human re-review.
4. **Review-Escalation Hook (wiki → host).** When batch compile/triage leaves unresolved gaps or Check 9 flags actionable items, emit `{items: [{path, reason: stale | disputed | aging_unverified | grounding_gap | incomplete_raw | expired_stale_after, summary}]}`. Host skills bundle these into at most **one** open unmilestoned `fact-review` ticket; non-Backlog hosts print them in chat only.

## Workflows

| Task | Reference |
|---|---|
| 3-layer Triage → Sinks, ingest `sources/`, readiness filter, Two-Stage Absorb & 4-way delta-compile, review gate | `references/ingest-and-compile.md` |
| Email/communication thread ingest (`scripts/eml_to_md.py`), dedup, SHA-256 attachments, thread regen | `references/communication-ingest.md` |
| Classify and edit `knowledge/masterdata/` | `references/masterdata.md` |
| Transition phase (`status: deprecated`), archive retired notes, reverse fan-out | `references/archive-and-revise.md` |
| Grounding (`mode: grounding`), Spot-Check Briefing, Core Wiki Lint (Checks 1–14), `validate_vault` / `okf_validate`, retrieval trust | `references/verify-and-lint.md` |

Templates live in `assets/`: `template-claim.md`, `template-fact.md`, `template-knowledge.base`, `template-sources.base`, `template-masterdata.md`, `template-moc.md`, `template-raw.md`, `template-turbovault.yaml`. Placeholders: `{{entry_hub}}`, `{{wiki_root_prefix}}`, `{{parent_index}}`, `{{Project}}`, `{{x}}`, `{{YYYY-MM-DD}}`.

Scripts live in `scripts/`: `eml_to_md.py` (`python3 scripts/test_eml_to_md.py`).

## Validation & Pitfalls

- Verification, grounding, and Core Wiki Lint (Checks 1–14) are **agent-executed** when invoked. Report each check as passed, failed, not run, or not applicable with its exact scope. Run the host's workflow lint too.
- Quote any YAML scalar containing `: `. Use flat single-table SQL with `COALESCE(...)` for scalars (`review_state`, `evidence_quality`, `stale_after`); never run unguarded `['key']` or `LIKE` on nullable `generated`/`verified[]` maps/lists across mixed notes without a `CASE WHEN <col> IS NOT NULL THEN ... ELSE '' END` guard or a filtered subquery.
- Separate rendered visibility from persisted text: `query_base` evaluates `.base` files only, never `.md` embedded Base blocks; traverse `Fact ↔ Claims` via `get_links` or `query_frontmatter_sql`.
- Do not add `case_id:`, `dossier_id:`, or `scope:` to wiki notes, `sources:` arrays or `source_count:` to any wiki note (`sources IS NULL`), or `status:`/`created:`/`published:` to `type: raw` notes. Never self-approve `reviewed`, set `reviewed_on:`, or append `human:<id>` to `verified[]`.
- `analyze_grounding` ignores wikilinks when `.turbovault.yaml` is absent (and skips non-`immutable:` paths such as `cases/activities/` even with `.turbovault.yaml`); rely on `## Citations` + `get_links(outgoing)`.

## Verification

- `Project AGENTS.md` declares `wiki_root`, `entry_hub`, and `exclude_subpaths`, and lists both host skill and `project-wiki` under `Mandatory skills`. Standalone vaults carry `.turbovault.yaml`.
- Core Wiki Lint (Checks 1–14) ran with rendered predicates; `validate_vault(checks=["sources", "stale", "lifecycle"])` and `okf_validate` (where applicable) report 0 drift defects.
- `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")` and `"Claims"` evaluate cleanly and match Check 9.
- `graph_report(kind="broken_links")` shows no broken links in wiki-scope notes.
- Script tests pass: `python3 scripts/test_eml_to_md.py`.
