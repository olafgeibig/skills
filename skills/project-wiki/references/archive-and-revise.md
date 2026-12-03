# Archive and Revise (`archive/`)

Use this reference when superseding notes, archiving retired wiki notes, running the reverse fan-out procedure, or verifying archive isolation. Hook definitions live in `SKILL.md` (Host-Routing Hooks); this file holds the operating procedure.

## 1. Transition Phase vs. Archival Trigger

| Situation | Action |
|---|---|
| Replacement still in progress (new synthesis, fact, or derived note not yet final) | **Keep in the active folder** with `status: superseded`, `superseded_by: "[[...]]"`, and `> [!warning] Superseded by [[...]]` directly under H1 |
| Replacement is active or approved, or a draft or analysis is retired | **Move to `<wiki_root_prefix>archive/`** with TurboVault `move_note`, and add tag `archived` |
| `sources/raw/` original | **Never archive.** Raw originals stay in place for good, even when no active note cites them |
| Host-owned note (case, dossier, backlog item) | Not this skill's decision. The host decides its own retirement |

## 2. Hard Isolation Rules

1. **Search and SQL exclusion:** pass `exclude_paths: ["<wiki_root_prefix>archive/"]` in every normal TurboVault `search`, and include the archive line of the scope predicate in every active-note SQL query. Read `archive/` only on explicit user request.
2. **Zero incoming links from active notes:** before moving a note to `archive/`, run `get_links(path, direction="incoming")`.
   - Repoint active working notes (entry hub, facts, derived notes) to the active successor, or remove the link if the note is retired.
   - Host-owned notes that link to the retired note go through the reverse fan-out procedure (Section 3).
   - Outgoing `superseded_by:` from an archived note to its successor is allowed, for traceability.
   - Host logs and chronologies may mention an archived note in **plain text** (no wikilink).
3. **Tagging:** every note inside `archive/` carries the `archived` tag.

## 3. Reverse Fan-Out Procedure

Run this whenever a `knowledge/facts/` or `sources/` note is updated or superseded. It implements the reverse fan-out hook in `SKILL.md`.

1. Query incoming links: `get_links(path, direction="incoming")`.
2. In context, drop every source path that starts with `<wiki_root_prefix>archive/`.
3. Update the remaining dependent `knowledge/` notes here: links, `description:`, summaries, and `## Citations`. If the substance changes, reset `status: draft` and clear `reviewed_on:` (Hard Rule 1).
4. Sources that start with any `<wiki_root_prefix><subpath>` entry of `exclude_subpaths` are host-owned. Do not edit them. Return them to the host as a fan-out list (path plus the reason the value changed).
5. Verify with a residual sweep for the old value. Only deliberate historical mentions may remain.

## 4. Verification After Archiving

1. Run `get_links(archived_path, direction="incoming")` and confirm zero incoming links from outside `<wiki_root_prefix>archive/`.
2. Run Check 10 (archive tag and isolation) and Check 12 (`graph_report(kind="broken_links")`) from `references/verify-and-lint.md`, and confirm zero new broken links.
3. Record major retirements in plain text (no wikilink) in the host's chronology or, when opted in, in `KB Log <X>.md`.
