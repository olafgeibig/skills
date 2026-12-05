# Search, Metadata, Graph, and Structured Reads

Covers every read-only discovery, query, analysis, and structured-format tool in TurboVault 4.x. For the opt-in semantic plugin see `references/vector-search.md`; for mutations see `references/editing-and-mutations.md`.

## Choose the right discovery tool

| Need | Tool | Notes |
|---|---|---|
| Full-text / filtered search | `search` | BM25 (`query`, `tags`, `paths`, `frontmatter_filters`, `exclude_paths`, `related_to`). `paths` narrows to folders or exact files. Omit `query` (or pass `"*"`) for filter-only listing; default `limit` is 10. Results carry `snippet`, `line`, `heading`, and `meta.pagination.total`. |
| Single frontmatter condition | `query_metadata` | One condition (`status: "draft"`, `tags: contains("work")`, `priority > 3`, `due < 2026-12-01`); text after one condition is refused — use `query_frontmatter_sql` for `and`/`or`. |
| Multi-condition / aggregate / exact enumeration | `query_frontmatter_sql` (advanced) | GlueSQL over `files`, `tags`, `links`. Run `inspect_frontmatter` first to see exact column names and types. |
| Batch existence, frontmatter keys, tags & hashes | `get_notes_info` | Missing frontmatter keys return `null`. With `include_tags: true`, `tags` is an object `{frontmatter_tags, inline_tags, all_tags}`; `include_hash: true` returns each note's `hash` for guarded writes. |
| Lexical similarity (built-in TF-IDF) | `find_similar` | Takes either `query` (topic) or `path` (look-alike notes). Compares words as written, not meaning; separate from the opt-in `vector_search` plugin. |
| Near-duplicates / pair comparison / link ideas | `find_duplicates`, `compare_notes`, `suggest_links` (advanced) | `compare_notes` returns both content similarity and `link_strength`; a path with no note is an error, not an empty success. |
| Vault orientation & health | `get_vault_context`, `explain_vault`, `vault_health(depth)` | `get_vault_context` returns the target vault in `vault`, separate from `active_vault`; with a `.turbovault.yaml` it also returns the conventions note and immutable folders. |
| Content & Obsidian 1.9+ validation | `validate_vault` | Checks unparsable frontmatter, pre-1.9 scalar/singular `tags`/`aliases`/`cssclasses`, broken links, stale/deprecated pages, source and index coverage, orphans, and unlinked mentions. `checks` selects a subset; `by_check` counts findings; unparsable frontmatter is an error. |

- **Concise mode:** Pass `response_format: "concise"` to `search`, `explain_vault`, or `get_vault_context` during broad discovery to omit verbose fields (`preview`, `outgoing_links`, `word_count`, folder trees, tool catalogs). `search` keeps `snippet`, `line`, and `heading` in concise mode; `get_vault_context` concise omits the conventions-note text.
- **Paging:** List tools default to 50 items (10 for `search`, `find_similar`, `graph_report(kind="hubs")`) and return `meta.pagination` (`total`, `returned`, `truncated`, `next_offset`). Any vault-wide count or audit must loop on `next_offset`.
- **Retrieval is not enumeration:** Do not send `field:value` expressions to full-text `search` (`query` uses Tantivy syntax like `title:word`, not arbitrary frontmatter keys). For complete enumerations, query `files` with `query_frontmatter_sql` and reconcile against `get_vault_context` totals.

## Frontmatter SQL (`query_frontmatter_sql`)

Read-only GlueSQL over three auto-populated tables: `files` (schemaless: `path` + all frontmatter keys), `tags (path, tag)`, and `links (source, target, link_type, is_valid)`. Capped at 1,000 rows and 10 seconds per query.

```sql
SELECT path, type, status
FROM files
WHERE type = 'moc'
ORDER BY path
LIMIT 50
```

Known GlueSQL and TurboVault limits:

- **No SQLite extensions:** Do not assume `json_each()` or complex SQLite functions work. Quote frontmatter keys containing dashes or spaces in double quotes.
- **NULL breaks `LIKE` and string functions:** Optional frontmatter keys are `NULL` on notes without them, causing `Null LIKE Str(...)` to abort the query. Guard with `coalesce(col, '') LIKE '%x%'` (same for `lower()`). `WHERE col IS NOT NULL` works cleanly.
- **`LIKE` fails on list-valued columns:** `coalesce` does not coerce lists to strings. For array-valued fields, filter candidates with `search(frontmatter_filters: [{key, value}])` and inspect the notes directly, or query the unnested `tags` table for tags.
- **`CASE` alias in `ORDER BY` can be ignored:** Repeat the `CASE` expression directly in `ORDER BY` instead of sorting by its `SELECT` alias, and verify ranking order when it matters.
- **`links` includes broken links since 4.2.0:** Rows with `is_valid = FALSE` are unresolved targets; add `WHERE is_valid = TRUE` when a query needs the 4.1 resolved-only count. Use `graph_report(kind: "broken_links")` for the detailed report and a raw-text search for plain-text mentions. `files.path` is the note's real path and cannot be shadowed by a frontmatter `path` key.
- **`links.link_type` is syntactic, not field-typed:** It records `WikiLink`, `MarkdownLink`, or `HeadingRef` — never which frontmatter property held the link. Wikilinks inside list-valued frontmatter fields *do* create graph edges; to filter by frontmatter field, start from `get_links` and inspect each candidate's frontmatter.

## YAML-invalid frontmatter

An unquoted `: ` inside a YAML scalar invalidates the entire frontmatter block. Obsidian may still render it, but TurboVault treats its fields as missing (`NULL` in SQL, `null` in `get_notes_info`, while `has_frontmatter` remains `true`) and `update_frontmatter` fails with a YAML mapping error. Use `validate_vault` to locate unparsable frontmatter, fix the YAML quoting, and confirm visibility via `query_frontmatter_sql` or `get_notes_info`.

## Graph tools and link resolution

| Goal | Tool |
|---|---|
| Inbound links (notes + canvases) | `get_links(path)` (`direction` defaults to `"incoming"`) |
| Outbound resolved links | `get_links(path, direction: "outgoing")` |
| Multi-hop neighborhood | `get_related_notes(path, max_hops)` |
| Graph diagnostics | `graph_report(kind)` — `hubs`, `centrality`, `dead_ends`, `isolated_clusters`, `cycles`, `broken_links` |

- **Link resolution in 4.x:** `LinkGraph` resolves a target from the linking note's folder first, then as a vault-root path, then by bare file stem, alias, and trailing path; 4.1.0+ normalizes case/Unicode differences on macOS/Windows. `4.2.0` tries notes before attachment extensions (`[[Node.js]]` reaches `Node.js.md`), treats existing non-note files as valid targets, and fixes unclosed `[[` crossing lines. When multiple notes share a basename, prefer vault-relative path wikilinks (`[[folder/note|Alias]]`).
- **Hub flattening:** In hub-heavy vaults, `get_related_notes` with `max_hops >= 2` quickly fans out through index/MoC hubs; treat hop distance as navigation, not relevance.
- **Escaped pipes in tables:** `[[target\|alias]]` is valid OFM table escaping; do not split on raw `|` when parsing links externally.
- **Reconciliation freshness:** TurboVault reconciles external edits before derived reads when `reconcile_external_changes: true` (subject to a short debounce and mtime/size detection — tools that preserve mtime without changing size can hide edits). Do not assume `read_note` success proves graph freshness; verify with `get_links` in both directions if results disagree.

## Tasks, Canvases, Bases, Periodic Notes, and Validation

- **`query_tasks`:** Parses Markdown checkboxes across the vault, including Tasks plugin emoji (`📅`/`📆`/`🗓` due, `⏳`/`⌛` scheduled, `🛫` start, `✅` done, priority icons) and Dataview inline fields (`[due:: YYYY-MM-DD]`).
  - `status` is a **JSON array** of strings (e.g. `status: ["todo"]` — passing a bare string returns invalid-params `-32602`): valid items are `todo` (`[ ]`), `done` (`[x]`/`[X]`), `in_progress` (`[/]`), `cancelled` (`[-]`), `other` (any custom checkbox character). Only `x`/`X` count as completed. `priority` is likewise an array (`["highest", "high", "medium", "normal", "low", "lowest"]`).
  - Supports `due_before`/`due_after`, `scheduled_before`/`scheduled_after`, `tag` (anywhere on the task line), `path` (note or folder), `priority`, `text`, and paging. Nested tasks are separate tasks; prefer `query_tasks` over full-text search for task queries.
- **Canvases (`read_canvas`, `write_canvas`):** JSON Canvas 1.0. `read_canvas` returns nodes, edges, linked notes, and a `hash` (only when all nodes fit without paging) for `write_canvas(expected_hash)`.
- **Bases (`query_base`):** Evaluates an Obsidian `.base` file's filters, formulas, sort, grouping, and limit for a chosen `view`. Unsupported Bases functions are refused by name.
- **Periodic notes (`get_periodic_note`):** Finds or creates (`create: true`) `daily`, `weekly`, `monthly`, `quarterly`, or `yearly` notes using the vault's Daily Notes / Periodic Notes plugin settings.
- **`validate_vault` vs. `vault_health`:**
  - `validate_vault` accepts a single note `path` or omits `path` for the whole vault — passing a directory path fails with an I/O error. `checks` selects `frontmatter`, `content`, `links`, `stale`, `sources`, `lifecycle`, `catalog`, `orphans`, and/or `mentions`; results carry `by_check` counts. Unparsable frontmatter is an `error` and makes `passed: false`; the new lint warnings/notes do not change `passed`.
  - `vault_health` returns the same score and verdict at `quick` and `full`; `hub_notes_count` is present only at `full`. Scores changed in 4.2.0 because broken links now include missing attachments and the broken-link penalty is bounded.
  - Distinguish `passed: true` from zero warnings, and report `validate_vault` separately from `vault_health` / `graph_report(kind: "broken_links")`: zero validation errors does not prove zero broken links.
  - Triage warnings against the actual note text before editing; preserve valid Markdown (such as `[label](https://...)`) if a validator reports a false positive.
- **OKF tools (`okf_validate`, `generate_index`, `append_log_entry` — advanced):** `okf_validate` checks OKF 0.3; a document without `type` is not a concept and does not fail the bundle, while unparseable frontmatter does. `generate_index` replaces only indexes it wrote (or earlier generated shapes) and reports `hand_written` unless `replace: true`. Use these only in OKF vaults so they do not collide with other index conventions.
- **`find_stale_notes`:** Returns `modified`, `days_since_modified`, and `days_since_created`; pass `compact: true` to omit the deprecated quality-score fields (`overall_score`, `readability`, `structure`, `completeness`, `staleness`, `recommendations`), which are removed in 5.0.

## Verification after discovery

- Confirm every returned path belongs to the intended vault and scope.
- Read candidate notes before drawing conclusions from snippets or frontmatter alone.
- Report pagination truncation (`meta.pagination.truncated`) explicitly rather than implying complete coverage.
