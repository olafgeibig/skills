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

## The Five Classes

`type: masterdata` is the only type in `knowledge/masterdata/`. Omit `status:`. A second property narrows it:

```yaml
type: masterdata
class: contact   # contact | asset | system | schedule | glossary
```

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

## Structure

- `##` groups by the **role of the party** (authority, court, insurer, utility, money, health, trade) or by the **part of the object**.
- `###` is the entry: one party or one asset, named the way one would address it.
- Lead every contact entry with **the accepted channel** (*post only*, *e-mail for enquiries only*, *electronic legal traffic opened*), not in a footnote.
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

Which masterdata notes exist is the project's business, declared in `Project AGENTS.md` or `conventions.md`. The vault-wide constant is the routing order and one entity in one note. Agents read and cite masterdata by `[[Wikilink]]` (with a heading anchor when the note is long) and create or change values only on explicit user instruction.

Validate with this query. It must return zero rows:

```sql
SELECT path, class, status, case_id, dossier_id FROM files
WHERE path LIKE '<wiki_root_prefix>knowledge/masterdata/%'
  AND path NOT LIKE '<wiki_root_prefix>archive/%'
  AND path NOT LIKE '<wiki_root_prefix><subpath>%'
  AND (COALESCE(class, '') NOT IN ('contact', 'asset', 'system', 'schedule', 'glossary')
    OR status IS NOT NULL
    OR case_id IS NOT NULL
    OR dossier_id IS NOT NULL)
```

Then confirm zero checkboxes in `knowledge/masterdata/` through the Check 8 sweep in `references/verify-and-lint.md`.

## Pitfalls

- Recording a one-off notice's fee or reference number as master data. Event figures belong in the host record.
- Copying a lookup value into prose instead of linking `[[Masterdata Note]]` (and its heading).
- Letting one note grow past a dozen `##` groups instead of splitting into a second note of the same class.
- Treating `class:` as a `type:` (`type: contact` is invalid).
- Writing phone numbers, e-mail addresses, or URL handles as `[[…]]` wikilinks. A wikilink registers as a link target and shows up as a broken link in `graph_report`. Write handles as plain text or `[text](url)`.
- Recording names or handles as they appear in OCR or contract text. First-party signature blocks and live correspondence are authoritative. Keep the confirmed form in masterdata and note the variant in the note that analyzes the document.
