---
name: project-wiki
description: "Use when curating vault sources, claims, and facts."
version: "3.6.0"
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

For `standalone` vaults, all defaults are implicit — `AGENTS.md` only needs to declare overrides (`embedded` vaults declare `wiki_root: <subdir>/`; legacy shared vaults declare `wiki_root: projects/<x>/` and `entry_hub: +<X>`).

| Parameter | Default (`standalone`) | Override (`embedded` / legacy shared vault) |
|---|---|---|
| `wiki_root` | `.` (implicit at vault root) | `<subdir>/` (`embedded`) or `projects/<x>/` (legacy) |
| `wiki_root_prefix` (derived) | `""` at vault root | `<subdir>/` or `projects/<x>/` (never a leading slash) |
| `entry_hub` | `INDEX` (`INDEX.md`, `vault-ops` convention; intentionally uppercase, not OKF §8 `index.md`) | `+<X>` (legacy) or configured root MoC name without `.md` |
| `parent_index` (template only) | omit | sub-index the entry hub links to (legacy shared vaults) |

Rules:

- `entry_hub` is the note name without `.md`. Templates render it as `[[{{entry_hub}}]]`.
- `wiki_root_prefix` is `wiki_root` plus a trailing slash, or the empty string when `wiki_root` is `.` or `""`. Never a leading slash.
- **Core SQL scope (positive list — no `exclude_subpaths` required).** Every Core query scopes exclusively to `project-wiki`'s own paths (`sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md`, `Bookmarks %.md`), excluding `archive/`:

  ```sql
  SELECT path FROM files
  WHERE (path LIKE '<wiki_root_prefix>sources/%'
      OR path LIKE '<wiki_root_prefix>knowledge/%'
      OR path LIKE '<wiki_root_prefix>inbox/%'
      OR path = '<wiki_root_prefix><entry_hub>.md'
      OR path LIKE '<wiki_root_prefix>Bookmarks %.md')
    AND path NOT LIKE '<wiki_root_prefix>archive/%'
  ```

  Host-owned folders (`cases/`, `domains/`, `dossiers/`, `backlog/`, `wiki/`, or custom project folders) are automatically ignored without maintaining an `exclude_subpaths` list.
- **Exception:** Check 12 (`graph_report`) and Check 13 (`HeadingRef`, basename clashes) scan `<wiki_root_prefix>%` minus `<wiki_root_prefix>archive/%` across the full project vault.
- **Obsidian Bases:** `template-knowledge.base` renders `file.inFolder("<wiki_root_prefix>knowledge")` and `not file.inFolder("<wiki_root_prefix>archive")`, `template-sources.base` renders `file.inFolder("<wiki_root_prefix>sources")` and `not file.inFolder("<wiki_root_prefix>archive")`, and `template-fact.md` renders `file.inFolder("<wiki_root_prefix>knowledge/claims")`. With an empty prefix: `file.inFolder("knowledge")` / `file.inFolder("sources")` / `file.inFolder("knowledge/claims")`, no leading slash.
- `LIKE` treats `_` as a wildcard. Avoid underscores in `wiki_root`, or the prefix matches neighbouring folders.

## Folder, Type, and Status Matrix

Paths are relative to `<wiki_root_prefix>`. All four `sources/` subfolders and `knowledge/claims/` are lazy (created only with their first note).

| Folder | `type:` | `status:` / Key Fields | Notes |
|---|---|---|---|
| `inbox/` | none | none (`references/ingest-and-compile.md` handover) | Unclassified drops carry zero frontmatter; capture-skill (`document-intake`) notes pre-fill source fields |
| `sources/documents/` | `raw` | no `status:`; `raw_type: document`, `conversion_status: complete \| incomplete`, `source_date:`, `source:`, optional `sha256:`, `source_kind:`, `scan_issues:` | Immutable; `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:`; document body only |
| `sources/communication/` | `raw` | no `status:`; `raw_type: communication`, `conversion_status: complete \| incomplete`, `source_date:`, optional `retrieved:`, `source:`, `sha256:`, `source_kind:`, `messages:`, `attachment:` | Immutable (except growing email thread regen); `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `case_id:`, `sources:` |
| `sources/online/` | `raw` | no `status:`; `raw_type: online`, `conversion_status: complete \| incomplete`, `retrieved:` (req.), optional `source_date:`, `source:`, `source_kind:` | Immutable; `<Title> YYYYMMDD.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:` |
| `sources/braindumps/` | `raw` | no `status:`; `raw_type: braindump`, `conversion_status: complete \| incomplete`, `source_date:`, optional `sha256:`, `source_kind:` | Immutable; `YYYYMMDD <Title>.md` (legacy `YYYY-MM-DD` tolerated); zero `created:`, `published:`, `case_id:`, `sources:` |
| `knowledge/facts/` | `fact` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| grounded \| reviewed \| stale \| disputed` | Option 2a Synthesis Hub (`## Summary`, optional table, embedded ```` ```base ```` under `## Claims`); `as_of:`, `created:`, `reviewed_on:`, `superseded_by:`, optional `stale_after:`, `open_contradictions:`, `generated`, `verified[]`; zero `sources:` |
| `knowledge/claims/` | `claim` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| grounded \| reviewed \| stale \| disputed`; `evidence_quality: high \| medium \| low` | `<CLM-ID> <Short Claim Title>.md`; `fact:`, `claim_id:`, `as_of:`, `created:`, `reviewed_on:`, `superseded_by:`, optional `stale_after:`, `open_contradictions:`, `generated`, `verified[]`; zero `sources:`, zero `source_count:` |
| `knowledge/masterdata/` | `masterdata` | OKF `status: draft \| stable \| deprecated`; `review_state: unverified \| reviewed \| stale`; `reviewed_on:`; `class:` (`contact \| asset \| system \| schedule \| glossary`); zero `evidence_quality:`/`grounded`/`sources:` | Atomic 1-entity-per-file (`<Entity>.md`) + compact-register carve-out (`system`/`glossary` ≤ ~15 rows); tag-based grouping per `AGENTS.md` |
| root `Bookmarks <X>.md` | `bookmarks` | none | Curated external links |
| root `Knowledge <X>.base` | Obsidian Base | — | Review Queue, Claims, Weak Claims, Facts, Masterdata views |
| root `Sources <X>.base` | Obsidian Base | — | All Sources, Documents, Communication, Online, Braindumps, Incomplete views |
| `archive/` | as retired | as retired | Tag `archived`; excluded from normal retrieval |
| root `<entry_hub>` | `moc` | — | Entry hub with `## Views` (linking `.base` files) plus parent `facts/` and `masterdata/` (never individual `claims/`) |

Common to all wiki notes: `description`, `type`, `updated`, and `tags:` (project-defined semantic tag schema per `Project AGENTS.md` or `conventions.md`; standalone/embedded vaults omit mandatory `project/<x>` tags and universal `topics: ["[[<entry_hub>]]"]` on `sources/` and `knowledge/`). Legacy shared-vault projects (`Containertyp: vault`) retain `tags: [project/<x>]` and `topics: ["[[<entry_hub>]]"]`. Capture-skill inbox handover rules live in `references/ingest-and-compile.md` §2.

### Universal Frontmatter & OKF v0.3 Rules

- **`description:` (Progressive Disclosure):** Write one concise, self-contained sentence so an agent can judge relevance from frontmatter alone — abstract enough to summarize the note, concrete enough (key entity/scope/outcome) to distinguish it from neighbours. Never prefix metadata already in `type:`, `raw_type:`, `class:`, `case_id:`, or folder path (no `"Case <ID> — "`, `"Concept for …"`, `"Raw source: "`, `"Master data for "`, `"Atomic claim — "`, `"Dossier zu "`). Quote whenever it contains `: `.
  - *Bad:* `"Raw source: TurboVault README"` · *Good:* `"TurboVault README covering MCP tools, GlueSQL queries, Git write backend, and .turbovault.yaml immutability."`
- Quote every YAML scalar containing `: `. Keep YAML keys/values English; titles, headings, and prose follow `AGENTS.md`.
- **Zero `sources:` frontmatter array:** Provenance lives exclusively in body `## Citations` (`[[Wikilinks]]` + `#Heading` anchors + verbatim quotes), never in frontmatter `sources:` or `source_count:`.
- **Claim naming:** `<CLM-ID> <Short Claim Title>.md` (3-digit zero-padded project-wide ID `CLM-001`, …; comma-free; no `<Short Fact Stem> - ` prefix).
- **OKF lifecycle ↔ epistemic coupling:** Active notes (`status != "deprecated"`) couple `review_state: unverified` to `status: draft`, and `grounded | reviewed | stale | disputed` to `status: stable` (never hide active stale/disputed notes as `deprecated`). Retired notes set `status: deprecated` + `superseded_by:` while preserving historical `review_state` and `reviewed_on:`.
- **OKF `generated` & `verified[]` (block YAML):** Use indented block YAML (no `{ ... }` flow mappings) with actors **`agent`** (or `process:<id>`) and **`human:<id>`** (OKF §7 requires `human:` prefix). Never add `review_current` (`validate_vault(checks=["lifecycle"])` detects drift), and **never** encode contradictions in `verified[]` (keep them in `review_state: disputed` + `open_contradictions:` + `### CTR-xx`).
- Wiki notes never carry `case_id:`, `dossier_id:`, `scope:`, or `case_kind:`. `type: raw` notes never carry `status:`, `created:`, or `published:`. Zero `- [ ]` checkboxes in `sources/`, `knowledge/`, and root hubs.

## Hard Rules

Numbering follows the `knowledge-project` baseline. Rules 7, 8, and 10 belong to host workflow skills (`dossier-project`, `product-project`).

**Hard Rule 1 — Single human review gate & independent Fact synthesis review.** New or substantively edited claims/facts enter as `review_state: unverified` (`status: draft`, empty `reviewed_on:`). Isolated Tier-2 grounding (`mode: grounding`, 100 % `true` against `complete` primary citations) advances `unverified → grounded` (`draft → stable`), appends `by: agent` to `verified[]`, and leaves `reviewed_on:` empty. Only explicit human approval sets `review_state: reviewed`, `reviewed_on: YYYY-MM-DD`, and appends `by: "human:<id>"` to `verified[]`. Exception: pure additive citation confirmation + `as_of:` bump or non-substantive `## Related` keeps `reviewed`. Parent Fact `review_state` tracks synthesis independently (`Option A`): re-flagged only when `## Summary`/tables change or a child claim turns `disputed`/`stale`. Details: `references/ingest-and-compile.md`.

**Hard Rule 2 — Topic-first synthesis hubs, atomic claims & contradictions.** Cut `knowledge/facts/` by topic/component (Synthesis Hubs with `## Summary`, optional table, embedded ```` ```base ```` under `## Claims`, zero claim prose duplication). Store verifiable propositions in `knowledge/claims/*.md`. Keep facts/claims version-neutral (version numbers only as scope/`as_of` anchors). Apply same-source updates in place (`unverified`/`draft`, clear `reviewed_on:`). Never silently overwrite a `reviewed` claim on multi-source conflict: keep `status: stable`, set `review_state: disputed` (clear `reviewed_on:`), increment `open_contradictions:`, add `### CTR-xx <Short Title>` in the **affected claim only**, and surface it to the user.

**Hard Rule 3 — Section-anchored `## Citations` & derived `evidence_quality`.** Cite sources under `## Citations` with typed bullets (`**Empirical:**` / `**Primary Official:**` / `**Primary Report:**` / `**Community:**` / `**Project Context:**`) `[[<Source or Activity>#<Heading>]] — "<1–2 line verbatim quote>"` (plain `#Heading` without backticks; single-section short `sources/online/` or `sources/braindumps/` may omit `#Heading`; `L<start>–L<end>` only alongside `sha256:`-pinned local files or commits). Derive `evidence_quality: high | medium | low` orthogonally from `## Citations` (`high` = ≥2 independent primary/official/empirical sources; `medium` = 1 authoritative/empirical source or 1+1 composite; `low` = informal/community/circular; weakest-link rule on composites). Details: `references/verify-and-lint.md`.

**Hard Rule 4 — Primary evidence, empirical activities & three-way epistemic separation.** Trace critical facts, figures, dates, and legal citations to `sources/` (`type: raw`, `conversion_status: complete`) or **admissible empirical `cases/activities/` sections** meeting all three criteria: (a) reproducible command/script or repo file + line range; (b) timestamp + environment context; (c) verbatim observed output/exit codes (interpretations/recommendations never qualify). Never duplicate verbose logs into `sources/`/`knowledge/`. Recompute numeric claims programmatically. Never apply an exhaustion rule (`null` stays `null`, never `false`). Keep **(1) source faithfulness (`grounded`)**, **(2) authority/applicability**, and **(3) human approval (`reviewed`)** strictly separate.

**Hard Rule 5 — Raw originals stay put.** Never edit, move, or archive a `sources/` (`type: raw`) note after ingest, and never add processing flags to raw frontmatter (find unprocessed sources via incoming links). Optional `scan_issues:` (set once at ingest; never empty) records capture defects rather than workflow state (`references/ingest-and-compile.md` §2). Render form checkboxes as `☐`/`☑`/`☒`, never Markdown tasks. **Scoped exception (growing communication threads):** regenerate in place under `sources/communication/` from a complete newer `.eml` export via `scripts/eml_to_md.py` (`references/communication-ingest.md`), never deleting earlier messages.

**Hard Rule 6 — Master data belong to the user.** Default to atomic 1-entity-per-file notes (`knowledge/masterdata/<Entity>.md`) with file-level `[[Wikilinks]]` (compact-register carve-out for small `system`/`glossary` tables ≤ ~15 rows); never copy lookup values into prose. Keep `class:` as structural facet and project-defined `tags:` (`AGENTS.md`) for grouping. Masterdata adopt OKF `status: draft | stable | deprecated`, `review_state: unverified | reviewed | stale`, and `reviewed_on:` without `evidence_quality:` or `grounded` (user-entered: `stable`/`reviewed`; agent-proposed: `draft`/`unverified` until human approval). Zero checkboxes. Details: `references/masterdata.md`.

**Hard Rule 9 — Migration preserves epistemic state (generic part).** Structural migrations change schema/paths, never review state. Preserve `reviewed_on:` and maturity; never infer `reviewed`/`final` from age, closed cases, or migration approval; flag uncertain mappings for user review.

**Hard Rule 11 — Archive isolation.** Exclude `archive/` from normal search and SQL (`exclude_paths: ["<wiki_root_prefix>archive/"]`). Zero active notes may link into `archive/`. Every archived note carries tag `archived`. Read `archive/` only on explicit request.

## Host-Routing Hooks

These four hooks are the only exchange points between `project-wiki` and the host skill:

1. **Inbox delegation hook:** Triages `inbox/` across 3 layers — Layer 1 Base Sinks (`sources/*`, `knowledge/*`, `Bookmarks <X>.md`) stay here; Layer 2 Workflow Sinks (`cases/`, `dossiers/`, `domains/`, `backlog/`) pass to host; Layer 3 **Custom Sinks** (project-specific extra directories/files such as JSON/CSV lookup ledgers) follow `Project AGENTS.md`. Unsure items stay in `inbox/`.
2. **Reverse fan-out hook (wiki → host):** On update/deprecation of `knowledge/facts/`, `knowledge/claims/`, or `sources/`: run `get_links(path, direction="incoming")`, drop `archive/`, update dependent `knowledge/` notes here, and hand any remaining active incoming links outside the wiki positive list to the host.
3. **External supersession hook (host → wiki):** Host passes `superseded`/`rejected`/`deprecated` decisions or empirical activities; Check 7 marks active dependent claims (and affected parent Facts) `review_state: stale` (or `disputed` on conflict) without altering prose until human re-review.
4. **Review-Escalation Hook (wiki → host):** Emits `{items: [{path, reason: stale | disputed | aging_unverified | grounding_gap | incomplete_raw | expired_stale_after, summary}]}`; Backlog hosts bundle into at most one open unmilestoned `fact-review` ticket.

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

- `Project AGENTS.md` lists both host skill and `project-wiki` under `Mandatory Skills` (and declares `wiki_root` / `entry_hub` overrides when non-default). Standalone vaults carry `.turbovault.yaml`.
- Core Wiki Lint (Checks 1–14) ran with rendered predicates; `validate_vault(checks=["sources", "stale", "lifecycle"])` and `okf_validate` (where applicable) report 0 drift defects.
- `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")` and `"Claims"` evaluate cleanly and match Check 9.
- `graph_report(kind="broken_links")` shows no broken links in wiki-scope notes.
- Script tests pass: `python3 scripts/test_eml_to_md.py`.
