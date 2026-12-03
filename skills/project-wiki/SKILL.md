---
name: project-wiki
description: "Use when curating vault sources, facts, and master data."
version: "1.0.0"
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

The composed epistemic core of a project vault. It owns the **sources** (`sources/raw/` immutable evidence, `sources/derived/` secondary extracts), the **knowledge** (`knowledge/facts/` atomic `fact` notes, `knowledge/masterdata/` user-owned lookup data, the `Knowledge <X>.base` review view), the two-gate promotion between them, and archive isolation.

`project-wiki` is a **companion**, not a project type (`metadata.scope: companion`). It declares no `Containertyp`, never creates `AGENTS.md`, and has no case, dossier, or Backlog.md coupling. A host `Projektskill` (`dossier-project`, `product-project`, or a future `cs-project`) owns the workflow, writes `Project AGENTS.md`, lists both itself and `project-wiki` under `Mandatory skills`, and binds this skill through the contract below. Precedence (vault → `Projektskill` → project) is defined in `hermes-projects`.

## When to Use

- Ingest a document, article, or paper into `sources/raw/`, or derive a `sources/derived/` note
- Triage `inbox/` drops whose target is a wiki note; route the rest to the host
- Compile, update, promote, or dispute `knowledge/facts/` notes
- Create or revise `knowledge/masterdata/` entries (only on the user's instruction)
- Supersede, mark stale, or archive wiki notes
- Run grounding checks or the Core Wiki Lint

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
| `exclude_subpaths` | host-owned subpaths, e.g. `[backlog/, cases/, dossiers/, sources/raw/communication/]` | `[]` or host-owned subdirectories |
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

Paths are relative to `<wiki_root_prefix>`.

| Folder | `type:` | `status:` | Notes |
|---|---|---|---|
| `inbox/` | none | none | Unclassified drops; zero frontmatter |
| `sources/raw/documents/`, `articles/`, `papers/` | `document`, `transcript` | `raw`, `incomplete` | Immutable; `YYYY-MM-DD <Title>.md`; scalar `source:`, optional `sha256:` |
| `sources/derived/` | `extract`, `research`, `analysis` | `current`, `superseded` | Secondary evidence; `as_of:`; optional `superseded_by:` |
| `knowledge/facts/` | `fact` | `draft`, `reviewed`, `stale`, `disputed`, `superseded` | `as_of:`, `reviewed_on:`, `superseded_by:`, optional integer `open_contradictions:` |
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
- Zero `- [ ]` checkboxes in `sources/`, `knowledge/`, and root hubs.

## Hard Rules

Numbering follows the `knowledge-project` baseline. Rules 7, 8, and 10 belong to the host workflow skills (`dossier-project`, `product-project`).

**Hard Rule 1 — Two-gate promotion.** Candidates enter `knowledge/facts/` at Gate A as `status: draft`. Gate B (Tier-2 grounding, horizontal links, explicit user approval) sets `status: reviewed` and `reviewed_on: YYYY-MM-DD`. `reviewed` certifies source faithfulness, not that the real-world topic is closed. Exception: a pure additive citation confirmation (`## Citations` entry plus `as_of:` bump) or a non-substantive see-also link under `## Related` keeps `reviewed` and `reviewed_on:`. The host decides when a candidate is offered; this skill applies the blocker filter in `references/ingest-and-compile.md`.

**Hard Rule 2 — In-place updates versus conflicts.** Cut facts by topic, concept, rule, or component, never as 1:1 source summaries. Same-source temporal updates are edited in place and reset `status: draft`; there is no inline claim ledger. Never silently overwrite a `reviewed` fact on a simultaneous multi-source contradiction: set `status: disputed` (or add a `### CTR-xx` block for a scoped conflict) and surface it to the user.

**Hard Rule 3 — Citations.** List sources in body `## Citations` as `[[Wikilinks]]` or `[Title](url)`. Large or multi-section raw sources need a section, page, timestamp, or short verbatim quote anchor.

**Hard Rule 4 — Primary evidence.** Trace critical facts, figures, dates, and legal citations to `sources/raw/` or the primary text; `sources/derived/` is secondary. Recompute numeric claims programmatically. Run Tier-2 grounding before `draft → reviewed`. Never apply an exhaustion rule: `null` stays `null`, never `false`.

**Hard Rule 5 — Raw originals stay put.** Never edit a `sources/raw/` note after ingest, and never move one to make room for other notes. Never add processing flags to raw frontmatter; find unprocessed sources through incoming links. Render form checkboxes as `☐`/`☑`/`☒` glyphs, never as Markdown task syntax.

**Hard Rule 6 — Master data belong to the user.** Cite `knowledge/masterdata/` by `[[Wikilink]]`; never copy lookup values into prose. Create or change a value only on explicit user instruction. Keep zero `status:` and zero checkboxes in masterdata.

**Hard Rule 9 — Migration preserves epistemic state (generic part).** A structural migration is a schema or path change, not a new review or approval. Preserve documented approval dates and artifact maturity. Never infer `reviewed` or `final` from age, from a closed host case, or from migration approval. Record uncertain mappings for user review instead of inventing history. Rollout tracking and label rules belong to the host workflow skills.

**Hard Rule 11 — Archive isolation.** Exclude `archive/` from normal search and SQL (`exclude_paths: ["<wiki_root_prefix>archive/"]`). Zero active notes may link into `archive/`. Every archived note carries the `archived` tag. Read `archive/` only on explicit request.

## Host-Routing Hooks

These three hooks are the only exchange points between `project-wiki` and the host skill. The references call them by name.

1. **Inbox delegation hook.** This skill triages `inbox/` items whose target is a wiki note: `sources/raw/{documents,articles,papers}/`, `knowledge/{facts,masterdata}/`, or root `Bookmarks <X>.md`. Items for host-owned areas (`sources/raw/communication/`, `cases/`, `dossiers/`, `backlog/`, or any `exclude_subpaths` entry) pass unchanged to the host routing rules. Unsure items stay in `inbox/`.
2. **Reverse fan-out hook (wiki → host).** On any update or supersession of a `knowledge/facts/` or `sources/` note: query `get_links(path, direction="incoming")`; drop every path under `<wiki_root_prefix>archive/`; update the remaining dependent `knowledge/` links here; hand every remaining incoming path under an `exclude_subpaths` entry to the host as a fan-out list.
3. **External supersession hook (host → wiki).** When a host detects a `superseded`, `rejected`, or `deprecated` external decision or source (for example a host-owned decision record), it queries `get_links(<decision_path>, direction="incoming")`, keeps only paths under `<wiki_root_prefix>knowledge/facts/`, and passes them here. This skill sets each to `status: stale`, or `disputed` when another source conflicts, and leaves the body unchanged until a human re-reviews it.

## Workflows

| Task | Reference |
|---|---|
| Triage `inbox/`, ingest `sources/raw/`, derive `sources/derived/`, Gate A/B promotion, 4-way delta-compile | `references/ingest-and-compile.md` |
| Classify and edit `knowledge/masterdata/` | `references/masterdata.md` |
| Transition phase, archive retired notes, reverse fan-out procedure | `references/archive-and-revise.md` |
| Grounding (`mode: grounding`), Core Wiki Lint (Checks 1–13), retrieval playbook | `references/verify-and-lint.md` |

Templates live in `assets/`. Read the matching template before creating a note.

Template placeholders: `{{entry_hub}}`, `{{wiki_root_prefix}}` (only in `template-knowledge.base`), `{{parent_index}}`, `{{Project}}`, `{{x}}` (project slug in tags), `{{YYYY-MM-DD}}`.

## Validation

- Run Core Wiki Lint (`references/verify-and-lint.md`) with the rendered predicates. Report each check as passed, failed, not run, or not applicable, with its exact scope.
- The host's workflow lint covers case, dossier, backlog, and communication checks. Run it as well; neither replaces the other.
- Lint proves schema and link integrity only. It does not prove grounding or human approval.

## Pitfalls

- An unquoted `: ` in a frontmatter scalar makes TurboVault drop the whole frontmatter silently. Quote every such scalar.
- Use flat single-table SQL with `COALESCE(...)`. Nested `NOT IN (SELECT …)` subqueries and bare `OR <optional_col> > 0` predicates time out or collapse under GlueSQL.
- A `case_id:`, `dossier_id:`, or `scope:` in a wiki note fails Checks 3 and 6. Those identifiers belong to host folders.
- With an empty `wiki_root_prefix` the scope covers the whole vault. List `wiki/` and every non-wiki area in `exclude_subpaths`.
- Do not write phone numbers, e-mail addresses, or URLs as `[[…]]`; they become broken link targets. Use plain text or `[text](url)`.
- Do not archive a raw file that an active derived or fact note still cites.
- Ranking scores are not proof. Verify the claim in the cited note or the primary original.
- Wiki rules never edit host-owned notes (cases, dossiers, backlog). Use the hooks.

## Verification

- `Project AGENTS.md` declares `wiki_root`, `entry_hub`, and `exclude_subpaths`, and lists both the host skill and `project-wiki` under `Mandatory skills`.
- Core Wiki Lint ran with the rendered predicates; every failing row is listed.
- `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Review Queue")` evaluates cleanly and matches the open-queue query.
- `graph_report(kind="broken_links")` shows no broken links in wiki-scope notes.
