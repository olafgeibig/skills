# Editing, Frontmatter, Templates, and Structural Mutations

Covers every mutating note operation in TurboVault 4.x: localized edits, full writes, frontmatter/tags, templates, moves, deletes, and batches. For read/query tools see `references/search-and-graph.md`; for audit, rollback, and destructive confirmation gates see `references/audit-and-drift.md`.

## Partial reads and hash preconditions

- `read_note` accepts either one line selector (`head_lines` or `tail_lines`) or combinable section selectors (`heading_level`, `heading_equals`, `last_sections`). `heading_equals` is case-sensitive.
- Partial reads return **no `hash`**. To obtain `expected_hash` for an existing note, use a full `read_note`, `edit_note(dry_run: true)` (which returns `old_hash`, `new_hash`, `blocks_applied`, and `diff_preview` without writing), `get_notes_info(include_hash: true)`, or the `hash` returned by the last write to that note.
- Pass `expected_hash` on every overwrite, edit, frontmatter update, move, or delete of an existing note so concurrent changes are never clobbered. On `write_note`, `expected_hash: "absent"` enforces create-only; never pass `"blind"` without explicit user authorization. `write_note`, `edit_note`, `update_frontmatter`, and `manage_tags` return the new `hash`, so a sequence of guarded writes needs no re-read between steps.
- **On the first `expected_hash` mismatch, reconcile before retrying:** re-read the note via `read_note` and compare your prior read, the current disk content, and your intended edit. Only proceed with the fresh hash if the content is unchanged or after re-deriving a conflict-free edit against the new version — blindly swapping in the fresh hash and replaying an overwrite or stale edit destroys the concurrent change that triggered the guard.

## Localized edits (`edit_note`)

`edit_note` applies one or more SEARCH/REPLACE blocks:

```text
<<<<<<< SEARCH
exact existing lines with enough surrounding context to be unique
=======
replacement lines
>>>>>>> REPLACE
```

- **Anchor on whole lines copied from a fresh `read_note`.** After an earlier write in the same session, re-read before drafting SEARCH blocks. Whitespace/indentation differences are accepted and reported as warnings, but a near-miss SEARCH is refused with a closest-text hint and changes nothing (96%-similar text refused, measured 4.2.0) — copy the lines exactly.
- **Empty SEARCH is refused.** To insert text, use `write_note` with `mode: "append"` or `"prepend"`, or put the anchor line in SEARCH and the anchor plus new text in REPLACE. `diff_preview` is a real unified diff on both dry runs and writes; a dry run needs no commit message on a vault that requires one.
- **Keep delimiters clean and verify against stray markers.** Every block needs its own `<<<<<<< SEARCH`, `=======`, and `>>>>>>> REPLACE` on dedicated lines, with no wrapper tags and no trailing text after the closing marker. If the edited text itself contains a `=======` line, use 8 or more marker characters (`<<<<<<<< SEARCH` / `========` / `>>>>>>>> REPLACE`) on all three lines. A stray `=======` inside a REPLACE half lands verbatim (e.g. `=======### Next Heading`) and silently breaks heading counts — after large multi-block edits, check for stray `^=======` lines if heading counts drop while byte size grows.
- **Multi-match refusal:** `edit_note` rejects a SEARCH block that matches more than once and asks for more context.
- **Insertions:** Anchor on the following heading and place the new section before it; read back to confirm clean blank-line spacing.
- **Multi-block vs. single-block strategy:** Put interdependent changes in one note into a single multi-block `edit_note` call; for independent section refreshes, send one block per call chaining `expected_hash` from each `new_hash` so one mismatch does not block unrelated sections.
- **Error recovery:** On a parse error, nothing applies — fix the payload and retry. On a match failure (`Could not find search text`), **do not assume the note is untouched**: re-read the full note via `read_note`, reconcile against intended content, and repair with single-block edits.
- **Fallback for fragile syntax:** When complex YAML, tables, or nested code fences make SEARCH/REPLACE brittle, read the full note and use `write_note(mode: "overwrite", expected_hash: ...)`.

## Full writes (`write_note`)

- Modes: `overwrite` (default, creates missing parent directories), `append`, and `prepend`. A path with no extension is refused; use `.md` for notes.
- `append` and `prepend` operate inside the body (preserving frontmatter first on `prepend`) and require an existing note. On a missing path they fail with a misleading `Concurrent access conflict: File does not exist` — create the note with `overwrite` first.
- Use `append`/`prepend` only when placement at the exact end or top of the body is semantically right.
- A blind overwrite (`expected_hash: "blind"`) of an existing note asks for confirmation when the client supports elicitation. The result carries the note's new `hash` for the next guarded write.
- If a write payload exceeds client call-size limits, split it at section boundaries and sequence writes with fresh `expected_hash` values instead of switching away from TurboVault.

## Frontmatter, tags, and templates

- **`update_frontmatter`:** Merges keys by default (`merge: true`); `merge: false` replaces the whole frontmatter block. Passing an empty object is a silent no-op (`success: true`) — always pass at least one key and read back. A `write_note` whose content already carries frontmatter needs no second stamp. Keys it changes are rewritten wholesale: a trailing inline comment on a changed key is dropped, while untouched keys keep their comments and scalar spelling (`version: 1.10`, `code: 007` stay as written). Never rely on `update_frontmatter` to preserve a comment on a key you are changing.
- **`manage_tags`:** Accepts `operation: "add"` or `"remove"` and a non-empty `tags` array (a leading `#` is accepted and dropped). It modifies frontmatter `tags` only, leaves inline `#tags` untouched, and returns the note's new `hash`. A tag to add cannot contain spaces or be digits only. Listing tags uses `get_notes_info(include_tags: true)`.
- **`list_templates` / `create_from_template`:** Returns TurboVault's built-in templates (`task`, `doc`, `research`, etc.) — **not** markdown template files stored inside the vault. `create_from_template` takes `fields` as a JSON object string, records the template in frontmatter, and defaults `expected_hash` to `"absent"`. For vault-local template files, read the template and write the note with `write_note`.
- Treat templates as schemas, never literal placeholders: preserve existing real descriptions, dates, and navigation links during normalization, and never bulk-stamp dummy values solely to eliminate nulls.

## Moves, renames, and structural refactors

1. Read the vault's `AGENTS.md` and inventory inbound links (`get_links`), outbound links (`get_links(direction: "outgoing")`), aliases, and heading anchors before moving.
2. **Backend defaults differ critically:**
   - **Direct backend (default):** `move_note` rewrites inbound links by default (`update_backlinks: true` since 4.2.0; on 4.0.x–4.1.0 the default was `false`) — pass it explicitly for version-independent behavior, then inspect `link_sources_updated`. Rewriting is sequential, not atomic — verify wikilinks, inline Markdown links, and any canvas/reference links explicitly.
   - **Git backend:** `move_note` rewrites inbound wikilinks, Markdown links, and canvas references atomically by default (`update_backlinks: true`).
3. `move_note` defaults `dest_expected_hash` to `"absent"`, refusing to overwrite an existing destination unless a hash or `"blind"` is supplied.
4. For attachments or binary files, use `move_file` (advanced): it rewrites links/embeds to the new path by default and refuses an occupied destination unless `dest_expected_hash` names it (measured 4.2.0). It requires `confirm_from` and `confirm_to` in addition to `from` / `to`; `update_backlinks: false` leaves links pointing at the old path.
5. **Manual / bulk patterns:**
   - *Move + content rewrite:* `read_note` old → `write_note` new (with `expected_hash: "absent"`) → `delete_note` old (`confirm_path`). Always write before delete.
   - *Re-point links after a move:* `batch_execute` with `UpdateLinks` operations (`file`, `old_target`, `new_target`, `expected_hash`). `UpdateLinks` rewrites parsed links only; the same text elsewhere in the note is left alone.
   - *Bulk moves (20+):* read old notes in parallel → write new paths in bounded batches → delete old paths in a separate pass → sweep for leftover references.
6. **Post-move sweep:** `graph_report(kind: "broken_links")` checks parsed links only, not plain-text mentions or unlinked prose. Sweep raw text for old basenames, paths, and changed `#heading` anchors, and update navigation notes / MoCs.

## Deleting notes (`delete_note`)

- Obtain explicit user authorization before deleting, regardless of client elicitation support. Always inspect `get_links` first, and prefer archiving over deletion when content retains reference value.
- `delete_note` requires `confirm_path` equal to `path`.
- **Backlink-safe by default since 4.2.0:** `delete_note` refuses while inbound backlinks exist and names the referrers; `force: true` (the same as `on_backlinks: "force"`) deletes and leaves them broken, `on_backlinks: "rewrite-stale-callout"` strikes them through. On 4.0.x–4.1.0 Direct, `force` defaulted to `true` and an omitted `force` silently deleted referenced notes and stranded inbound links (`link_sources_updated: []`) — pass `force: false` explicitly when the binary may predate 4.2.0. On Git, `force` defaults to `false`.
- **Audit / commit reference:** `delete_note` does **not** return an audit `id` in its response. On Direct, look up the recorded entry via `audit_log(path: "<path>", operation: "DELETE", limit: 5)` and report its `id`; on Git, record the commit reference. Verify absence with `read_note` or `get_notes_info`.

## Batch operations (`batch_execute`)

Supported operations: `CreateNote`, `WriteNote`, `EditNote`, `DeleteNote`, `MoveNote`, `UpdateLinks`, `UpdateFrontmatter`, `ManageTags`, `CreateFromTemplate`.

- **Transaction guarantee depends on backend and failure stage:**
  - **Direct backend:** Precondition and validation failures checked up front (such as an `expected_hash` mismatch or intra-batch path collision) reject before writing. Failures **during execution** run sequentially and fail fast, leaving earlier operations applied — including partial states inside a multi-file Direct `move_note(update_backlinks: true)`. Use Direct batches only for independent or cleanly recoverable changes, and verify every target from `records[]` (never top-level `success` alone).
  - **Git backend:** One all-or-nothing commit.
- **No intra-batch path collision:** Two operations in the same batch cannot target the same path; the batch is refused before execution. Combine frontmatter + body edits into one `WriteNote`/`EditNote`, or split into two sequential calls.
- **`WriteNote` is a full overwrite and `CreateNote` is create-only** (neither supports `append`/`prepend`). `CreateNote` refuses when the path exists — even with `force: true` in the operation — and points at `WriteNote` + `expected_hash`. `WriteNote` without `expected_hash` also only creates; replacing an existing note needs its hash or `"blind"`. Read append-only notes first and pass merged content.
- **`DeleteNote` in batches** defaults `on_backlinks` to `"refuse"`, matching standalone `delete_note` since 4.2.0; pass `"rewrite-stale-callout"` or `"force"` explicitly when needed.

## Mutation-specific verification checks

In addition to the standard post-write read-back in `SKILL.md`:

- **`edit_note` whitespace/indentation warnings:** Any `warnings` entry reporting an accepted whitespace/indentation difference requires reading the entire touched region and validating frontmatter YAML (dates, lists, links). On 4.2.0, every other near-miss is refused and applied nowhere, so there is no fuzzy-substitution splice risk; on older binaries, fuzzy (Levenshtein) matches could leave line tails or corrupt adjacent tokens.
- **Direct-backend batches:** Inspect every item in `records[]` (never top-level `success` alone) and resolve or report any partial state explicitly. The top-level `changes` list is deprecated for 5.0; read `records` instead.
