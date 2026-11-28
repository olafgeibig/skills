# Master Data

A master data note is what an agent looks up before it acts: the address before the letter, the meter
number before the call, the appointment before the trip. It is the cheapest thing in the vault to read
and the most expensive to get wrong, so the decision what belongs in it has to be the same every time.

## When to Load

- A value is about to be written into `knowledge/masterdata/`, or an existing entry is edited
- A fact arrives and it is unclear whether it is a lookup, a KB fact (`knowledge/kb/`), or a procedure
- A masterdata note has grown prose, a task, a date or a status
- A party is new and it is unclear which note takes it

## The test

**A master data value still holds when nothing happens.**

| Sentence | Holds tomorrow? |
|---|---|
| "Reachable by post only; telephone permanently overloaded." | yes — master data |
| "E-mail for enquiries only, applications and pleadings not accepted." | yes — master data |
| "File number 123 IV 456/24." | yes — master data |
| "Application handed in in person on 14.03.2026." | no — happened once, procedure |
| "Receipt confirmed on 20.04.2026; no interlocutory orders." | no — procedure |
| "Fee notice of 10.02.2026 over 240.00 €." | no — procedure |

The last one is the sharp edge: **a number that an event produced is not master data.** A fee notice's
file number, a reference assigned to one application, an amount billed once — they belong to the event
that produced them, in the case. A number that stays the handle of the party itself — a tax number, a
customer number, an account, a file number of the ongoing matter — is master data.

A note is master data because the user looks things up in it, not because it holds numbers.

## The three classes

`type: masterdata` stays the only type in `knowledge/masterdata/`. A second property narrows it:

```yaml
type: masterdata
class: contact   # | asset | schedule
```

| `class:` | Answers | Holds | Test |
|---|---|---|---|
| `contact` | Who deals with me, and how do I reach them? | authorities, courts, insurers, utilities, banks, doctors, clinics, care services, notaries, brokers, tradesmen, funeral services — address, contact persons, telephone, fax, e-mail, file numbers, **the channel one writes through** | could one write to it or call it? |
| `asset` | What belongs to the subject, what runs on it, and what does it cost? | a house, an account, a vehicle, a household, a pension — with the identifiers, contracts and recurring payments hanging on it | does it carry a number, a payment or an owner? |
| `schedule` | When is what? | fixed appointments still ahead, with day, time and place | does a date hang on it? |

`class` narrows `type`: no other type carries it, it never becomes a folder name and it never replaces
`type:`. A `schedule` holds what is still coming; an appointment that has passed is a milestone of the
chronology or a line in a case, not a schedule entry.

**Direction, not yet enforced.** `type:` is meant to name the folder level — `masterdata`, `raw`,
`cases` — and `class:` the kind within it: a `raw` note would carry `class: email`, `document` or
`transcript`. Master data carries `class:` first; the other folders follow one at a time. Until a
folder is migrated, its `type:` keeps the value the folder table in `SKILL.md` lists — never write a
`type:` that the table does not allow because the direction says it should exist one day.

## Where a party belongs — the routing order

One entity, one note. Decide in this order and stop at the first match:

1. **Authority or court?** → the `contact` note for authorities. Always, even when it serves one object
   only: an authority is competent by law, not by contract, so it belongs to no dossier.
2. **Contract, account or identifier on an object?** → that object's `asset` note.
3. **Otherwise** — it works for the user (notary, broker, tradesman, funeral service) → the `contact`
   note for services.

The order exists because both cheaper axes fail. **Cutting by dossier** duplicates every authority that
serves two dossiers: the land registry for an estate and for a sale, the tax office for inheritance,
income and property tax. **Cutting by topic** duplicates every entity that is two things at once: an
insurer that is also a health matter, a cemetery administration that is also a funeral matter, and it
forces the same decision again at every new entry, so it drifts. The role of the party is the one
property that is always single-valued.

**The counterpart of the rule.** A party that works on an object is not part of the object's note.
Tradesmen, brokers and caretakers named in an asset note move to the `contact` note; the asset note
keeps what carries a number and a payment. The mirror image: a contract block in a contact note (an
insurer's customer number beside the doctor's telephone) belongs to the asset note, and the contact
note links to it.

## Structure

`##` groups by the **role of the party** — authority, court, insurer, utility, money, health, trade,
funeral — or by the **part of the object**. `###` is the entry: one party or one asset, named as one
would address it. A note with entries and no `##` is unfinished, not compact.

An entry that is read before every contact leads with what decides how to reach the party — the
channel — not with a footnote at the bottom: *post only, telephone permanently overloaded*,
*e-mail for enquiries only, applications not accepted*, *electronic legal traffic opened*.

Values are replaced in place. `updated:` moves; the body does not accumulate versions, dates of
change or "previously".

## What does not belong

| Not this | It belongs |
|---|---|
| procedure — applied for, submitted, confirmed, refused, when, by which channel | the case: its `## Stand`, or the document that carries it |
| status — "not yet decided", "not yet chosen", "still missing" | the `## Stand` of the case |
| a task — "keys have to be returned" | `## Aufgaben` of a case |
| history — a `## Verlauf`, an "erledigt" list, the old value | nowhere; the current value replaces it |
| a document — a power of attorney, a contract, a letter | `knowledge/raw/` (baseline) or `activities/raw/` (case-bound) as `document`, however many personal details it carries |
| the state of a matter | a case; a masterdata note with no value to look up is a case in the wrong folder |

## The project decides its notes

Which notes exist, and which area belongs to which note and class, is the project's business, not this
reference's: it stands in the project's `conventions.md`, read before a masterdata note is created or
edited. Two projects with the same kind of estate still split their authorities differently, and a
rule that named notes here would be wrong in half of them.

The vault-wide constant is only this: the routing order above, and one entity in exactly one note.
Where a case needs a value, it links the note — and when the note is long, the exact heading.

## Checking

`check.py --report` validates folder (`knowledge/masterdata/`), `type: masterdata`, `class:` (`contact | asset | schedule`), absence of `case_id:`, and absence of tasks and history.

## Pitfalls

- Recording an event because it carries a number. The date, the amount and the file number of a notice
  are one fact: the notice. The case holds it.
- Writing the useful sentence into the note and the value into a table. The channel ("post only") is the
  most useful line a contact note has; it is not decoration.
- Copying a value that another note owns. Master data is cited, never mirrored: a `## Stand` says "the
  account in `[[Finanzen]]`", it does not repeat the IBAN.
- Growing a note instead of splitting it. When `##` groups pass a dozen entries, the note is a
  candidate for a second note of the same class under a different subject — never for a longer list.
- Treating `class:` as a type. It never appears in the folder table, never becomes a folder, and a
  `type: contact` is a defect.
