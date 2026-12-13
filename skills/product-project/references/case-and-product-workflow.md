# Product Case & Artifact Workflow

Use this reference for Case anatomy, Domain hubs (`domains/`), artifacts (CON, EVA, SPEC, general deliverables), activities, communication link-on-ingest, readiness triggers, and Case close and reopen. Ticket types, milestones, and backlog workflow rules live in `backlog.md`; Backlog CLI mechanics live in `backlog-use`. Lint lives in `verify-and-lint.md`.

## 1. Case Anatomy (`cases/<CASE-ID> <Title>.md`)

Each Case is a slim hub with `type: case`, scalar `case_id:`, a `status:`, and optional `domains:` (when `domains: enabled`). Zero `- [ ]` checkboxes anywhere in the file.

```text
# <CASE-ID> <Title>
Domain: [[<Domain>]]                (only when domains: enabled; N:M → Domains: [[A]], [[B]])
<Goal statement — same concise sentence as description:>

## Context                          why this Case exists, its scope/boundary, and role in the Domain (no solution)
## Foundations                      prose + links to foundational knowledge/ and sources/ (incl. communication threads)
## Acceptance Criteria              numbered 1. 2. …; abstract completion criteria; never checkboxes
## Timeline                         embedded Base over cases/ (Artifacts & Activities, sorted by updated DESC)
## Blocked By                       embedded Base over backlog/tasks/ (Blocked or dependency-gated tasks + Case links)
## Tasks                            embedded 2-tab Base over backlog/tasks/ (In Progress/Review, To Do)
## Completed Tasks                  embedded Base over backlog/tasks/ (Done, sorted by updated_date DESC)
## Outcome                          optional 2-line result / successor Case, added only on closed | rejected
```

- **Zero premature solution design, zero manual Status/Log.** The Case states goal, context, foundations, and criteria; operative status lives in `## Tasks` and chronology lives in `## Timeline` (legacy Cases with an existing `## Log` remain tolerated until migrated). Options, architecture, and component design belong to CON and EVA artifacts.
- **Status:** `draft` (parked idea, no deliverables), `open` (accepted), `active`, `blocked` (tracked via a blocked task in `## Tasks`), `closed`, `rejected` (add concise `## Outcome`). `closed` and `rejected` stay in `cases/`.
- **Standing collection Cases** (for example `[[<PREFIX>-009 Chores and Maintenance]]` and `[[<PREFIX>-010 Bugs and Fixes]]`) stay `active` for the life of the project. Chore and bug tickets link in through `## Tasks`. They skip the Case-close checklist because they are not single matters.
- The Case file carries its Domain(s) through `domains:` (and the `Domain:` line) when `domains: enabled`. Omit `domains:` when disabled (or when a Case has no Domain yet). Standalone/embedded vaults do not use universal `topics: ["[[+<X>]]"]`.

## 2. Domain Hubs (`domains/`, opt-in)

A Domain is a long-lived product-area hub: `domains/<Title>.md`, `type: domain`, `status: active | archived`, no `case_id`, no checkboxes, no history.

- Sections: `## Cases` (`### Active`, `### Draft`, `### Closed`), `## Reference Knowledge` (curated `knowledge/facts/` and `knowledge/masterdata/` links), `## Key Documents` (CON and SPEC baselines).
- N:M: a Case may appear in several Domains, and a Case lists every Domain in `domains:`. The Domain's `## Cases` section must list the Case (section-scoped check, `verify-and-lint.md` P6).
- Retiring: set `status: archived` and keep the note in `domains/` while any Case still links it. Move it to `archive/` only at zero inbound links. Its milestone is archived only when all its tickets are Done.

## 3. Artifacts (`cases/artifacts/`)

All artifacts are `type: artifact`, carry scalar `case_id:`, and use `status: draft | reviewed | final | superseded`. `reviewed_on:` is required for `reviewed`; `superseded_by:` for `superseded`. No Draft, Entwurf, WIP, or Final in filenames.

| Kind | Filename | Use | Template |
|---|---|---|---|
| Concept (CON) | `<CASE-ID> CON <Title>.md` (multi-concept: `CON-a`, `CON-b`) | Design, target model, trade-offs, `## Decisions Resolved`. Sufficient without a SPEC when concrete. | `template-concept` |
| Evaluation (EVA) | `<CASE-ID> EVA <Title>.md` (revision `EVA-r2`) | Optional in `feature`. Comparison matrix and a chosen/rejected verdict. Never rewrites concepts. | `template-evaluation` |
| Specification (SPEC) | `<CASE-ID> SPEC <Title>.md` | Optional. Only when CON and ticket ACs are not concrete enough: file manifest, schema diffs, verification commands. | `template-spec` |
| General artifact | `<CASE-ID> <Title>.md` | Memos, assessments, responses outside CON, EVA, and SPEC. | `template-artifact` |

- **H1:** CON, EVA, and SPEC use `# <Title>` with no CASE-ID. Directly below H1 comes the line `Case: [[<CASE-ID> <Case Title>]] · Domain: [[<Domain>]]`. Drop the Domain part when `domains` is disabled.
- **Artifact → Domain backlinks (when `domains` is enabled):** an artifact inherits its parent Case's Domains. Every Domain listed in the parent Case's `domains:` must also appear in the artifact's `domains:`. Cases without Domains pass automatically.
- **Verification:** Tier-2 grounding (`project-wiki/references/verify-and-lint.md`) before `draft → reviewed` and before external dispatch. A CON is marked `reviewed` only after the user approves it.
- **Activities** (`cases/activities/<CASE-ID> <Type> <Title>.md`, Title Case `<Type>`: `Analysis | Research | Extract | Digest | Note`, `type: analysis | research | extract | digest | note`, `status: current | superseded`; disambiguate repeated topics via a title suffix such as `Smoke Test 2` or `Smoke Test 20261212`; legacy `<CASE-ID> YYYY-MM-DD <Title>.md` tolerated) hold derived case work. Use `digest` to consolidate several small activities or a growing communication thread in one file (bumping `updated:` to the latest activity date so it surfaces at the top of `## Timeline`). Timeless syntheses compile into the wiki through `project-wiki`; case activities stay in `cases/activities/` (and admissible empirical sections serve as citations in `project-wiki` without duplicating verbose logs into `sources/`).

### Prepare a shared concept across coupled tickets

1. Read the current Case, every participating ticket, linked analyses, and the governing skill baseline. Distinguish released behavior from proposed replacements; a pending migration ticket is not the active standard.
2. Map shared decisions and section ownership before proposing ticket dependencies. Use one CON when the tickets change the same model; retain separate acceptance evidence for each ticket instead of producing competing concepts.
3. Report the goal, confirmed scope, exclusions, unresolved choices, and tests still needed. A request to assess understanding stays read-only; ask only for decisions that materially change the design.
4. Once artifact creation is authorized, create the shared CON and link that existing artifact through each ticket's documentation field (`backlog-use`). References carry input context; documentation carries the governing design. Do not create duplicate Backlog docs or alter existing Case/milestone coupling just to attach the concept.
5. Preserve acceptance-criterion meaning during an authorized formatting pass. Use concise, independently checkable outcomes; do not impose Gherkin unless requested or required by the active workflow. Verify the updated fields by CLI read-back and the artifact links through TurboVault.

### Review findings → revised CON → SPEC

When a review (peer, external, or user) returns findings against a CON or SPEC:

1. Record an explicit disposition (**accepted**, **deferred**, or **rejected** with rationale) for every finding before editing.
2. Check current repository and vault files for baseline drift before revising — never patch against stale line numbers or assumptions.
3. Revise the CON first when architectural decisions change, then update the SPEC to match. Re-reviewing an unfixed defect never substitutes for fixing it, and a targeted smoke test never substitutes for the full lint.

## 4. Communication Link-on-Ingest (`sources/communication/`)

Communication transcripts and substantive stakeholder threads live in `sources/communication/`, ingested and typed under `project-wiki` ownership (raw schema and zero `case_id:` belong to `project-wiki`).

- **Mandatory Case link-on-ingest:** whenever a Case ingests a `sources/communication/` note, link it immediately from the Case (`## Log` or `cases/activities/`), enforced by `P4`. Reverse lookup (`Source → Cases`) uses `get_links(..., direction="incoming")`.
- Routine two-line mails stay in the mailbox and earn one Log bullet.
- Generic `.eml` thread ingest and growing-thread regeneration belong to `project-wiki` (`project-wiki/references/communication-ingest.md`, `project-wiki/scripts/eml_to_md.py`) and apply here as well. Formal letter drafting and authority-channel verification belong to `dossier-project`.

## 5. Readiness Triggers & State-Delta-Compile

Product readiness triggers decide *when* workflow knowledge is ready to compile. Once triggered, hand the candidate and its citations to `project-wiki/references/ingest-and-compile.md` for blocker filtering, compilation, grounding, and human review gating.

- **Normative decisions:** a `backlog/decisions/` ADR or a CON `## Decisions Resolved` entry becomes a candidate at `decided` or user acceptance.
- **Realized behaviour:** a candidate only once the implementing ticket reaches **`Done`** (or the behaviour is verified current). A planned SPEC never qualifies.
- **Empirical activity evidence (`Activity → KB State-Delta`):** when an empirical measurement or local code inspection recorded in `cases/activities/` satisfies `project-wiki`'s admissibility criteria and resolves an explicit gap, supersedes an older estimate, or contradicts current knowledge, trigger `project-wiki`'s `State-Delta-Compile` **immediately** without waiting for Case close.
- **Case-Close audit:** each candidate from the Case is audited once at close, so none is skipped silently.
- **Packaging:** hand the candidate and its supporting citations (`sources/`, admissible `cases/activities/` sections, CON, SPEC) to `project-wiki/references/ingest-and-compile.md`.
- **State-Delta-Compile:** when realized-state knowledge changes (SPEC `implemented`, ticket `Done`, or new admissible empirical observation), refresh compiled wiki knowledge through `project-wiki`; when a `backlog/decisions/` record or cited `cases/activities/` empirical note becomes `superseded`, `P10` hands the hit path to `project-wiki` Check 7 / External Supersession Hook.

## 6. Closing a Case

Run the checklist before setting `status: closed` (or `rejected`):

1. **Promised records exist and are linked.** Verify **Case → Child** (`get_links(case_path, direction="outgoing")` against the SQL child set) and **Child → Case** (`get_links(case_path, direction="incoming")` via the child's `Case:` link under H1) as two separate checks. Outgoing links prove hub coverage only.
2. **Acceptance criteria.** Each numbered criterion is met, or the closing Log entry explains why it is not. For skill or schema changes, separate delivery from live rollout: retain the rollout tasks and name the target baseline. Narrowing acceptance requires user approval.
3. **Tickets settled.** Every ticket linked from `## Tasks` is `Done` or re-linked to a successor Case through the Backlog CLI (`backlog-use`).
4. **Readiness audit and State-Delta-Compile** (§5).
5. **Blocked → closed** requires delivery or an explicit rationale in the final Log entry.
6. **Outcome.** Add a Log entry: `- YYYY-MM-DD HH:MM — **Decision** [[<CASE-ID> <Title>]] — closed: <outcome>`. Set `status: closed`, or `rejected` with the rationale.
7. **Leave files in place.** Never move a closed Case, its artifacts, activities, or communication notes into `archive/`.
8. Run the Product Workflow Lint (`verify-and-lint.md`) and the `project-wiki` Core Wiki Lint.

Closing statuses: `closed` states the resolved result or the successor Case. `rejected` states why the Case was deliberately abandoned or declined.

## 7. Reopening

Prepend a dated Log line stating the reason, set `status: active` (or `open`), and move the Case's Domain link back to `### Active` in each linked Domain. The prior closing line stays in the Log for continuity.
