# Adopt or Migrate a Project

Use when adopting a `flat` project onto `dossier-project` `1.0`, or migrating an existing `dossier-project` `0.x` project onto the `1.0` layout (`knowledge/`, `activities/`, scalar `case_id`, streamlined dossiers and cases). Adoption or migration is always an approved change to both the manual and the notes — never a silent side effect of setup.

## Steps

1. **Inventory without writing.**
   - Read the vault `AGENTS.md`, the project `AGENTS.md`, and `conventions.md`.
   - Inventory all notes, open task IDs, and inbound links from **outside** the project.
   - Build the inventory with the skill's own parser — `sys.path.insert(0, "<skill>/scripts"); import check; check.load_notes(<project>)` — instead of hand-rolled YAML parsing: `check.py`'s frontmatter reader already tolerates this vault's quirks (column-0 block lists, quoted scalars, inline comments), so the inventory agrees with what `--report` later enforces.
   - Capture the vault-wide broken-link baseline via all pages of TurboVault `graph_report(kind="broken_links")` as concrete `(source_file, target)` pairs (counts alone miss a new break that replaces an old one).
2. **Propose the target cut and mapping.**
   - Choose `case_prefix` (for `AGENTS.md`, e.g. `ERBDI`), assign `dossier_id` (`<PREFIX>-D01`, …) to every dossier, and assign flat sequential `case_id`s (`<PREFIX>-001`, …) to every case.
   - Classify each source note into its exact `1.0` home:
     - baseline documents without a case → `knowledge/raw/YYYY-MM-DD <Title>.md` (`status: raw`, no `case_id`)
     - extracts, research, timeless analyses → `knowledge/distilled/` (`as_of:`, evidence in `Quellen:` footer)
     - atomic verified facts (including legal/property details extracted from bloated `## Stand` prose) → `knowledge/kb/` (`type: fact`, `status: draft` until user approves, `Quellen:` footer) + `knowledge/kb/KB Log <X>.md`
     - master data → `knowledge/masterdata/` (`class: contact | asset | schedule`)
     - dossiers → `dossiers/<Title>.md` (`dossier_id:`, `status: active`, intro + `## Fälle` / `## Grundlagenwissen` / `## Dokumente`, no `## Stand`/`## Aufgaben`)
     - cases → `cases/<CASE-ID> <Title>.md` (`case_id:`, `dossier_id:`, `status: open|active|blocked|closed`, 6-section anatomy, tasks newest-first, criteria numbered)
     - case raw documents/emails/appraisals → `activities/raw/YYYY-MM-DD <Title>.md` (`case_id:`, no `<CASE-ID>` filename prefix)
     - substantive case notes/extracts/research/analyses → `activities/<CASE-ID> YYYY-MM-DD <Title>.md` (`type: note|extract|research|analysis`, `case_id:`)
     - work products / letter drafts → `artifacts/<CASE-ID> <Title>.md` (export-ready body, `case_id:`, `status: draft|final`)
   - Map every open task ID to exactly one case (preserving its stable ID).
   - Check vault-wide case-insensitive basename collisions before proposing moves/renames.
   - Present the proposal as a concrete mapping grid (old name → new name, `case_id`, `status`, folder) rather than prose — the user signs off on the visible target shape before anything moves. Keep every filename the `1.0` model already accepts (dated `raw` names stay; identity lives in `case_id:`, not the filename) and rename only where `1.0` demands a prefix: each rename breaks every wikilink to that stem.
3. **Wait for user approval before writing.**
   - Apply moves and edits through TurboVault (`move_note`, `edit_note`, `write_note`). Never invent missing provenance (`source:` / `sha256:`).
   - Update `AGENTS.md` (`case_prefix:`), `conventions.md`, `+<X>.md`, dossiers' `## Fälle`, and cases' `## Log` / `## Ergebnisse`.
   - Repair inbound links from inside **and outside** the project (note: `move_note(update_backlinks: true)` updates bare wikilinks, not heading anchors — repair HeadingRefs and run a raw-text sweep for old basenames/paths).
4. **Verify after migration.**
   - Run `python3 scripts/check.py --report <project>` (expect exit `0`) and review `check.py --audit <project>`.
   - Compare open task IDs and vault-wide `graph_report(kind="broken_links")` `(source_file, target)` pairs against baseline; resolve every newly introduced break.
   - Report what moved, what new KB facts were drafted for review, what was retired, and what remains open.
5. **Inspection round before the migration counts as done.** Approval of the mapping grid approves the plan, not the result — hand the migrated project to the user for inspection in the vault and expect rework from what he sees (structure decisions get made from the visible artifact, not from the plan). Until that round has happened, report the state as interim, awaiting inspection.
