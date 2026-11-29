# Archive and Revise (`archive/`)

Use this reference when superseding notes, archiving retired drafts or obsolete knowledge notes, handling archived dossiers, or verifying hard archive isolation.

## 1. Transition Phase vs. Archival Trigger

| Situation | Action |
|---|---|
| Replacement is still in progress (new synthesis/fact/artifact not yet finalized) | **Keep in active folder** (`knowledge/distilled/`, `knowledge/kb/`, `activities/`, or `artifacts/`) with `status: superseded`, `superseded_by: "[[...]]"`, and a `> [!warning] Superseded by [[...]]` callout directly under H1. |
| Replacement is active / approved, or draft/analysis is retired | **Move superseded/retired note to `archive/`** via TurboVault `move_note` and add tag `archived`. |
| `case` is `closed` or `activities/raw/` original | **Do NOT archive.** Keep files permanently in place (`cases/`, `activities/`, `artifacts/`) and move the case under `### Closed` / `### Abgeschlossen` in each linked dossier's `## Cases` / `## Fälle`. This keeps `knowledge/kb/` `## Citations` / `## Quellen` links permanently valid. |
| `dossier` is retired (`status: archived`) | **Keep inside `dossiers/`** (move under an *Archived Dossiers* subsection in `+<X>.md`) whenever any closed case still links to it via `topics:`. Move to `archive/` (with tag `archived`) **only** when `get_links(dossier_path, direction="incoming")` returns zero links. |

## 2. Hard Isolation Rules

1. **Search and SQL exclusion:** Always pass `exclude_paths: ["archive/"]` in TurboVault `search` during normal work, **and** include `AND path NOT LIKE 'projects/<x>/archive/%'` in every active-note `query_frontmatter_sql` query. Only read or search `archive/` on explicit user request.
2. **Zero incoming links from active notes:** Before moving any note to `archive/`, inspect incoming links with `get_links(path, direction="incoming")`:
   - Repoint active working notes (`+<X>.md`, `dossiers/`, `cases/`, `knowledge/`) to the active successor — or remove the link if retired.
   - Outgoing `superseded_by:` links *from* an archived note to its active successor are allowed for human traceability.
   - `KB Log <X>.md` and `Chronology` / `Chronologie <X>.md` may mention archived notes in **plain text** (no wikilinks) so historical records stay intact without violating graph isolation.
3. **Protect KB evidence before archiving a raw file:** If an `activities/raw/` file is ever scheduled for archival while an active `knowledge/distilled/` or `knowledge/kb/` note still cites it in `## Citations` / `## Quellen`, move that raw evidence note to `knowledge/raw/` (removing `case_id:` and updating `topics: ["[[+<X>]]"]`) instead of archiving it.
4. **Tagging:** Every note inside `archive/` must carry the `archived` tag (per `vault-ops`).

## 3. Verification After Archiving

1. Run `get_links(archived_path, direction="incoming")` and confirm zero incoming links from outside `projects/<x>/archive/`.
2. Run Check 10 (`archived` tag + isolation) and Check 12 (`graph_report(kind="broken_links")`) from `references/verify-and-lint.md` and confirm zero new broken links.
3. Record the archival in plain text (no wikilink) in `KB Log <X>.md` (for facts) or `Chronology` / `Chronologie <X>.md` (for major retirements).
