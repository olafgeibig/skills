---
name: dossier-project
description: "Use when running a dossier-project on dossiers and cases."
version: "4.10.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  hermes:
    category: personal
    tags:
      - projects
      - knowledge-work
      - dossier
      - cases
      - backlog
    related_skills:
      - hermes-projects
      - project-wiki
      - project-ledger
      - backlog-use
      - vault-ops
      - turbovault-use
---

# Dossier Project

Projekttyp `dossier-project`, Containertyp `standalone` (`Projektform: vault`, own Git vault) or `embedded` (`Projektform: hybrid`, subdirectory vault inside a Git workdir): a Git-backed vault project for real-world affairs administered over years (care, health, contracts, estates, an authority file, a house). Git is required (the standalone vault or enclosing workdir must be a Git repository). It composes `project-wiki` for the epistemic core (`inbox/`, `sources/`, `knowledge/`) and owns the workflow layer: N:M **Dossiers** (`dossiers/`), **Cases** (`cases/`, `cases/activities/`, `cases/artifacts/`), correspondence and counterparty document review (`sources/communication/` link-on-ingest via `project-wiki`), and the vault-hosted **Backlog** (`backlog/`, one milestone per Case).

Project setup and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. Always read the project's `AGENTS.md` on entry: `case_prefix`, language, the `project-wiki` bindings, opt-in modules, and original storage per machine.

## When to Use

- Set up a dossier-project, adopt a `flat` project, assess a migration, or onboard Knowledge via `grill-me`
- Maintain dossiers, or open, log, promote mid-case, block, close, or reopen a case (`<CASE-ID>`)
- File `.eml` or letter correspondence, draft letters, or review a counterparty document
- Open, update, or close backlog work for a case, or browse via `Tasks <X>.base` (opt-in `Tasks <X>.md` digest for non-Obsidian viewers)
- Run the Dossier Workflow Lint; Core Wiki Lint and grounding belong to `project-wiki`
- Work in a legacy `v3.0.x` project (see the Legacy v3.0.x Guard)

Not for software delivery (`product-project`), standalone deliverables (`authoring-project`), or multi-domain wikis (`vault-wiki`).

## Companion Skill: project-wiki

`project-wiki` is required under `Mandatory skills`. It owns `inbox/` wiki targets, `sources/` (immutable raw schema, zero `case_id:`, and `Sources <X>.base`), `knowledge/` (and `Knowledge <X>.base`), archive isolation, grounding and review gating, retrieval trust grading, and Core Wiki Lint. This skill never applies its own rules to those folders.

For `standalone` vaults, `project-wiki` bindings use implicit defaults (`wiki_root: .`, `entry_hub: INDEX` / `INDEX.md`, positive-list Core Wiki Lint scope without `exclude_subpaths`). Declare `wiki_root` or `entry_hub` in `AGENTS.md` only as overrides (`embedded` vaults or legacy `+<X>.md` hubs).

Inbox drops follow `project-wiki`'s 3-layer **Triage → Sinks** contract: Layer-1 wiki targets are routed by `project-wiki`, Layer-2 workflow sinks (`cases/`, `dossiers/`, `backlog/`) by this skill, and Layer-3 **Custom Sinks** per `Project AGENTS.md`; for money records the custom sink is `project-ledger` (a voucher references its `sources/documents/` note after Layer-1 triage; bank exports live under `archive/<project>/ledger/`).

## Optional Companion: project-ledger

`project-ledger` is the optional companion for monetary records — accounts, bank statements, transactions, vouchers, and matches — kept outside the epistemic wiki in `ledger/journal.jsonl` (committed) with a derived, gitignored `ledger/ledger.db`. Bind it in the project `AGENTS.md` with config only (archive project key/path, path deviations); its generic conventions, CLI, and invariants live in the `project-ledger` skill (interpreter resolved by its launcher, optional `LEDGER_PYTHON` override). When active, list `project-ledger` under `Mandatory skills` with its version.

## Directory Structure

Use the vault root for `standalone` and `embedded`; `projects/<x>/` is a legacy shared-vault layout, not a prerequisite.

```text
<vault_root>/
├── INDEX.md                # type: moc — entry hub (## Views links .base files; Dossiers, Knowledge, Cases; legacy +<X>.md supported)
├── AGENTS.md               # project manual (Projekttyp, bindings, Mandatory skills)
├── Tasks <X>.base          # live Obsidian Base over backlog/tasks/ (Priority / Due Soon, All Open, Done)
├── Cases <X>.base          # live Obsidian Base over cases/ (Active Cases, All Cases, Artifacts, Activities)
├── Sources <X>.base        # project-wiki — raw source views
├── Knowledge <X>.base      # project-wiki — knowledge & review views
├── Chronology <X>.md       # type: utility — project milestones (DE: Chronologie <X>.md)
├── inbox/                  # unclassified drops (3-layer Triage -> Sinks)
├── sources/                # project-wiki (immutable raw notes, zero case_id)
├── knowledge/              # project-wiki (facts, claims, masterdata)
├── dossiers/               # N:M subject hubs (<Title>.md; no case_id; zero checkboxes)
├── cases/                  # case hubs (<CASE-ID> <Title>.md, type: case)
│   ├── activities/         # <CASE-ID> <Type> <Title>.md (Analysis | Research | Extract | Digest | Note)
│   └── artifacts/          # <CASE-ID> <Title>.md (deliverables; draft-free filenames)
├── backlog/                # Backlog.md, CLI-owned (prefix <CASE_PREFIX>T): tasks, milestones, docs, decisions
└── archive/                # project-wiki isolation; closed or rejected cases never go here
```

## Folders, Types, and Status

All managed notes carry `description`, `type`, `updated`, and `tags:` (project-defined semantic tag schema per `AGENTS.md`; standalone and embedded vaults do **not** add mandatory `project/<x>` tags or universal `topics: ["[[+<X>]]"]`). Legacy shared-vault projects (`Containertyp: vault`) retain `tags: [project/<x>]` and `topics:`. Apply `project-wiki`'s Progressive Disclosure `description:` rule at note creation: write one concise, self-contained sentence capturing subject, scope, or outcome without repeating `type:`, `case_id:`, or folder prefixes (no `"Case <ID> — "`, `"Case activity <ID> — "`, `"Artefakt zu <ID> — "`, `"Dossier zu "`). Quote every YAML scalar containing `: `. Keys and enum values stay English; titles and prose follow `AGENTS.md`. Provenance lives in body `## Citations` / `## Quellen`, never in frontmatter `sources:`.

| Folder | `type:` | `status:` | Identity and links |
|---|---|---|---|
| `dossiers/` | `dossier` | `active`, `archived` | No `case_id`, no `dossier_id`; linked directly from `+<X>.md`; stays here while closed cases link it |
| `cases/` (root) | `case` | `draft`, `open`, `active`, `blocked`, `closed`, `rejected` | Scalar `case_id`; `dossiers:` lists ≥1 dossier |
| `cases/activities/` | `analysis`, `research`, `extract`, `digest`, `note` | `current`, `superseded` | `<CASE-ID> <Type> <Title>.md` (Title Case: `Analysis`, `Research`, `Extract`, `Digest`, `Note`); scalar `case_id`; body `Case: [[<CASE-ID> <Case Title>]]` |
| `cases/artifacts/` | `artifact` | `draft`, `reviewed`, `final`, `superseded` | `<CASE-ID> <Title>.md`; scalar `case_id`; `dossiers:` mirrors parent Case's dossiers (optional); `reviewed_on:` when reviewed |

- `case_id:` is the only identifier of a case. `dossier_id:` never exists. `case_id:` is absent in `dossiers/` and `sources/` (including `sources/communication/`).
- Case ↔ Dossier is N:M: `dossiers:` on the case ↔ `## Cases` / `## Fälle` on the dossier.
- Never embed `Draft`, `Entwurf`, `WIP`, or `Final` in `cases/artifacts/` filenames.
- Templates live in `assets/`: `template-dossier`, `template-case` (with per-Case `this.file` embedded Base), `template-activity`, `template-artifact`, `template-utility`, `template-tasks.base`, `template-cases.base`. `scripts/render_tasks_digest.py` is deprecated / opt-in only for non-Obsidian Git-only viewers (`Tasks <X>.base` is the default). Communication notes are ingested into `sources/communication/` through `project-wiki`, with immediate Case link-on-ingest.

## Hard Rules

Rules 1–6 and 11 (calibrated review gate, topic-first current state, citations, primary evidence, raw immutability, masterdata, archive isolation) belong to `project-wiki` and apply unchanged. Rules 7–10 belong to this skill.

7. **Concise completion replies & slim case hubs:** Keep `cases/<CASE-ID> <Title>.md` a 2–4 sentence aggregation hub; deep detail goes to `cases/activities/` or `cases/artifacts/`. A completion reply links the case and the requested artifact, states their lifecycle and review status and the next decision, and leaves file inventories, architecture detail, and check-by-check output in the notes unless requested. Separate structural checks actually performed from grounding and from human approval. Creating a draft neither approves its recommendations nor authorizes implementation.

8. **Backlog write-ownership & Case milestones:** All active writes in `<wiki_root_prefix>backlog/` go through the `backlog` CLI only. TurboVault `write_note`, `edit_note`, `update_frontmatter`, and `move_note` never target backlog files. Passive wikilink updates from moving a vault note are safe. Every open or active case has one milestone titled `<CASE-ID> <Title>` (auto-assigned `m-N`; never hand-edit `id:`), archived on close. Substantive tasks link through `-m "<CASE-ID> <Title>"`, `--doc`, and `[[<CASE-ID> <Title>]]`, and labels never repeat the case ID. `--type chore` (technical vault/migration housekeeping without Case or milestone — unified with `product-project`, retiring `-l maintenance`, while normal Case tasks stay untyped) and `-l fact-review` (one bundled unmilestoned ticket for `project-wiki` Review-Escalation Hook items) are the only standalone unmilestoned escape hatches. Zero `- [ ]` checkboxes exist outside `backlog/`. Details: `references/backlog.md`.

9. **Migration preserves epistemic state; rollout tracked separately:** Before restructuring, verify the Git repository and baseline commit; obtain authorization for any missing commit separately from approval of the migration mapping. Treat `standalone` versus `embedded` as vault placement, not a reason to move an already embedded vault. Reconcile every inventoried source path to an explicit keep, move, split, or removal decision before requesting mapping approval; preserve originals and source-date precision rather than inventing filename dates. A structural migration changes schema and paths, not review or acceptance. Preserve documented approval dates and artifact maturity. Never infer `reviewed` or `final` from age, a closed parent case, or migration approval; record uncertain mappings for user review. Before closing a skill-design case, separate verified skill delivery from outstanding live-project migrations: retain rollout tasks, name the target baseline, and link successor work. A released skill does not prove adoption. Treat both manuals of an embedded vault as migration acceptance criteria: if a required `AGENTS.md` update remains unapplied, report the migration as partial, not complete. Classify residual link failures only after inspecting the full result set and comparing it with the baseline; a passing aggregate validator or a first page of image links does not prove note-link integrity. Choose labels by actual action constraints: leave ordinary desk work unlabelled and register only applicable workflow labels and project contexts. Per-note mapping: `references/init-project.md` §4.

10. **Closed cases & archived dossiers stay link-safe:** Never archive `closed` or `rejected` cases (and `project-wiki` Hard Rule 5 forbids archiving any `sources/` note, including `sources/communication/`). Keep `status: archived` dossiers in `dossiers/` while closed cases link them; move one to `archive/` only at zero inbound links (`get_links(path, direction="incoming")`).

## Legacy v3.0.x Guard (normative)

Applies to any project whose `AGENTS.md` declares `dossier-project (v3.0.0)` (or another `v3.0.x`) **without** `project-wiki` under `Mandatory skills` (do not trigger this guard merely because a modern `v4.9.0+` `AGENTS.md` omits `backlog: enabled`). For such a legacy project, until an approved migration to the current standalone/embedded + `project-wiki` baseline runs:

1. Load `project-wiki` implicitly for `sources/` and `knowledge/`, using the default bindings in `references/init-project.md` §1 (keeping `sources/raw/communication/` inside the implicit `exclude_subpaths`).
2. Leave in-vault `- [ ]` tasks inside `cases/`, the `Aufgaben <X>.md` task hub (`template-task-hub` behaviour), and legacy `sources/raw/` / `sources/derived/` notes untouched. Report them as known legacy exceptions in Host and Core Wiki Lint, not as failures.
3. Do **not** initialize `backlog/`, rewrite `AGENTS.md`, or render a digest over the legacy task hub.
4. Dossier and case work otherwise follows this skill.

## Workflows

| Task | Reference |
|---|---|
| Set up, adopt, legacy guard, migrations, `grill-me` onboarding | `references/init-project.md` |
| Maintain dossiers and cases, log activities, `Promote to KB`, close or reopen | `references/case-and-dossier-workflow.md` |
| Initialize and operate `backlog/`, milestones, labels, `backlog/decisions/`, `Tasks <X>.base` (opt-in digest) | `references/backlog.md` |
| Draft letters, verify authority channels, Case link-on-ingest & thread distillation (generic `.eml` ingest belongs to `project-wiki`) | `references/correspondence.md` |
| Review a counterparty document and produce a clarification list | `references/document-review.md` |
| Dossier Workflow Lint, Check 2b, constraint checks | `references/verify-and-lint.md` |
| Triage → Sinks, ingest `sources/`, masterdata, archive, Core Wiki Lint, grounding, retrieval trust | `project-wiki` (its ingest, masterdata, archive, and verify-and-lint files) |

## Readiness Triggers & Case Close

- **Workflow → Wiki readiness triggers:** (1) a mid-case `Promote to KB` on a grounded `cases/activities/` synthesis or `reviewed` artifact (raw ungrounded working fragments stay out of the wiki); (2) an immediate `Activity → KB State-Delta` when an empirical `cases/activities/` observation meeting `project-wiki`'s admissibility criteria resolves a gap, supersedes an estimate, or contradicts current knowledge; (3) Case Close, where each `current` activity, each `decided` decision in `backlog/decisions/`, and each thread with durable facts gets an explicit readiness audit before handoff to `project-wiki`.
- **Dossier readiness rule:** Once triggered, hand candidates and their citations to `project-wiki` (its blocker filter, provisional-update rules, grounding, and human review gate apply).
- **Case Close:** Run the six-step checklist in `references/case-and-dossier-workflow.md` §6. Keep every file in place.
- **Correspondence:** Routine two-line mails stay in the mailbox and earn one `## Log` bullet. Threads with deadlines, delivery or legal proof, commitments, key attachments, or durable facts are ingested into `sources/communication/` via `project-wiki` and linked immediately from the Case `## Log` or `cases/activities/` (`references/correspondence.md`).

## Validation (TurboVault First)

- Run the Dossier Workflow Lint from `references/verify-and-lint.md` (W1–W9), and `project-wiki`'s Core Wiki Lint for `sources/` and `knowledge/`.
- Every active-note `query_frontmatter_sql` query is flat single-table SQL with `COALESCE`, scoped to exclude `archive/` and `backlog/` (Check 2b is the exception).
- Checkbox sweeps count only after filtering out `backlog/`.

## Pitfalls

- An unquoted `: ` in a YAML scalar makes TurboVault drop the whole frontmatter block.
- Do not write nested `NOT IN (SELECT …)` GlueSQL subqueries or bare `OR <optional_col> > 0`.
- Do not add `dossier_id:`, `scope:`, frontmatter `sources:` arrays, or checkboxes outside `backlog/`.
- Do not archive closed or rejected cases, or any `sources/` note.
- Do not file agent-authored letters as raw sources. They are deliverables in `cases/artifacts/`. Only received mail, pasted originals, and proof of dispatch belong in `sources/communication/`.
- Do not write Goal & Acceptance Criteria as `- [ ]`. Use numbered lists.
- Do not write to `backlog/` through TurboVault.

## Verification

- `AGENTS.md` read: `Projekttyp: dossier-project`, `Containertyp: standalone | embedded`, Git repository verified, the `project-wiki` bindings (without `sources/communication/` in `exclude_subpaths`), `case_prefix`, language, and opt-ins.
- `dossiers/` and `sources/` (including `sources/communication/`) carry zero `case_id:`. Zero `dossier_id:` anywhere. Every active `sources/communication/` note has ≥1 active incoming link from `cases/` or `+<X>.md` (`W4`).
- Dossier Workflow Lint passes, or each failure is named with its scope. Legacy exceptions are listed separately.
- `query_base` evaluates `Tasks <X>.base` and `Cases <X>.base` cleanly.
- Script tests pass (when opt-in digest script touched): `python3 scripts/test_render_tasks_digest.py` (and `project-wiki`'s `test_eml_to_md.py` when `.eml` ingest is touched).
