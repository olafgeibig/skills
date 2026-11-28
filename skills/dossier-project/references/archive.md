# Archive (`archive/`)

Use when retiring obsolete knowledge notes or drafts and enforcing hard archive isolation.

## When to Load

- An analysis, KB fact, or artifact draft is obsolete and should leave active retrieval
- Checking archive isolation after a move

## What Moves to `archive/` (and What Stays)

| Situation | Action |
|---|---|
| Obsolete `knowledge/distilled/`, `knowledge/kb/` (`fact`), or retired `artifacts/` draft | **Move to `archive/`** via TurboVault `move_note` and add tag `archived`. |
| Case is `closed` | **Do NOT archive.** Closed cases stay in `cases/` (with their `activities/` and `artifacts/`) and move under `### Abgeschlossen` in their dossier's `## Fälle`. This keeps `Quellen:` links from `knowledge/` into `activities/raw/` permanently valid. |

## Hard Isolation Rules

1. **Search exclusion:** Always pass `exclude_paths: ["archive/"]` in TurboVault `search` during normal work. Only search or read `archive/` on explicit user request. `scripts/search.py` excludes `archive/` by default.
2. **Zero incoming links from active notes:** Before moving any note to `archive/`, check `get_links(path, direction="incoming")`:
   - Repoint active working notes (`+<X>.md`, `dossiers/`, `cases/`, `knowledge/`) to the active replacement — or remove the link if retired.
   - `KB Log <X>.md` and `Chronologie <X>.md` may mention archived notes in plain text (no wikilinks) so historical records stay intact without violating graph isolation.
3. **Protect KB evidence before archiving a raw file:** If an `activities/raw/` file is ever scheduled for archival while an active `knowledge/distilled/` or `knowledge/kb/` note still cites it in `Quellen:`, move that raw evidence note to `knowledge/raw/` (removing `case_id:` and updating `topics:`) instead of archiving it.
4. **Tagging:** Every note inside `archive/` must carry the `archived` tag (per `vault-ops`).

## Verification

1. Run `get_links(archived_path, direction="incoming")` — expect zero incoming links from outside `archive/`.
2. Run `python3 scripts/check.py --report <project>` — verifies `archived` tag and zero active inbound links into `archive/`.
3. Run `graph_report(kind="broken_links")` — confirm zero new broken links.
4. Log archived KB facts in `knowledge/kb/KB Log <X>.md` (plain text name, no wikilink).
