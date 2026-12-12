# Correspondence

Draft correspondence, verify delivery requirements, and coordinate case-level mail handling on top of `project-wiki`'s generic communication ingest.

Scope: `dossier-project` workflow layer (selective mail intake, Case link-on-ingest, `cases/activities/` thread distillation, deliverables in `cases/artifacts/`, dispatch, and authority channels). Generic `.eml` thread conversion (`project-wiki/scripts/eml_to_md.py`), thread-per-note naming (`YYYYMMDD <Title>.md`), forwarded-message handling (`--no-header`), SHA-256 attachment matching, `messages:` dedup, mailbox-without-export, and growing-thread regeneration under Hard Rule 5 belong to `project-wiki` (`project-wiki/references/communication-ingest.md`). Mail is pulled through the host's mailbox tool; the vault `AGENTS.md` names the channel.

## When to Load

- Deciding whether mail belongs in `sources/communication/` or only in a Case `## Log`
- Linking an ingested thread to a Case or distilling a complex thread into a Case `extract`
- Drafting or revising a letter, verifying a delivery channel, or requesting official records

## Selective Intake & Mandatory Case Link-on-Ingest

- **Selective mail intake:** Routine two-line emails (confirmations, brief scheduling replies) stay in the mailbox and earn only a single dated bullet in `cases/<CASE-ID> <Title>.md` `## Log` (with `Message-ID:` for lookup). Ingest a thread into `sources/communication/` via `project-wiki/references/communication-ingest.md` only when it carries deadlines, delivery/legal proof, commitments, key attachments, or durable facts/signatures.
- **Mandatory Case link-on-ingest:** Immediately link every newly created `sources/communication/` note from the target Case (`## Log` or `cases/activities/`), enforced by `W4`. When a thread grows (regenerated in place via `project-wiki/scripts/eml_to_md.py`), record each new milestone in the Case's `## Log` and `## Status` / `## Stand` — never create a second thread file.

## Distilling a Thread

The thread note in `sources/communication/` is the evidence; the case's `## Log` and `## Status` / `## Stand` are the default distillation. A thread extract in `cases/activities/` (`<CASE-ID> Extract <Title>.md`, `type: extract`, `case_id:`) earns its place only when the thread carries more than a `## Log` row and `## Status` / `## Stand` should hold — several messages, several obligations, deadlines, payments, or terms that will be quoted again. When a routine two-line mail is already captured in `## Log`, a separate `extract` note is redundant. If the thread contains lasting project facts, compile them through `project-wiki` (`ingest-and-compile.md`), citing the raw thread (and recording the exact `.eml` relative path and SHA-256 in final analyses).

## Agent-Authored Drafts vs. External Evidence

An unsent draft does not prove dispatch. Retain a draft as an `artifact` in `cases/artifacts/<CASE-ID> <Title>.md` (never embed `Draft`/`Entwurf` in the filename, no `<CASE-ID>` in H1; place `## Citations` / `## Quellen` at the bottom so it is cleanly omitted on external copy/export; run Tier-2 grounding check before `reviewed` / dispatch). Agent-authored correspondence is always `artifact` — a letter or email the project drafted stays a deliverable in `cases/artifacts/` regardless of dispatch state, and carries no `source:` or `sha256:` since it is primary output, not derived from an external original. What belongs in `sources/communication/` is external evidence: the `.eml` export or pasted text of **received** mail, and the proof of dispatch (sent-mail export, delivery confirmation) for **sent** letters.

## Draft and Record Dispatch

1. Open with the matter and requested action; tie factual claims to evidence and verify any legal citations against current primary sources (`gesetze-im-internet` for German federal law). Recompute numeric criticisms programmatically before sending. Include only the detail the recipient needs.
2. If a request may incur additional fees, check the contract before stating what it covers. If scope or price is unclear, ask the user whether the draft should request clarification or an estimate; do not assert coverage or add a reservation on their behalf.
3. Name a reply channel that the user can receive and the procedure allows. Treat the user's revised draft as the new base; change substance only on instruction.
4. After confirmed dispatch, record date and channel in the case, mark the milestone in `Chronology` / `Chronologie <X>.md`, and record any agreed follow-up in the case task. Distinguish proof of dispatch from proof of receipt.

## Sending to an Authority: The Channel

Check the recipient's official instructions for the specific procedure before drafting. Verify the exact addressee, accepted channel, form/signature requirements, and whether that channel meets the applicable filing rules. Do not infer acceptance from a published general contact address or portal directory listing. Check how the actual portal handles a missing file number; never invent one or mark an existing matter as new. Send on the agreed, verified channel only. Keep dispatch or receipt confirmation as its own evidence; never equate a sent copy or upload with proven receipt.

## Getting Documents Out of an Authority

Name the specific records and requested form of access. Verify the applicable route (procedural file access, information access, or register request), eligibility, available delivery modes, deadlines, fees, and proof of representation from current official sources for that procedure and jurisdiction. Do not assume an entitlement to dispatch, fee exemption, or a universal deadline. Record the primary sources and date checked in the `research` note under `## Citations` / `## Quellen`.

## Copies from a Register, and the Appointment

For a register document, identify the register keeper and reference from available evidence and verify the official order procedure and required form. Distinguish what the project holds (e.g., a scan) from what it depicts (e.g., a document bearing a certification mark); verify what the receiving body accepts rather than inferring legal status from the image.

When the only route left is the counter in person, treat the visit as a small project of its own:
- Verify the counter serves walk-ins before planning travel — "Terminkunden only" is common, and the next slot can be weeks out.
- Prepare against the authority's published Bringliste, not just the booking confirmation (proof of representation — Vollmacht or Erbnachweis — is frequently omitted in confirmations).
- One call to confirm the file is laid ready saves the journey.
- Prepare a concise carry sheet: appointment details, per-item bring status, list of copies to order, and questions to ask.

## Pitfalls

- Filing agent-authored letter drafts in `sources/communication/` instead of `cases/artifacts/`.
- Forgetting to link a newly ingested `sources/communication/` note from the target Case (`W4`).
- Creating a separate `extract` note for a routine two-line email already captured in `## Log`.
- Equating a sent copy or portal upload with proven receipt.
- Generic `.eml` ingest pitfalls (hand-splicing, renaming threads, printing mail to PDF, missing enclosures): see `project-wiki/references/communication-ingest.md`.
