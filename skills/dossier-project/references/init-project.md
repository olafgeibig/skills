# Setting Up a Dossier-Project

Ends with a manual, a router, a task hub, a chronology, and vault index entries — and **no empty class folders**.

## When to Load

- The user asks to set up a new `dossier-project` for a real-world subject
- An existing project is adopted onto this kind — see `references/migrate-existing-project.md`

## Preconditions

- This reference assumes `Projektform: vault` and `Containertyp: vault`. Resolve any separate workdir and its manual with `hermes-projects`.
- The vault is registered in TurboVault and its `AGENTS.md` is read.
- `projects/INDEX.md` and the thematic area's sub-index are checked — the new project needs reciprocal index entries.

## Steps

1. **Create the directory** `projects/<x>/`. Pick a short uppercase `case_prefix` (2–6 letters/digits, e.g. `ERBDI`, `WHV`) unique across the vault's projects.
2. **Write the manual** from `assets/project-AGENTS.md`. Declare `Projektform: vault`, `Containertyp: vault`, `Projekttyp: dossier-project`, `case_prefix: <PREFIX>`, language, and required skills.
3. **Create the router** `+<X>.md` from `assets/template-moc.md` (`type: moc`). Link the manual, hubs, and dossiers (as they appear).
4. **Create the task hub** `Aufgaben <X>.md` from `assets/template-task-hub.md` (`type: utility`). Set the anchored `cases/` regex filter (`path regex matches /^projects\/<x>\/cases\//`). The router links the hub, never duplicates the query.
5. **Create the chronology** `Chronologie <X>.md` (`type: utility`). Hand-written milestones, newest first; do not pre-fill with a setup line.
6. **Index both ways:** add an entry with a routing abstract to `projects/INDEX.md` and a reciprocal pointer from the thematic area.
7. **Stop.** Do **not** pre-create `knowledge/`, `dossiers/`, `cases/`, `activities/`, `artifacts/`, or `archive/`. Each folder appears with its first note (and `knowledge/kb/KB Log <X>.md` appears with the first `fact` note).

## Verification

- `python3 scripts/check.py --report projects/<x>` passes cleanly.
- `python3 scripts/check.py --audit projects/<x>`: confirms task hub scope and `case_prefix:` in `AGENTS.md`.
- `projects/INDEX.md` names the project and the area points back.
- The manual links only files that already exist.
