# Master Data (`knowledge/masterdata/`)

A master data note is what an agent looks up before it acts: the address before the letter, the reference before the call, the channel before the message. It is cheap to read and expensive to get wrong, so the decision about what belongs in it must be the same every time.

## When to Load

- A value is about to be written into `knowledge/masterdata/`, or an existing entry is edited
- A fact arrives and it is unclear whether it is a lookup (`knowledge/masterdata/`), a curated fact (`knowledge/facts/`), or a procedure (host workflow)
- A masterdata note has grown prose, a task, a date, or a status
- A new party appears and it is unclear which note takes it

## The Test

**A master data value still holds when nothing happens.**

| Sentence | Holds tomorrow? |
|---|---|
| "Reachable by post only; telephone permanently overloaded." | yes — master data |
| "E-mail for enquiries only; applications are not accepted by e-mail." | yes — master data |
| "Customer number 123 IV 456/24." | yes — master data |
| "Application handed in in person on 14.03.2026." | no — happened once; procedure (host record) |
| "Receipt confirmed on 20.04.2026; no interim orders." | no — procedure (host record) |
| "Fee notice of 10.02.2026 over 240.00 €." | no — procedure (host record) |

The sharp edge: **a number that an event produced is not master data.** A reference assigned to one application or an amount billed once belongs to the event. A number that stays the handle of the party itself, such as a tax number, a customer number, or an ongoing account, is master data.

## The Five Classes, OKF Lifecycle & Tag Grouping

`type: masterdata` is the only type in `knowledge/masterdata/`. Keep `class:` as the structural facet, use project-defined `tags:` (per `Project AGENTS.md`) for domain collections (such as `behoerden`, `finanzen`, `gesundheit`, `haus`), and adopt OKF lifecycle/review fields **without** `evidence_quality:` or `grounded` (master data are user-owned lookup data, not source-grounded claims):

```yaml
type: masterdata
class: contact                # contact | asset | system | schedule | glossary
status: stable                # draft | stable | deprecated
review_state: reviewed        # unverified | reviewed | stale (never grounded)
reviewed_on: 2026-12-13       # YYYY-MM-DD when reviewed; "" when unverified
tags:
  - behoerden                 # project-defined domain tags per AGENTS.md
```

- **Entry & review rules:**
  - **User-entered values** enter as `status: stable`, `review_state: reviewed`, `reviewed_on: YYYY-MM-DD` (optional `verified[]` entry with `by: "human:<id>"`).
  - **Agent-proposed values** (e.g., extracted from correspondence signatures) enter as `status: draft`, `review_state: unverified`, `reviewed_on: ""` and surface in `Knowledge <X>.base` `Review Queue` until explicit human approval.
  - **Active coupling (`status != "deprecated"`):** `review_state: unverified` ↔ `status: draft`; `review_state: reviewed | stale` ↔ `status: stable`. Retired/replaced entries set `status: deprecated` (plus `superseded_by:` if replaced).
  - **Zero `evidence_quality:` and zero `grounded`:** never add `evidence_quality:` or set `review_state: grounded` on `type: masterdata`.

| `class:` | Answers | Holds | Test |
|---|---|---|---|
| `contact` | Who do I deal with, and how do I reach them? | People, authorities, courts, insurers, vendors, professionals — address, contact persons, phone, fax, e-mail, reference numbers, **accepted channel** | Could one write to it or call it? |
| `asset` | What belongs to the subject, what runs on it, and what does it cost? | A property, an account, a vehicle, a household, a pension — with identifiers, contracts, recurring payments | Does it carry a number, a payment, or an owner? |
| `system` | Which tools, repositories, or environments are authoritative? | Canonical tools, skill repositories, service endpoints, vault names, stable configuration lookup tables | Does an agent look up a tool or system pointer here? |
| `schedule` | When is what? | Fixed appointments still ahead, with day, time, and place | Does a future date hang on it? |
| `glossary` | What do project terms and abbreviations mean? | Canonical definitions, acronyms, domain vocabulary | Is it a stable lookup definition? |

`class:` never becomes a folder name and never replaces `type:`. A `schedule` holds only upcoming appointments. A past appointment belongs in the host's chronology or log.

## Where a Party Belongs — The Routing Order

One entity, one note. Decide in this order and stop at the first match:

1. **Authority or court?** → a `contact` note. Always, even when it serves one object only: an authority is competent by law, not by contract, so it belongs to no single object.
2. **Contract, account, or identifier on an object?** → that object's `asset` note.
3. **Otherwise** (works for the user: notary, broker, tradesperson) → a `contact` note for the service provider.

**Counterpart rule:** a party that works on an object is not part of the object's note. Tradespeople, brokers, and caretakers live in a `contact` note; the `asset` note keeps what carries a number and a payment. Mirror image: a contract block (an insurer's customer number) belongs in the `asset` note, and the `contact` note links to it.

## Structure — Atomic 1-Entity-per-File Default & Compact-Register Carve-Out

- **Default (atomic 1-entity-per-file):** Create one note per entity (`knowledge/masterdata/<Entity>.md`) across `contact`, `asset`, `system`, `schedule`, and `glossary`. Every citation uses a stable file-level `[[<Entity>]]` wikilink with zero fragile `#Heading` anchor coupling.
- **Compact-register carve-out:** A compact `class: system` or `class: glossary` overview table (up to ~15 rows, e.g., `Target Skills and Tools.md`) may remain a single lookup note when splitting would produce thin 2-line stubs.
- **Tag-based grouping & Base navigation:** Do **not** group unrelated entities into mega-files by domain (`Behoerden.md`, `Finanzen.md`). Keep `class:` for structural filtering and put domain collections (`behoerden`, `finanzen`, `gesundheit`, `haus`, …) into project-defined `tags:` (per `AGENTS.md`). Browse and filter master data via the `Masterdata` view in `Knowledge <X>.base` (`file.name`, `class`, `tags`, `review_state`, `updated`).
- Lead every `contact` note with **the accepted channel** (*post only*, *e-mail for enquiries only*, *electronic legal traffic opened*), not in a footnote.
- Replace values in place and bump `updated:`. Never accumulate inline history, dates of change, or "previously".
- Quote any YAML scalar containing `: `.

## Assembling a Contact Entry

Contact details for one institution are often scattered. Harvest all of them before writing. Derive the person list from evidence, not from a guessed role: signature blocks and contract parties show who actually holds which role.

1. **Vault sweep:** search the project for the institution name and role keywords. Signature blocks in `sources/communication/` e-mail or transcript sources carry per-person direct dials, mobile numbers, and fax numbers. Contracts in `sources/documents/` carry the postal address and the designated channel. Invoice footers carry the billing contact.
2. **Correspondence sweep (only when the host provides a correspondence capability):** search by domain (`from:<domain> OR to:<domain>`) and mine signature blocks. They are often the only source for per-person direct lines.
3. **One line per person:** `role — Name — ☎ … · Mobile … · Fax … · ✉ …`, with labels in the area language. Lead the entry with the accepted channel. Keep the central number and postal address on the institution line.

## What Does Not Belong

| Not this | Where it belongs |
|---|---|
| Procedure (applied for, submitted, confirmed, refused; when; by which channel) | The host workflow record, or the raw document |
| Status ("not yet decided", "still missing") | The host workflow record |
| A task ("keys have to be returned") | The host task system |
| History (a "done" list, old values) | Nowhere. Replace with the current value |
| A document (power of attorney, contract, letter, e-mail) | `sources/documents/` or `sources/communication/` (`type: raw`) |

## Project Ownership and Validation

Which masterdata notes and domain tags exist is the project's business, declared in `Project AGENTS.md` or `conventions.md`. The vault-wide constant is the routing order and atomic 1-entity-per-file notes (with the compact-register carve-out for small `system`/`glossary` tables). Agents read and cite masterdata by file-level `[[Wikilink]]`, propose new/changed values as `status: draft` + `review_state: unverified`, and set `reviewed` only on explicit human approval.

Validate with this query. It must return zero rows:

```sql
SELECT path, class, status, review_state, reviewed_on, evidence_quality, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/masterdata/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND (COALESCE(class, '') NOT IN ('contact', 'asset', 'system', 'schedule', 'glossary')
    OR COALESCE(status, '') NOT IN ('draft', 'stable', 'deprecated')
    OR COALESCE(review_state, '') NOT IN ('unverified', 'reviewed', 'stale')
    OR (COALESCE(status, '') != 'deprecated' AND (
          (COALESCE(review_state, '') = 'unverified' AND COALESCE(status, '') != 'draft')
       OR (COALESCE(review_state, '') IN ('reviewed', 'stale') AND COALESCE(status, '') != 'stable')))
    OR (COALESCE(review_state, '') = 'reviewed' AND COALESCE(reviewed_on, '') = '')
    OR evidence_quality IS NOT NULL
    OR case_id IS NOT NULL
    OR dossier_id IS NOT NULL)
```

Then confirm zero checkboxes in `knowledge/masterdata/` through the Check 8 sweep in `references/verify-and-lint.md`, and verify `query_base(path="<wiki_root_prefix>Knowledge <X>.base", view="Masterdata")` and `"Review Queue"` evaluate cleanly.

## Pitfalls

- Recording a one-off notice's fee or reference number as master data. Event figures belong in the host record.
- Copying a lookup value into prose instead of linking `[[<Entity>]]`.
- Grouping unrelated entities into domain mega-files (`Behoerden.md`, `Finanzen.md`) or letting a compact `system`/`glossary` register grow past ~15 rows instead of splitting into atomic `knowledge/masterdata/<Entity>.md` notes.
- Treating `class:` as a `type:` (`type: contact` is invalid).
- Writing phone numbers, e-mail addresses, or URL handles as `[[…]]` wikilinks. A wikilink registers as a link target and shows up as a broken link in `graph_report`. Write handles as plain text or `[text](url)`.
- Recording names or handles as they appear in OCR or contract text. First-party signature blocks and live correspondence are authoritative. Keep the confirmed form in masterdata and note the variant in the note that analyzes the document.
