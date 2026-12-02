# Master Data (`knowledge/masterdata/`)

A master data note is what an agent looks up before it acts: the address before the letter, the meter number before the call, the appointment before the trip. It is the cheapest thing in the vault to read and the most expensive to get wrong, so the decision what belongs in it must be consistent every time.

## When to Load

- A value is about to be written into `knowledge/masterdata/`, or an existing entry is edited
- A fact arrives and it is unclear whether it is a lookup (`knowledge/masterdata/`), a curated fact (`knowledge/facts/`), or a procedure (`cases/`)
- A masterdata note has grown prose, a task, a date, or a status
- A party is new and it is unclear which note takes it

## The Test

**A master data value still holds when nothing happens.**

| Sentence | Holds tomorrow? |
|---|---|
| "Reachable by post only; telephone permanently overloaded." | yes — master data |
| "E-mail for enquiries only, applications and pleadings not accepted." | yes — master data |
| "File number 123 IV 456/24." | yes — master data |
| "Application handed in in person on 14.03.2026." | no — happened once, procedure (`cases/`) |
| "Receipt confirmed on 20.04.2026; no interlocutory orders." | no — procedure (`cases/`) |
| "Fee notice of 10.02.2026 over 240.00 €." | no — procedure (`cases/`) |

The sharp edge: **a number that an event produced is not master data.** A fee notice's file number, a reference assigned to one application, or an amount billed once belongs to the event in the case. A number that stays the handle of the party itself — a tax number, a customer number, an account, an ongoing file number — is master data.

## The Five Classes

`type: masterdata` stays the only type in `knowledge/masterdata/` (omit `status:`, no `case_id:`, no `dossier_id:`). A second property narrows it:

```yaml
type: masterdata
class: contact   # contact | asset | system | schedule | glossary
```

| `class:` | Answers | Holds | Test |
|---|---|---|---|
| `contact` | Who deals with me, and how do I reach them? | People, authorities, courts, insurers, vendors, doctors, notaries, brokers — address, contact persons, phone, fax, e-mail, file numbers, **accepted channel** | Could one write to it or call it? |
| `asset` | What belongs to the subject, what runs on it, and what does it cost? | A house, an account, a vehicle, a household, a pension — with identifiers, contracts, and recurring payments | Does it carry a number, a payment, or an owner? |
| `system` | Which tools, repositories, or environments are authoritative? | Canonical tools, skill repos, service endpoints, vault names, and stable configuration lookup tables | Does an agent look up a tool/system pointer here? |
| `schedule` | When is what? | Fixed appointments still ahead, with day, time, and place | Does a future date hang on it? |
| `glossary` | What do project-specific terms or abbreviations mean? | Canonical definitions, acronyms, and domain vocabulary | Is it a stable lookup definition? |

`class:` never becomes a folder name and never replaces `type:`. A `schedule` holds only upcoming appointments; a past appointment belongs in `Chronology`/`Chronologie <X>.md` or a case's `## Log`.

## Where a Party Belongs — The Routing Order

One entity, one note. Decide in this order and stop at the first match:

1. **Authority or court?** → the `contact` note for authorities. Always, even when it serves one object only: an authority is competent by law, not by contract, so it belongs to no single dossier.
2. **Contract, account, or identifier on an object?** → that object's `asset` note.
3. **Otherwise** (works for the user: notary, broker, tradesman, funeral service) → the `contact` note for services.

**Counterpart rule:** A party that works on an object is not part of the object's note. Tradesmen, brokers, and caretakers live in the `contact` note; the `asset` note keeps what carries a number and a payment. Mirror image: a contract block (an insurer's customer number) belongs in the `asset` note, and the `contact` note links to it.

## Structure

- `##` groups by the **role of the party** (authority, court, insurer, utility, money, health, trade, funeral) or by the **part of the object**.
- `###` is the entry: one party or one asset, named as one would address it.
- Lead every contact entry with **the accepted channel** (*post only*, *e-mail for enquiries only*, *electronic legal traffic opened*) — not buried in a footnote.
- Replace values in place and bump `updated:`. Never accumulate inline history, dates of change, or "previously".
- Quote any YAML scalar containing `: `.

## Assembling a Contact Entry

Contact details for one institution are scattered across vault and correspondence; harvest all of them before writing. Derive the person list from evidence, not from the user's role guesses — a request may name one or two suspected roles, but signature blocks and contract parties say who actually holds which role.

1. **Vault sweep:** Search the project for the institution name and role or department keywords. First-party signature blocks in `sources/raw/communication/` e-mail exports carry per-person direct dials, mobile numbers, and fax numbers; `sources/raw/documents/` contracts carry the postal address and the contractually designated channel; invoice footers carry the billing contact.
2. **Mailbox domain sweep:** Search correspondence by domain (`from:<domain> OR to:<domain>`, via the active mailbox workflow; see `references/correspondence.md`) and mine signature blocks; they are usually the only source for per-person direct lines.
3. **One line per person:** `role — Name — ☎ … · Mobile … · Fax … · ✉ …` (localizing labels per `AGENTS.md`); lead the entry with the accepted channel, keeping the central number and postal address on the institution line.

## What Does Not Belong

| Not this | Where it belongs |
|---|---|
| Procedure (applied for, submitted, confirmed, refused, when, by which channel) | The case (`## Status`/`## Stand` or `## Log`) or the raw document |
| Status ("not yet decided", "still missing") | The case's `## Status` / `## Stand` |
| A task ("keys have to be returned") | Vault-hosted `projects/<x>/backlog/` via `backlog` CLI (zero checkboxes in `masterdata/`) |
| History (`## Verlauf`, "erledigt" list, old values) | Nowhere — replace with current value |
| A document (power of attorney, contract, letter, email) | `sources/raw/documents/` (record) or `sources/raw/communication/` (correspondence) as `document` |

## Project Ownership & Validation

Which specific `masterdata/` notes exist is the project's business (declared in `conventions.md`). The vault-wide constant is the routing order above and one entity in one note. Master data belong to the user: agents read and cite by `[[Wikilink]]` (and heading anchor when long) and create or update values only on explicit user instruction.

Validate via TurboVault (`references/verify-and-lint.md` Checks 3, 6, 8):
- Flat SQL confirms `class IN ('contact', 'asset', 'system', 'schedule', 'glossary')`, `status IS NULL`, `case_id IS NULL`, and `dossier_id IS NULL`.
- `query_tasks(path="projects/<x>")` confirms zero checkboxes in `knowledge/masterdata/`.

## Pitfalls

- Recording a one-off notice's fee or reference number as master data — one-off event figures belong in the case.
- Copying a lookup value into case prose instead of linking `[[Masterdata Note]]` (and heading).
- Growing one note past a dozen `##` groups instead of splitting into a second note of the same class.
- Treating `class:` as a `type:` (`type: contact` is invalid).
- Writing phone numbers, e-mail or URL handles as `[[…]]` wikilinks (`[[tel:+49…]]`) — a wikilink registers as a link target and surfaces as a broken link in `graph_report`; write handles as plain text or `[text](url)` external links.
- Recording names or e-mail handles as spelled in contract or OCR text — first-party signature blocks and live correspondence are authoritative (contract appendices can carry a misspelled handle that never worked); keep the confirmed form in masterdata and note the variant in the note that analyzes the document.
