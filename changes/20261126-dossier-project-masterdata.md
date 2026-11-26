---
change_id: 20261126-dossier-project-masterdata
date: 2026-11-26
branch: edit/dossier-project-masterdata
status: draft
affected_skills:
  - dossier-project (0.6.1 -> 0.7.0)
---

# Change: Master Data Classification, Correspondence Sync & Shadow-Copy Consolidation (`dossier-project`)

> **Status note:** Interim release (`0.7.0`) consolidating the legacy local shadow copy into the canonical repository; **not yet finally reviewed** via a dedicated review pass (`wf-review-skill.md`). `check.py` `class:` validation and a dedicated rework of the e-mail correspondence workflow remain follow-up work.

## Goal Statement

Adopt the master data refactor and the matching correspondence additions from the legacy local shadow copy (`~/.hermes/skills/local/dossier-project`) into the canonical `dossier-project` package on top of `0.6.1` (`5a995b8`), dissolve the shadow copy per `skill-governance`, and fix all review findings: anonymise real project data in `references/masterdata.md`, align `assets/template-masterdata.md`, `assets/template-document.md`, and `references/triage.md`, and preserve `5a995b8`'s removal of `metadata.scope: standalone`.

## Summary

- **`SKILL.md` (`0.6.1 -> 0.7.0`, without `metadata.scope`):**
  - Updated the Folders table (`masterdata/`), Classes table (`masterdata`), "Where a fact belongs", and Workflows table to introduce the three `class:` values (`contact | asset | schedule`) and route masterdata decisions to `references/masterdata.md`.
  - Updated the Workflows entry for `references/correspondence.md` to cover exports, pasted text, and mailbox pulls.
- **`references/masterdata.md` (new):**
  - Codifies the masterdata-vs-procedure boundary ("holds when nothing happens", including contact channels), the three `class:` values (`contact | asset | schedule`), the non-enforced future direction for `type:`/`class:`, the deterministic three-step routing order ("one entity, one note"), `##`/`###` structure, exclusion table, and pitfalls.
  - Review fixes applied: replaced real project identifiers/dates/amounts/links (`609 IV 398/21`, `553.00 €`, `[[Dieter Finanzen]]`, real dates) with fictional placeholders and generalized `estate` to `subject`.
- **`assets/template-masterdata.md`:**
  - Replaced the contradictory `FREIFORM` guidance with `class: contact   # contact | asset | schedule`, the masterdata test, `##`/`###` entry structure, and leading `Zugangsweg:` field.
- **`references/triage.md`:**
  - Linked `references/masterdata.md` and `class:` in Part 1 and Part 2 (including contact channels as master data).
- **`references/correspondence.md` & `assets/template-document.md`:**
  - Ported the documented mailbox/thread additions from the shadow copy: forwarded mail via `eml_to_md.py --no-header` + italic envelope line, archive `.eml` + PDF duplication rationale, `retrieved:` (pull date), `messages:` (Message-ID dedup list), `## Distilling a thread`, and mailbox-pull handling under "Without an export". (Mail workflow will undergo a dedicated rework later; carried here so the canonical skill matches the currently documented/scripted state.)
  - Documented the email-thread fields (`document_type: email`, `retrieved:`, `messages:`, `attachment:`) in `assets/template-document.md`'s header comment.
- **Shadow copy dissolved:** Removed `~/.hermes/skills/local/dossier-project` so Hermes resolves `dossier-project` directly from the canonical repository.

## Conceptual Deltas (Input for Concept Documentation Update)

### 1. Master Data Boundary, Three Classes (`class:`), and Routing Order

- **Master data vs. procedure:** A master data value holds when nothing happens (including the contact channel, e.g. post-only). Procedure facts — submissions, receipts, notices, and event-generated reference numbers — belong in the case.
- **Three classes under `type: masterdata`:** `type: masterdata` stays the sole type in `masterdata/`; a new `class:` property distinguishes `contact` (parties & reachability), `asset` (objects/accounts/contracts with identifiers, payments or owners), and `schedule` (upcoming fixed appointments only). Long-term direction (`type:` = folder level, `class:` = kind within it) is documented as future direction, not yet enforced for other folders.
- **Deterministic routing order (one entity, one note):** (1) Authority or court -> authorities `contact` note, regardless of dossier; (2) contract, account or identifier on an object -> that object's `asset` note; (3) otherwise (services working for the user) -> services `contact` note. Concrete note splits stay project-local in `conventions.md`.
- **Structure:** `##` groups by party role or object part; `###` is one entry leading with the channel. Free-form masterdata templates are superseded.
- **Validation note:** `check.py` does not enforce `class:` yet (deferred until existing projects migrate).

### 2. Correspondence Extensions (Current Documented State)

- **Forwarded mail:** Converted with `eml_to_md.py --no-header` and prefixed with a single italic envelope line (who forwarded whose message, to which mailbox, when, plus Message-ID).
- **Additional thread properties:** `retrieved:` records the mailbox pull date; `messages:` holds `date · sender · Message-ID` entries as a vault-wide text-scan dedup anchor (avoiding a separate state ledger).
- **Thread distillation:** `## Stand` is the default summary; an `extract` in `resources/` is only added when a thread carries more obligations, deadlines, payments, or quotable terms than `## Stand` should hold.
- **Properties in use (for concept doc `projects/hermes-agent/skills/dossier-project.md`):** adds `class` (on `masterdata`), `retrieved`, and `messages` (on email `document`).
