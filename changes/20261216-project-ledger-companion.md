---
change_id: 20261216-project-ledger-companion
date: 2026-12-16
branch: edit/ekb-016-project-ledger
status: reviewed
ticket: EKBT-033
baseline: none
affected_skills:
  - project-ledger (none -> 1.0.0)
---

# 2026-12-16 — Project Ledger Companion (EKBT-033)

## Goal Statement

Ship the `project-ledger` companion skill that stores structured financial records (accounts, statements, transactions, vouchers, matches) outside the epistemic wiki as an append-only JSONL journal with a derived SQLite database, plus validation, import engine, CLI, references, and a stdlib test suite.

## Summary

- **`project-ledger` (`none -> 1.0.0`):**
  - Added `SKILL.md`, `references/{schema-and-events,cli-and-queries,import-mapping,integration}.md`, and `assets/template-import-volksbank.json`.
  - Added `scripts/ledger_core.py`: schema v1 validation, envelope/IDs, canonical journal IO, SQLite reducer and views (`v_open_voucher`, `v_unmatched_transaction`, etc.), invariants, JSON import profiles with balance chain proof, deterministic `T-` transaction IDs, provenance/archive checks, and lint.
  - Added `scripts/ledger-run` (portable interpreter launcher, preferring the Hermes-bundled Python) and `scripts/ledger.py`: CLI commands `init`, `account add`, `statement import/void`, `voucher add/void`, `match propose/confirm/reject/revert`, `rebuild`, `lint`, `hooks install`.
  - Added `scripts/test_ledger.py`: stdlib `unittest` suite covering journal/rebuild, schema/settlement/sign rules, balance-chain and overlap dedupe edge cases, match bounds/transitions, voiding rules, provenance/lint, and CLI smoke cases.

## Conceptual Deltas

- **Ledger outside the wiki:** financial records live in `ledger/journal.jsonl` (committed) with `ledger/ledger.db` derived and gitignored; vouchers point one-way to `sources/documents/` source notes, statements point to `archive/<project>/ledger/` raw exports.
- **Integer-cent event semantics:** voucher amounts express expected account settlement with opposite sign; `settlement` distinguishes `bank`, `third_party`, and `none`; matches are voucher-level with `payment`, `internal_transfer`, and `reversal` kinds; human confirmation is recorded in the event actor.
- **Stdlib-only JSON mapping:** per-project import mappings use `ledger/import.json` (no YAML parser dependency); stored dates are ISO `YYYY-MM-DD`, raw German dates are parsed at the import edge only.

## Follow-up: Adoption Lessons from WHV (2026-12-16, EKBT-036)

- **Overlap dedupe is byte-exact:** `T-<hash8>` hashes `booking_text` and `purpose`; the same bank's CAMT XML and CSV exports spell them differently (umlauts, spacing, separators), so importing an overlapping export in another format inserts duplicates. `SKILL.md` Pitfalls and `references/import-mapping.md` now require: stay within one format per account, compare `booked_on` + `amount_cents` + `counterparty_iban` against existing transactions first, or import only the new rows with explicit opening/closing balance.
- **Pending is not a booking:** `PDNG` / "Umsatz vorgemerkt" rows stay out of the import; they return as booked rows in the next export.
