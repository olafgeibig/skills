# Correspondence

Draft correspondence, verify delivery requirements, and file letters or mail exports as evidence.

Scope: `dossier-project` only (`sources/communication/` via `project-wiki`'s `template-raw.md`, plus `cases/artifacts/`). Script paths below are relative to the `dossier-project` skill directory (`scripts/eml_to_md.py`). Mail is pulled through the host's mailbox tool; the vault `AGENTS.md` names the channel.

## When to Load

- Mail has to be recorded — from an `.eml` export, a pasted text, or a mailbox the agent can read
- A pasted mail text sits in the vault and should become a proper `raw` document
- A thread grows and the question is: a new note, or the old one extended
- Drafting or revising a letter, verifying a delivery channel, or requesting official records

## The Shape

One note **per thread**, in `sources/communication/`, using `project-wiki`'s `assets/template-raw.md`: `type: raw`, `raw_type: communication`, `conversion_status: complete` (or `incomplete` if an earlier referenced enclosure needed as evidence is missing), `source_kind: email`, `source_date:` (first message date), `retrieved:`, `updated:`, `messages:`, `attachment:`, and **zero `case_id:`**, **zero `status:`**, **zero `created:`** (and **no** `<CASE-ID>` prefix in the filename). **Mandatory Case link-on-ingest:** immediately link every newly created `sources/communication/` note from the target Case (`## Log` or `cases/activities/`), enforced by `W4`. **Selective mail intake:** routine two-line emails (confirmations, brief scheduling replies) stay in the mailbox and earn only a single dated bullet in `cases/<ID>.md` `## Log` (with `Message-ID:` for lookup); create a note in `sources/communication/` only when a thread carries deadlines, delivery/legal proof, commitments, key attachments, or durable facts/signatures. The `.eml` export is a file that arrived, so it carries scalar `source:` (quoted if containing `: `) and `sha256:` like any converted PDF — no placeholder, no `cases/artifacts/` detour, no printing to PDF.

The export is usually the newest message with the whole history quoted inside its plain-text part. That is one document, not fifteen: the quoted history is the same bytes, and filing it twice is forbidden.

A **forwarded** message is filed as the message, not as the act of forwarding. The export's outer header (forwarder → mailbox) is an envelope; the substance is the quoted part beneath it. Convert with `eml_to_md.py --no-header`, so the body opens with the original sender and recipient, and record the envelope in one italic line above it: who forwarded the message of whom, to which mailbox and when, plus the Message-ID. The Message-ID is the handle for the original; the `.eml` and its checksum stay the evidence.

| Question | Answer |
|---|---|
| One note per message? | No — the export quotes every earlier message already |
| One note per export? | No — that copies the whole history on every exchange |
| New note or extend? | Extend in place only if the newer copy — export or mailbox pull — preserves the previously recorded messages |
| Where does the growth go? | Never into a new file — into the case's `## Log` and `## Status` / `## Stand` as a milestone |

## Filename

Date prefix = the **first** message of the thread (`source_date:`), not the newest. The thread grows; the name must not. `updated:` carries how current it is, `retrieved:` when the latest copy was pulled. Renaming on every exchange rewrites every inbound link for no gain.

## Provenance

- Every export is its own file in the original storage, dated — never overwrite an older export.
- The `.eml` sits in the project's original archive folder next to the converted PDFs. It carries each attachment as its original bytes, and the same attachment additionally exists as a converted PDF note. That duplication is the point: the `.eml` proves what arrived, the PDF note is the working copy, and the two checksums prove they are the same document.
- A mail note carries `retrieved:` — the day the message was pulled from the mailbox. `source:` may name a file (an exported `.eml`, with `sha256:`) or a moving place (a mailbox, a Message-ID, no checksum); `retrieved:` keeps a quoted mail checkable later.
- `source:` and `sha256:` name the **newest** export; the older files stay as evidence of earlier states.
- If the new export omits earlier messages or attachments, do not overwrite the only accessible evidence. Retain both originals and the existing note until the gap is resolved. A final analysis cites the thread in `## Citations` / `## Quellen` and records the exact original export used (relative path and SHA-256).

## The Body

Never splice by hand. The body is always the output of `scripts/eml_to_md.py` on the newest export:

```bash
python3 scripts/eml_to_md.py documents/20261118-Thread.eml > body.md
```

The script writes the body to stdout and the statistics to stderr: file checksum, estimated message count, and named MIME parts with type and, where actual payload bytes are available, size and checksum. Do not infer attachment identity where the checksum is unavailable. It normalises the surface only — `mailto:`/`tel:`/link annotations, whitespace, and header layout — and separates quoted messages with `---`. Verify the conversion against the source, especially standalone links and quoted boundaries.

Angle brackets around an address or `Message-ID` are removed; the identifier itself stays (`<person@example.org>` → `person@example.org`). Regenerating the whole body each time makes "extend by the new messages" safe: no hand-splicing, nothing duplicated, nothing dropped.

## Fields

| Field | Value |
|---|---|
| `source_kind:` | Optional lowercase hint (`email`, `letter`, `transcript`, `chat`, `fax`) — orthogonal to `type: raw` / `raw_type: communication` |
| `attachment:` | A list of wikilinks to the `sources/documents/` `type: raw` notes of the documents the thread carried |
| `messages:` | A list, one entry per message — `date · sender · Message-ID` — the thread's identity and dedup anchor |

Quote any YAML scalar containing `: `. Write `attachment:` only when the attachment exists in the vault and its `sha256` matches `eml_to_md.py`'s stderr digest.

**`messages:` makes a thread identifiable without a ledger.** A message counts as handled once its Message-ID appears anywhere in the vault — in this list or in the body as `Message-ID: …` — so checking for new mail is a text scan for those IDs. Record a sent message's ID too, or it returns as new on every run. Keep the entries complete even when the body is regenerated from a newer copy.

## Distilling a Thread

The thread note in `sources/communication/` is the evidence; the case's `## Log` and `## Status` / `## Stand` are the default distillation. A thread extract in `cases/activities/` (`<CASE-ID> YYYY-MM-DD <Title>.md`, `type: extract`, `case_id:`) earns its place only when the thread carries more than a `## Log` row and `## Status` / `## Stand` should hold — several messages, several obligations, deadlines, payments, or terms that will be quoted again. When a routine two-line mail is already captured in `## Log`, a separate `extract` note is redundant. If the thread contains lasting project facts, compile them into `knowledge/facts/` (`type: fact`; `project-wiki`'s `ingest-and-compile.md`) citing the raw thread in `## Citations` / `## Quellen`.

## Without an Export

Text that reached the chat — pasted, or read straight from the mailbox — has no file behind it yet:

- Use `sources/communication/` (`template-raw.md`), `type: raw`, `raw_type: communication`, `conversion_status: complete`, `source_kind: email`, `source_date:`, `retrieved:`, zero `case_id:`; record `source:` as quoted prose naming the mailbox or location, with no checksum until known, record the Message-ID in `messages:` as soon as known, and link immediately from the target Case (`## Log` or `cases/activities/`).
- Once a complete export exists, verify it against the pasted text and update provenance on the same thread note (`source:` as relative path, `sha256:` of that export, `updated:`).

An unsent draft does not prove dispatch. Retain a draft as an `artifact` in `cases/artifacts/<CASE-ID> <Title>.md` (never embed `Draft`/`Entwurf` in the filename, no `<CASE-ID>` in H1; place `## Citations` / `## Quellen` at the bottom so it is cleanly omitted on external copy/export; run Tier-2 grounding check before `reviewed` / dispatch). Agent-authored correspondence is always `artifact` — a letter or email the project drafted stays a deliverable in `cases/artifacts/` regardless of dispatch state, and carries no `source:` or `sha256:` since it is primary output, not derived from an external original. What belongs in `sources/communication/` as `type: raw` is external evidence: the `.eml` export or pasted text of **received** mail, and the proof of dispatch (sent-mail export, delivery confirmation) for **sent** letters.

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

- One note per export: repeats every earlier message and drifts apart.
- Renaming the thread note to the newest message date on every exchange.
- Hand-splicing new messages instead of regenerating via `scripts/eml_to_md.py`.
- Printing a mail to PDF instead of exporting `.eml`.
- Reading an interleaved reply by position instead of message headers (`From:`, `Date:`, quoted `Von:`/`From:` boundary) — note interleaving in `description:`.
- Assuming the latest `.eml` export carries every enclosure from earlier replies: check `eml_to_md.py`'s attachment list against what the thread text announces; when an earlier enclosure is missing and needed as evidence, mark `conversion_status: incomplete` and obtain the file before citing its terms.
