---
change_id: 20261202-ekb-008-backlog-milestones-contexts
date: 2026-12-02
branch: edit/ekb-008-backlog-milestones-contexts
status: reviewed
case_ref: "akademeia: projects/epistemic-kb-projects/cases/EKB-008 Backlog Case Milestones, Dependencies, and GTD Contexts.md"
affected_skills:
  - knowledge-project (1.0.0 -> 1.1.0)
---

# Change: Backlog Case Milestones, Dependencies, Roll-Forward Checks, and GTD Context Labels

## Goal Statement

Refine `knowledge-project`'s `Backlog.md` workflow after dogfooding on `projects/erbe-dieter/`: bind active/open vault cases 1:1 to Backlog milestones with clickable wikilink headings in `Tasks <X>.md` / `Aufgaben <X>.md`, clarify `--dep` vs. `@waiting` vs. `Blocked` status semantics, formalize English workflow labels (including `@check` roll-forward via `--due-date` + `--comment`), and separate skill-owned workflow labels from project-owned context labels (`AGENTS.md` + `backlog/config.yml`).

## Summary

- **1 Case = 1 Backlog Milestone (`SKILL.md`, `references/backlog.md`, `references/case-and-dossier-workflow.md`, `references/init-project.md`):**
  - Require a matching Backlog milestone (`backlog milestone add "<CASE-ID> <Title>" -d "Case: [[<CASE-ID> <Title>]]"`) for every active/open/blocked vault case alongside `--doc` and body wikilink — **removing** the redundant `-l <CASE-ID>` label so labels stay reserved for workflow, GTD contexts, dossiers, and `-l maintenance`. CLI queries resolve directly via `backlog task list -m <CASE-ID>`.
  - Document milestone lifecycle sync (`backlog milestone rename` on `move_note`; `backlog milestone archive` on case close) and warn explicitly that `m-N` milestone IDs are immutable (`id:` surgery breaks `milestone list` and `milestone archive`).
- **Digest Renderer Enhancement (`scripts/render_tasks_digest.py`, `scripts/test_render_tasks_digest.py`):**
  - Because `backlog task list --json` omits `documentation` and reports milestone IDs (`m-N`), `_load_milestones()` (covering both `backlog/milestones/` and `backlog/archive/milestones/`) and `_load_case_titles()` resolve case titles so group headings render as clickable `## [[<CASE-ID> <Title>]]` wikilinks without `<CASE-ID>` labels.
  - Added unit test `test_milestone_mapping_resolves_case_wikilink` verifying milestone-only grouping with context/dossier labels (4/4 tests passing).
- **Dependencies, Roll-Forward Checks & Two-Tier Label Taxonomy (`references/backlog.md`):**
  - Clarify that `backlog task list --ready` evaluates **only `--dep <BLOCKER-ID>`** (not custom statuses such as `Blocked`), so task-to-task blockades must use `--dep` while external blockades default to `@waiting`.
  - Standardize English skill-owned workflow labels (`@waiting`, `@check` with `--due-date` + `--comment` roll-forward for single-date or recurring checks, `@agent`, `@phone`) separately from project-owned context labels (`@hamburg`, `@wilhelmshaven`, dossier/cross-cutting labels; default home/desk location stays unlabelled and documented in `AGENTS.md`).
  - Document `backlog/config.yml` `labels:` registration alongside `AGENTS.md` without duplicating skill workflow definitions.

## Conceptual Deltas

- **Case ↔ Backlog mapping shifts from label-only to Milestone + Label:** Labels remain the grouping anchor for `render_tasks_digest.py` and non-milestone maintenance tasks, while milestones provide per-case progress tracking in `backlog browser` without overloading `milestone` IDs.
- **Two-tier task label vocabulary mirrors frontmatter language policy:** Workflow/methodology labels stay English in `knowledge-project`; domain locations and dossier tags stay in the project's language inside `projects/<x>/AGENTS.md` and `backlog/config.yml`.
- **Recurrence without native `repeat`:** `Backlog.md` (v1.57.4) lacks native recurring task syntax; `@check` roll-forward keeps one living `To Do` task, logs each check via `--comment`, and advances `--due-date`.
