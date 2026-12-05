---
name: project-wiki
description: "Use when curating vault sources, facts, and master data."
version: "2.0.2"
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

The composed epistemic core of a project vault. It owns the **sources** (`sources/{documents,communication,online,braindumps}/` immutable primary evidence), the **knowledge** (`knowledge/facts/` atomic `fact` notes, `knowledge/masterdata/` user-owned lookup data, the `Knowledge <X>.base` review view), layered **Triage → Sinks** routing, single-gate grounding and human review, retrieval trust grading, and archive isolation.

`project-wiki` is a **companion**, not a project type (`metadata.scope: companion`). It declares no `Containertyp`, never creates `AGENTS.md`, and has no case, dossier, or Backlog.md coupling. A host `Projektskill` (`dossier-project`, `product-project`, or a future `cs-project`) owns the workflow, writes `Project AGENTS.md`, lists both itself and `project-wiki` under `Mandatory skills`, and binds this skill through the contract below. Precedence (vault → `Projektskill` → project) is defined in `hermes-projects`.

## When to Use

- Ingest a document, communication, online capture, or braindump into `sources/`
- Triage `inbox/` drops across wiki base sinks, host workflow sinks, and project delta sinks
- Compile, update, ground, review, or dispute `knowledge/facts/` notes
- Create or revise `knowledge/masterdata/` entries (only on the user's instruction)
- Supersede, mark stale, or archive wiki notes
- Run grounding checks, retrieval with trust grading, or the Core Wiki Lint

Not for: case, dossier, backlog, or ticket workflows (host skill); the multi-domain `wiki/` folder (`vault-wiki`); standalone deliverables (`authoring-project`); projects whose vault is not TurboVault-registered.

## Requirements

- A TurboVault-registered vault in the active profile (`turbovault-use`). Embedded project vaults are unregistered by default; register one only after explicit per-profile user approval (`hermes-projects`). Never register a work vault in a private profile.
- A host `Projektskill` is loaded, and the project's `Project AGENTS.md` declares the binding below.

## Binding Contract

The host skill writes these parameters under `## Setup` in `Project AGENTS.md`; this skill reads them.

| Parameter | Shared vault (`akademeia`, `work`) | Embedded vault |
|---|---|---|
| `wiki_root` | `projects/<x>/` | `.` (vault root) or `<subdir>/` |
| `wiki_root_prefix` (derived) | `projects/<x>/` | `""` at vault root, else `<subdir>/` |
| `entry_hub` | `+<X>` | `INDEX` or the configured root MoC |
| `exclude_subpaths` | host-owned subpaths, e.g. `[backlog/, cases/, dossiers/]` | `[]` or host-owned subdirectories |
| `parent_index` (template only) | sub-index the entry hub links to, e.g. `projects/INDEX` | omit |

Rules:

- `entry_hub` is the note name without `.md`. Templates render it as `[[{{entry_hub}}]]`.
- `wiki_root_prefix` is `wiki_root` plus a trailing slash, or the empty string at the vault root. Never a leading slash.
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
- **Obsidian Base:** `template-knowledge.base` renders `file.inFolder("<wiki_root_prefix>knowledge")` and `not file.inFolder("<wiki_root_prefix>archive")`. With an empty prefix: `file.inFolder("knowledge")`, no leading slash.
- Rendered examples for two bindings are in `references/verify-and-lint.md` (Part 2).
- `LIKE` treats `_` as a wildcard. Avoid underscores in `wiki_root`, or the prefix matches neighbouring folders.

## Folder, Type, and Status Matrix

Paths are relative to `<wiki_root_prefix>`. All four `sources/` subfolders are lazy (created only with their first note).

| Folder | `type:` | `status:` / Key Fields | Notes |
|---|---|---|---|
| `inbox/` | none | none | Unclassified drops; zero frontmatter |
| `sources/documents/` | `raw` | no `status:`; `raw_type: document`, `conversion_status: complete \| incomplete`, `source_date:`, `source:`, optional `sha256:`, `source_kind:` | Immutable; `YYYY-MM-DD <Title>.md`; zero `created:`, `published:`, `case_id:` |
| `sources/communication/` | `raw` | no `status:`; `raw_type: communication`, `conversion_status: complete \| incomplete`, `source_date:`, optional `retrieved:`, `source:`, `sha256:`, `source_kind:`, `messages:`, `attachment:` | Immutable (except growing email thread regen); `YYYY-MM-DD <Title>.md`; zero `case_id:` |
| `sources/online/` | `raw` | no `status:`; `raw_type: online`, `conversion_status: complete \| incomplete`, `retrieved:` (req.), optional `source_date:`, `source:`, `source_kind:` | Immutable; `YYYY-MM-DD <Title>.md`; zero `created:`, `published:`, `case_id:` |
| `sources/braindumps/` | `raw` | no `status:`; `raw_type: braindump`, `conversion_status: complete \| incomplete`, `source_date:`, `source:`, optional `source_kind:` | Immutable; `YYYY-MM-DD <Title>.md`; zero `created:`, `published:`, `case_id:` |
| `knowledge/facts/` | `fact` | `unverified`, `grounded`, `reviewed`, `stale`, `disputed`, `superseded` | `as_of:`, `created:`, `reviewed_on:`, `superseded_by:`, optional integer `open_contradictions:` |
| `knowledge/masterdata/` | `masterdata` | none | `class:` = `contact`, `asset`, `system`, `schedule`, or `glossary` |
| root `Bookmarks <X>.md` | `bookmarks` | none | Curated external links |
| root `Knowledge <X>.base` | Obsidian Base | — | Review Queue, Facts, Masterdata views |
| `archive/` | as retired | as retired | Tag `archived`; excluded from normal retrieval |
| root `<entry_hub>` | `moc` | — | Entry hub linking the Knowledge sections |

Common to all wiki notes: `description`, `type`, `updated`, `tags: [project/<x>]`, and `topics: ["[[<entry_hub>]]"]`. `topics:` links MoCs, never tags.

Universal frontmatter rules:

- Quote every YAML scalar that contains `: ` (`description`, `source`, `attachment`, and similar).
- YAML keys and values stay English. Titles, headings, and prose follow the area language in `AGENTS.md`.
- Provenance lives in body `## Citations` (or `## Quellen` in German areas), never in a frontmatter `sources:` array.
- Wiki notes never carry `case_id:`, `dossier_id:`, `scope:`, or `case_kind:`. Host identifiers stay in host folders.
- `type: raw` notes never carry `status:`, `created:`, or `published:`. (`type: fact` retains `created:`.)
- Zero `- [ ]` checkboxes in `sources/`, `knowledge/`, and root hubs.

## Hard Rules

Numbering follows the `knowledge-project` baseline. Rules 7, 8, and 10 belong to the host workflow skills (`dossier-project`, `product-project`).

**Hard Rule 1 — Single human review gate.** New or substantively edited facts enter `knowledge/facts/` as `status: unverified` (with empty `reviewed_on:`). Isolated Tier-2 grounding (`mode: grounding`, 100 % `true` against `complete` primary citations) advances `unverified → grounded` without setting `reviewed_on:`. Only explicit human approval sets `status: reviewed` and `reviewed_on: YYYY-MM-DD` (no separate grounding-date frontmatter key; grounding provenance lives in `## Citations`, `as_of:`, and `updated:`). Exception: a pure additive citation confirmation (`## Citations` entry plus `as_of:` bump) or a non-substantive see-also link under `## Related` keeps `reviewed` and `reviewed_on:`. The host workflow applies its readiness filter before offering workflow candidates; this skill applies the blocker filter in `references/ingest-and-compile.md`.

**Hard Rule 2 — In-place updates versus conflicts.** Cut facts by topic, concept, rule, or component, never as 1:1 source summaries. **Facts are version-neutral base knowledge**: a fact explains what the entity is and does, not one release of it. Version numbers appear only as a scope or `as_of` measurement anchor, never as content — no `new in X`, no upgrade deltas, no release history, no per-version behavior. On a product upgrade, rewrite the fact in place to the new stable state; the delta record belongs to the host's change or case documentation. Same-source temporal updates or substantive edits are applied in place, reset `status: unverified`, and clear `reviewed_on:`; there is no inline claim ledger. Never silently overwrite a `reviewed` fact on a simultaneous multi-source contradiction: set `status: disputed` (clearing `reviewed_on:`) or, on opt-in `### CLM-xx` anchors, keep `reviewed` and add a `### CTR-xx` block with incremented `open_contradictions:`, and surface it to the user.

**Hard Rule 3 — Citations.** List sources in body `## Citations` as `[[Wikilinks]]` or `[Title](url)`. Large or multi-section raw sources need a section, page, timestamp, or short verbatim quote anchor.

**Hard Rule 4 — Primary evidence & three-way epistemic separation.** Trace critical facts, figures, dates, and legal citations to `sources/` (`type: raw`, `conversion_status: complete`) or the primary text. Recompute numeric claims programmatically. Run isolated Tier-2 grounding (`mode: grounding`) to advance `unverified → grounded` before human review. Never apply an exhaustion rule: `null` stays `null`, never `false`. Keep three distinct epistemic properties strictly separate: **(1) source faithfulness (`grounded`)** — whether a claim matches its cited text; **(2) source authority and current applicability** — whether the cited source is authoritative and still valid; and **(3) human approval (`reviewed`)** — explicit user sign-off recorded in `reviewed_on:`. None of the three implies the others.

**Hard Rule 5 — Raw originals stay put.** Never edit a `sources/` (`type: raw`) note after ingest, and never move or archive one to make room for other notes. Never add processing flags to raw frontmatter; find unprocessed sources through incoming links. Render form checkboxes as `☐`/`☑`/`☒` glyphs, never as Markdown task syntax. **Scoped exception (growing email threads):** a thread under `sources/communication/` may be regenerated in place from a complete newer `.eml` export via `eml_to_md.py` (updating `source:`, `sha256:`, `retrieved:`, `updated:`, `messages:`, `attachment:`, never deleting earlier messages).

**Hard Rule 6 — Master data belong to the user.** Cite `knowledge/masterdata/` by `[[Wikilink]]`; never copy lookup values into prose. Create or change a value only on explicit user instruction. Keep zero `status:` and zero checkboxes in masterdata.

**Hard Rule 9 — Migration preserves epistemic state (generic part).** A structural migration is a schema or path change, not a new review or approval. Preserve documented approval dates and artifact maturity. Never infer `reviewed` or `final` from age, from a closed host case, or from migration approval. Record uncertain mappings for user review instead of inventing history. Rollout tracking and label rules belong to the host workflow skills.

**Hard Rule 11 — Archive isolation.** Exclude `archive/` from normal search and SQL (`exclude_paths: ["<wiki_root_prefix>archive/"]`). Zero active notes may link into `archive/`. Every archived note carries the `archived` tag. Read `archive/` only on explicit request.

## Host-Routing Hooks

These four hooks are the only exchange points between `project-wiki` and the host skill. The references call them by name.

1. **Inbox delegation hook.** This skill triages `inbox/` items across the 3-layer **Triage → Sinks** registry: Layer 1 Base Sinks (`sources/{documents,communication,online,braindumps}/`, `knowledge/{facts,masterdata}/`, root `Bookmarks <X>.md`) belong here; Layer 2 Workflow Sinks (`cases/`, `dossiers/`, `backlog/`, or any `exclude_subpaths` entry) pass unchanged to the host routing rules; Layer 3 Project Delta Sinks declared in `Project AGENTS.md` route per project rules while preserving originals in `sources/`. Unsure items stay in `inbox/`.
2. **Reverse fan-out hook (wiki → host).** On any update or supersession of a `knowledge/facts/` or `sources/` note: query `get_links(path, direction="incoming")`; drop every path under `<wiki_root_prefix>archive/`; update the remaining dependent `knowledge/` links here (resetting substantive dependents to `status: unverified` and clearing `reviewed_on:`); hand every remaining incoming path under an `exclude_subpaths` entry to the host as a fan-out list.
3. **External supersession hook (host → wiki).** When a host detects a `superseded`, `rejected`, or `deprecated` external decision or source (for example a host-owned decision record in `backlog/decisions/`), it queries `get_links(<decision_path>, direction="incoming")`, keeps only paths under `<wiki_root_prefix>knowledge/facts/`, and passes them here. This skill sets each to `status: stale` (retaining `reviewed_on:` until re-reviewed), or `disputed` when another source conflicts, and leaves the body unchanged until a human re-reviews it.
4. **Review-Escalation Hook (wiki → host).** When a batch compile/triage leaves unresolved gaps or an agent-executed Core Wiki Lint Check 9 run flags actionable items, this skill emits a structured payload `{items: [{path, reason: stale | disputed | aging_unverified | grounding_gap | incomplete_raw, summary}]}`. Host skills bundle these into at most **one** open unmilestoned `fact-review` ticket (with `--type task` in `product-project`; without `--type` in `dossier-project`); non-Backlog hosts print the structured bundle in the Lint/chat report only. Clean ingests never emit an escalation ticket.

## Workflows

| Task | Reference |
|---|---|
| 3-layer Triage → Sinks, ingest `sources/`, readiness filter, 4-way delta-compile, grounding & single review gate | `references/ingest-and-compile.md` |
| Classify and edit `knowledge/masterdata/` | `references/masterdata.md` |
| Transition phase, archive retired notes, reverse fan-out procedure | `references/archive-and-revise.md` |
| Grounding (`mode: grounding`), Core Wiki Lint (Checks 1–13), retrieval trust grading | `references/verify-and-lint.md` |

Templates live in `assets/`. Read the matching template before creating a note.

Template placeholders: `{{entry_hub}}`, `{{wiki_root_prefix}}` (only in `template-knowledge.base`), `{{parent_index}}`, `{{Project}}`, `{{x}}` (project slug in tags), `{{YYYY-MM-DD}}`.

## Validation

- All verification, grounding, and Core Wiki Lint checks are **agent-executed** when invoked in a session — no background cron, daemon, or automatic scheduler exists. `Knowledge <X>.base` exposes open review work passively without scheduling or triggering runs.
- Run Core Wiki Lint (`references/verify-and-lint.md`) with the rendered predicates. Report each check as passed, failed, not run, or not applicable, with its exact scope. Never claim a check ran if it was skipped or partially filtered.
- The host's workflow lint covers case, dossier, backlog, and communication-link checks. Run it as well; neither replaces the other.
- Lint proves schema and link integrity only. It does not prove grounding, source authority, or human approval.

## Pitfalls

- An unquoted `: ` in a frontmatter scalar makes TurboVault drop the whole frontmatter silently. Quote every such scalar.
- Use flat single-table SQL with `COALESCE(...)`. Nested `NOT IN (SELECT …)` subqueries and bare `OR <optional_col> > 0` predicates time out or collapse under GlueSQL.
- A `case_id:`, `dossier_id:`, or `scope:` in a wiki note fails Checks 3 and 6. Those identifiers belong to host folders.
- Putting `status:`, `created:`, or `published:` on a `type: raw` note fails Check 6.
- With an empty `wiki_root_prefix` the scope covers the whole vault. List `wiki/` and every non-wiki area in `exclude_subpaths`.
- Do not write phone numbers, e-mail addresses, or URLs as `[[…]]`; they become broken link targets. Use plain text or `[text](url)`.
- Never archive a `sources/` (`type: raw`) note; raw originals stay in place permanently.
- Ranking scores and retrieval order are not proof. Always inspect `status`, `open_contradictions`, `as_of`, and `## Citations` per the retrieval trust rules.
- Separate rendered visibility from persisted text when evaluating embedded Bases or transclusions: a visible table does not establish that its rows are searchable or readable in the parent note's context. Test the actual retrieval surfaces before recommending materialization or claiming that search loses the parent context (`references/verify-and-lint.md`, Part 3).
- A fact that reads like a release-notes digest is scoped wrong: facts explain the entity, not a version. Cite the stable product surface (README, docs) for capability claims; release notes support dated history claims only, which belong in change/case records, not in facts.
- `analyze_grounding` is not a citation check: in this vault (verified on TurboVault 4.1.0 and 4.2.0) it counts only `[text](url)` links under a Citations heading, never `[[wikilinks]]`, so a fact whose `## Citations` entries are wikilinks reads `uncited: true`. The release notes describe broader source/`sources` counting, but that is not a grounding signal here; verify behavior before relying on it. The `## Citations` body is the citation list; `get_links(path, direction="outgoing")` only resolves the internal targets named there. Never use its counts as a grounding signal (`references/verify-and-lint.md`, Part 1).
- Wiki rules never edit host-owned notes (cases, dossiers, backlog). Use the hooks.

## Verification

- `Project AGENTS.md` declares `wiki_root`, `entry_hub`, and `exclude_subpaths` (without `sources/communication/`), and lists both the host skill and `project-wiki` under `Mandatory skills`.
- Core Wiki Lint ran with the rendered predicates; every failing row is listed.
- `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")` evaluates cleanly and matches the Check 9 open-queue query.
- `graph_report(kind="broken_links")` shows no broken links in wiki-scope notes.
