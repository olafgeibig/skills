# Closing a Case

Closing asserts "this matter is settled". Run the pre-flight before setting `status: closed`.

## When to Load

- The matter is resolved (decision received, contract signed, registration completed)
- The matter is abandoned (no longer pursued)
- The matter is superseded (absorbed into another case)

## Pre-flight — check all six

1. **Every promised record exists and is linked.** Dispatched letters and final notices exist in `activities/raw/` (or `knowledge/raw/`) with `case_id:` where case-bound; all files carrying this `case_id` are linked in `## Log` or `## Ergebnisse` (verify via `check.py --report` or SQL `WHERE case_id = '<ID>'`).
2. **`## Ziel & Abschlusskriterien` checked.** Confirm each numbered criterion is met — or explain in `## Stand` why the case is closing without it (abandoned / superseded).
3. **`## Aufgaben` is empty.** Move any remaining task belonging to another case with its **same stable ID** into the target case (newest on top), then remove it here. Record any deliberately dropped task in `## Stand`.
4. **Propagate lasting knowledge (the crucial step):**
   - Did a lookup value change (address, account, file number, channel)? → update `knowledge/masterdata/` on user instruction.
   - Did a lasting fact, legal rule, or property attribute emerge or change? → update or create `knowledge/kb/` (`type: fact`, `status: draft`) citing the raw evidence in `activities/raw/` + log in `knowledge/kb/KB Log <X>.md`.
   - Did a key baseline document arrive (e.g. final appraisal or deed)? → distill into `knowledge/distilled/` and link under the dossier's `## Dokumente` / `## Grundlagenwissen`.
   - Is the outcome a project milestone? → add one line to `Chronologie <X>.md`.
5. **Blocker settled.** `blocked` → `closed` requires either the third party's delivery or an explicit abandoned/superseded note in `## Stand`.
6. **Outcome stated in `## Stand`.** Replace working status with a tight 1–3 sentence final outcome (what was decided, amount, date, or why abandoned/superseded).

## The Three Closing Modes

| Kind | What `## Stand` states | Example |
|---|---|---|
| **resolved** | concrete result, date, key figure | "Grundbuch berichtigt am 12.11.2026; Gebühren 185 € bezahlt." |
| **abandoned** | why not pursued and what remains | "Nicht weiterverfolgt: Kosten außer Verhältnis zum Streitwert; Anspruch verjährt 2029." |
| **superseded** | which case took over, from when | "Übergegangen in [[ED-004 Hausverkauf]], da Verkauf und Berichtigung gemeinsam abgewickelt werden." |

All three use `status: closed` (there is no `rejected` status).

## Closing Steps

1. Update `## Stand` with the final outcome and set `status: closed` + `updated:`.
2. In the parent dossier's `## Fälle`, move the case entry from `### Aktiv` to `### Abgeschlossen` (and update `+<X>.md` if it lists active cases).
3. Add a milestone line to `Chronologie <X>.md` if significant.
4. **Leave all files in place.** Never move a closed case or its `activities/` into `archive/` or a `closed/` folder — keeping `activities/raw/` in place guarantees that `sources:` links from `knowledge/distilled/` and `knowledge/kb/` never break.
5. Run `python3 scripts/check.py --report <project>` and `check.py --audit <project>`.

## Reopening

If an authority or counterpart reopens a closed matter, append a dated line to `## Log`, update `## Stand` (keeping the prior closing sentence for continuity), set `status: active` (or `open` / `blocked`), and move the link back to `### Aktiv` in the dossier's `## Fälle`.

## Pitfalls

- Closing a case because it is quiet (`open` or `blocked` is right).
- Moving closed cases to `archive/` and breaking `knowledge/kb/` evidence links.
- Forgetting to propagate a new fact into `knowledge/kb/` (`status: draft`) or `knowledge/masterdata/`.
