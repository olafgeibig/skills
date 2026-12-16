---
name: product-project
description: "Use when running a product project on Cases and Backlog."
version: "2.12.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  hermes:
    category: personal
    tags:
      - projects
      - product
      - cases
      - backlog
      - vault
    related_skills:
      - hermes-projects
      - project-wiki
      - project-ledger
      - backlog-use
      - vault-ops
      - turbovault-use
---

# Product Project

Projekttyp `product-project`, Containertyp `standalone` (`Projektform: vault`, own Git vault) or `embedded` (`Projektform: hybrid`, subdirectory vault inside a Git workdir). Git is required in either layout (shared-vault `projects/<x>/` is legacy only). The skill owns the product workflow: Cases, artifacts (CON, EVA, SPEC, general), optional Domain hubs (`domains/`), the vault-hosted Backlog, Product readiness triggers, and the Product Workflow Lint. It composes the `project-wiki` companion for `sources/` and `knowledge/`.

Project setup and Projektform belong to `hermes-projects`; generic note mechanics belong to `vault-ops`; TurboVault calls belong to `turbovault-use`. Always read the project's `AGENTS.md` on entry: `case_prefix`, language, `wiki_root`, `entry_hub`, `exclude_subpaths`, and the `domains` flag.

## When to Use

- Initialize, adopt, or migrate a product project (`product-project v1.0.x` or `knowledge-project`), or onboard sparse Knowledge: `references/init-project.md`
- Open, shape, log, block, or close a Case (`<CASE-ID>`), or author its CON, EVA, SPEC, or general artifacts: `references/case-and-product-workflow.md`
- Shape or move tickets, Case milestones, drafts, or decisions in `backlog/`, or browse via `Tasks <X>.base` (opt-in `Tasks <X>.md` digest for non-Obsidian viewers): `references/backlog.md`; run every Backlog CLI write through `backlog-use`
- Run the Product Workflow Lint, Check 2b, or a constraint check against a Case: `references/verify-and-lint.md`
- Source, fact, masterdata, grounding, and archive questions belong to `project-wiki`; this skill delegates them.

Not for `dossier-project` work (formal letter drafting, authority channels, counterparty reviews) or standalone authoring (`authoring-project`).

## Composition with `project-wiki`

Mandatory skills in `AGENTS.md`: `hermes-projects`, `product-project`, `project-wiki`, `backlog-use`, `vault-ops`, `turbovault-use` (with adopted versions).

| Owner | Scope |
|---|---|
| `project-wiki` | `sources/` (immutable raw schema, zero `case_id:`) and `Sources <X>.base`, `knowledge/` and `Knowledge <X>.base`, 3-layer Triage → Sinks base routing, grounding, human review gate, retrieval trust grading, Core Wiki Lint, archive isolation |
| `product-project` | `cases/` (hubs, `activities/`, `artifacts/`) and `Cases <X>.base`, `backlog/` and `Tasks <X>.base` (opt-in `Tasks <X>.md`), `Chronology <X>.md`, opt-in `domains/` (Domain hubs, `type: domain`), Case link-on-ingest for `sources/communication/`, Product readiness triggers, Product Workflow Lint |

- `inbox/` drops follow `project-wiki`'s 3-layer **Triage → Sinks** contract: Layer-1 wiki targets are routed by `project-wiki`, Layer-2 workflow sinks (`cases/`, `domains/`, `backlog/`) by this skill, and Layer-3 **Custom Sinks** per `Project AGENTS.md`; for money records the custom sink is `project-ledger` (a voucher references its `sources/documents/` note after Layer-1 triage; bank exports live under `archive/<project>/ledger/`).
- **Optional companion `project-ledger`:** monetary records — accounts, bank statements, transactions, vouchers, and matches — live outside the epistemic wiki in `ledger/journal.jsonl` (committed) with a derived, gitignored `ledger/ledger.db`. Bind it in `AGENTS.md` with config only (archive project key/path, path deviations); generic conventions live in the `project-ledger` skill (interpreter resolved by its launcher, optional `LEDGER_PYTHON` override); when active, list `project-ledger` under `Mandatory skills` with its version.
- `project-wiki` uses a positive-list Core Wiki Lint scope (`sources/`, `knowledge/`, `inbox/`, `<entry_hub>.md`, `Bookmarks %.md`), so `exclude_subpaths` is retired. For `standalone` vaults, `wiki_root` defaults implicitly to `.` and `entry_hub` defaults to `INDEX` (`INDEX.md`, `vault-ops` convention; legacy `+<X>.md` remains supported via override).

## Directory Structure

Use the vault root for `standalone` and `embedded`; `projects/<x>/` is a legacy shared-vault layout, not a prerequisite.

```text
<vault_root>/
├── INDEX.md                entry hub (project-wiki entry_hub; ## Views links .base files; Domains linked directly; legacy +<X>.md supported)
├── AGENTS.md               project manual
├── Tasks <X>.base          live Obsidian Base over backlog/tasks/ (Open, Human / My Tasks, Review, Done)
├── Cases <X>.base          live Obsidian Base over cases/ (Active Cases, All Cases, Artifacts, Activities)
├── Sources <X>.base        live Obsidian Base over sources/ (project-wiki)
├── Knowledge <X>.base      knowledge & review views (project-wiki)
├── Chronology <X>.md       project milestones (DE: Chronologie <X>.md)
├── inbox/ sources/ knowledge/ archive/        project-wiki
├── backlog/                Backlog.md, CLI-owned writes, prefix <CASE_PREFIX>T
├── domains/                opt-in Domain hubs (type: domain; filtered via 1 Backlog label per Domain)
└── cases/
    ├── <CASE-ID> <Title>.md   Case hub (type: case)
    ├── activities/            <CASE-ID> <Type> <Title>.md (Analysis, Research, Extract, Digest, Note)
    └── artifacts/             CON, EVA, SPEC, general (<CASE-ID> ...)
```

`chore`, `bug`, and `task` tickets live directly in `backlog/` without a Case or milestone (standing collection Cases are retired; existing ones close as `status: closed` and stay in `cases/`).

## Case, Ticket & Artifact Contract

- **Frontmatter `tags:` & `description:` (Progressive Disclosure):** Standalone and embedded vaults drop mandatory `project/<x>` tags and universal `topics: ["[[+<X>]]"]`; define project-specific semantic tags in `AGENTS.md` (legacy shared-vault projects retain `project/<x>` and `topics:`). Apply `project-wiki`'s Progressive Disclosure `description:` rule at note creation — write one concise, self-contained sentence capturing the note's subject, scope, or outcome without repeating `type:`, `case_id:`, artifact kind, or folder prefixes (no `"Case <ID> — "`, `"Concept for <ID> — "`, `"Domain <Title> — "`, `"<ID> activity — "`).
- **Case hub:** Body Goal Statement (matching `description:`), `Domain:` backlink (when `domains: enabled`), `## Context`, `## Foundations`, numbered `## Acceptance Criteria` (`1.`, `2.`), Base-driven `## Timeline` (Artifacts + Activities sorted by date), dedicated `## Blocked By` Base (blocked / dependency-gated tasks with Case links), Base-driven `## Tasks` (2 open tabs: `In Progress`, `To Do`), dedicated `## Completed Tasks` Base (`Done`, newest first) at the bottom, and optional 2-line `## Outcome` on `closed`/`rejected`. Zero manual `## Status`, zero manual `## Log`, zero checkboxes, and zero solution design.
- **Scope discipline:** Keep architectural extraction separate from behavioural redesign. Preserve the existing source schema and processing rules during a skill split unless the user explicitly includes their redesign. If an absorbed Case turns out to be an independent prerequisite or follow-up, reopen it, restore its ticket and dependency, and reset only artifacts whose approval no longer covers the changed scope to `draft`; preserve unaffected review history. This prevents a bounded workflow change from expanding into an intake or knowledge-model redesign.
- **Concept readiness and coupled tickets:** Treat a request to read or assess readiness as read-only; agreement on a design direction does not authorize ticket reformatting or implementation. When several tickets change one shared model, prefer one governing CON with clearly owned sections, linked as documentation on every participating ticket. Preserve existing Case and milestone coupling, and add dependencies only for actual completion prerequisites, not merely conceptual overlap. Separate accepted requirements, design hypotheses, and pending empirical checks in the readiness answer; do not claim a retrieval or rendering trade-off is proven before testing it. For an authorized live prototype, name the exact target notes and affected views, preserve untouched controls, and distinguish measured behavior from projected costs. Keep proposed schemas and automation explicitly provisional: a successful prototype neither changes the governing skill standard nor proves an unimplemented renderer works. Mark a ticket criterion complete only when its entire outcome is verified; leave human UX checks and concept approval open until performed. See `references/case-and-product-workflow.md` §3 for the preparation sequence.
- **Ticket types:** `feature` and `enhancement` get a dedicated Case (`1 Case = 1 Milestone`); `chore`, `bug`, and `task` live directly in `backlog/` without a Case or milestone (standing collection Cases are retired; existing ones close as `status: closed` in `cases/`); unconfirmed ideas are drafts.
- **Case milestones & Domain labels:** `1 Case = 1 Milestone` (matching `dossier-project`). When `domains` is enabled, register 1 Backlog label per Domain in `backlog/config.yml` so Kanban filters across Cases belonging to that Domain.
- **Artifacts** in `cases/artifacts/`: CON (`<CASE-ID> CON <Title>.md`), EVA (optional, `feature`), SPEC (optional), and general deliverables. H1 carries no CASE-ID. CON, EVA, and SPEC carry a `Case: … · Domain: …` line under H1 (drop `· Domain: …` when `domains` is disabled). An artifact's `domains:` mirror the Domains of its parent Case.
- **Status:** Case `draft | open | active | blocked | closed | rejected`; artifact `draft | reviewed | final | superseded`; domain `active | archived`; `reviewed` requires `reviewed_on:`.

## Hard Rules

Rules 1–6 and 11 (epistemic review gate, citation and evidence rules, primary-evidence verification, raw immutability, master data, archive isolation) belong to `project-wiki` and apply here unchanged. This skill owns Rules 7–10.

7. **Concise completion replies, review disposition & solution-free Cases.** Keep Case hubs slim: problem, motivation, criteria, Log, deliverables, and task links. Solution design lives in CON, EVA, and SPEC artifacts. A completion reply names the Case and the requested artifact, their lifecycle and review status, and the next decision. It leaves file inventories and check-by-check output in the notes unless asked. It separates structural checks performed, grounding (`project-wiki` Tier-2), and human approval. A draft neither approves its recommendations nor authorizes implementation. Record an explicit disposition (accepted, deferred, rejected) for every review finding; check for baseline drift against current files before revising; re-review does not substitute for fixing a defect, and a smoke test does not substitute for a full lint.

8. **Backlog write-ownership & Case milestones.** Every change under `<wiki_root_prefix>backlog/` runs through the Backlog CLI; `backlog-use` owns commands, flags, quoting, and list semantics. TurboVault `write_note`, `edit_note`, `update_frontmatter`, and `move_note` never target backlog files; passive link updates triggered by moving a vault note are safe. Active Cases map `1 Case = 1 Milestone` (`<CASE-ID> <Title>`, matching `dossier-project`). Milestone IDs are auto-assigned and never hand-edited. When `domains` is enabled, register 1 Backlog label per Domain in `backlog/config.yml` for Kanban filtering across Cases. Modified-file entries are project-relative paths inside the project root (for example `cases/artifacts/<file>.md`), never absolute or `..`. Unreviewed proposals are staged as drafts and promoted only when their plan and criteria exist.

9. **Epistemic state survives migration; rollouts are tracked separately; labels stay minimal.** A migration changes schema and path, not review state. Preserve `reviewed_on:` and artifact maturity. Never infer `reviewed` or `final` from age, from a closed parent Case, or from migration approval; list uncertain mappings for user review. A released skill is not an adopted one: retain live-project rollout tasks and name the target baseline. Register only the `step:*` labels, the skill-owned `fact-review` label (for bundled unmilestoned review task tickets from `project-wiki`'s Review-Escalation Hook), and the project's own workstream labels; keep ordinary work unlabelled. Step labels are mutually exclusive.

10. **Closed Cases, rejected Cases, and archived Domains stay link-safe.** Never move a `closed` or `rejected` Case, its artifacts, or its activities into `archive/` (and `project-wiki` Hard Rule 5 forbids archiving any `sources/` note, including `sources/communication/`). An archived Domain stays in `domains/` while any Case links it, and moves only at zero inbound links. A Case milestone is archived via `backlog milestone archive` when its Case closes and every ticket in it is `Done` (preserving `milestone: m-N` on completed tasks for history).

## Readiness Triggers (Product)

- A normative decision (an ADR in `backlog/decisions/`, or a CON `## Decisions Resolved` entry) becomes a compile candidate at `decided` or user acceptance.
- Realized behaviour becomes a candidate only when its implementing ticket reaches **`Done`**. A planned SPEC never qualifies.
- An empirical measurement or code inspection in `cases/activities/` meeting `project-wiki`'s admissibility criteria that resolves a gap, supersedes an estimate, or contradicts current knowledge triggers `project-wiki`'s immediate `State-Delta-Compile` without waiting for Case close.
- The Case-Close audit covers every candidate once.
- Hand each candidate and its citations to `project-wiki` for filtering, compilation, grounding, and human review gating. This skill decides *when* workflow knowledge is ready; `project-wiki` owns everything inside `knowledge/`.

## Workflows

| Task | Reference |
|---|---|
| Set up, adopt, migrate, or onboard Knowledge | `references/init-project.md` |
| Open, shape, log, and close Cases; author artifacts; communication link-on-ingest; readiness triggers | `references/case-and-product-workflow.md` |
| Ticket types, Domain milestones, step labels, `fact-review`, drafts, decisions, `Tasks <X>.base` | `references/backlog.md`; commands and flags: `backlog-use` |
| Product Workflow Lint, Check 2b, constraint checks | `references/verify-and-lint.md` |

Templates live in `assets/`: `project-AGENTS.md`, `template-domain.md` (Domain), `template-case.md` (with per-Case `this.file` embedded Base), `template-artifact.md`, `template-concept.md`, `template-evaluation.md`, `template-spec.md`, `template-activity.md`, `template-utility.md`, `template-tasks.base`, `template-cases.base`. Communication notes live in `sources/communication/` through `project-wiki`'s raw ingest flow. Read the matching template before creating a note.

Scripts live in `scripts/`: `render_tasks_digest.py` is **deprecated / opt-in only** for non-Obsidian Git-only viewers (`Tasks <X>.base` is the default task surface; do not invest further in extending the script for `domains/`). Run `python3 scripts/test_render_tasks_digest.py` if touched.

## Validation (TurboVault First)

- Scope standard queries with `WHERE path LIKE '<wiki_root_prefix>%' AND path NOT LIKE '<wiki_root_prefix>archive/%' AND path NOT LIKE '<wiki_root_prefix>backlog/%'` (empty `<wiki_root_prefix>` at a `standalone`/`embedded` vault root; `projects/<x>/` only in legacy shared vaults). Use flat single-table SQL and `COALESCE` for optional columns.
- Run the Product Workflow Lint (P1–P12 in `references/verify-and-lint.md`), then the `project-wiki` Core Wiki Lint and Tier-2 grounding for the notes you changed.
- Check 2b detects `superseded`, `rejected`, or `deprecated` decisions in `backlog/decisions/` and `superseded` empirical notes in `cases/activities/`, handing them to `project-wiki`'s External Supersession Hook.
- Report structural conformity, grounding, and human approval as three separate results.

## Pitfalls

- An unquoted `: ` in a YAML scalar makes TurboVault drop the whole frontmatter block silently. Quote every scalar that contains `: `.
- Solution text in a Case hub, or checkboxes in a Case, an artifact, or `Tasks <X>.md`. Use numbered criteria and checkbox-free `## Tasks` wikilinks.
- Writing under `backlog/` through TurboVault, or hand-editing a milestone `id:`.
- A milestone titled with a legacy Case ID. The digest renders it under Maintenance, not as an Epic.
- Reintroducing `cases/product/`, `case_kind:`, `fact.scope`, or frontmatter `sources:` arrays anywhere in the project.
- Treating `decided` as `Done`. A decision can graduate at `decided`; realized behaviour only at `Done`.
- Rendering the digest from `--input-json` for Epic grouping. That path has no milestone map, so every ticket lands in Maintenance; use `--backlog-dir`.
- Storing the implementation plan in comments or a free-text section. The plan belongs in the ticket's native Implementation Plan section; progress goes into implementation notes, and comments are messages between implementor and reviewer.
- Building a plan on unverified claims. Reproduce the ticket's symptom against the real artifacts and classify it — content defect, tool false positive, or misread output — before writing the plan; a bug description's proposed fix is a hypothesis, and rewriting valid content to silence a warning is itself a defect. Let the ACs lock the verifiable outcome, not the proposed mechanism. When the fix is an upstream upgrade, run the failing call against the staged candidate before the plan claims the ticket closes — release notes describe intent, not this vault's behavior — and keep a doc-mitigation step only when the verified fix leaves the limitation standing.
- Leaving an opt-in `Tasks <X>.md` stale after a ticket change (only when the project opted into the deprecated Markdown digest instead of `Tasks <X>.base`): re-render in the same change and pass `--include-done` to preserve an existing Completed section (`references/backlog.md` §10).

## Verification

- `AGENTS.md` read: `Projekttyp: product-project`, `Containertyp: standalone | embedded`, Git repository verified, `project-wiki` binding (implicit standalone defaults or explicit overrides), and the `domains` flag.
- `query_base` evaluates `Tasks <X>.base` and `Cases <X>.base` cleanly.
- Renderer tests pass (when opt-in script touched): `python3 scripts/test_render_tasks_digest.py`.
- Product Workflow Lint results reported per check, with the rows returned.
- If opt-in `Tasks <X>.md` is used, digest rendered with zero `- [ ]` or `- [x]`.
