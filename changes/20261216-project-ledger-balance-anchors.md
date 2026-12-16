---
change_id: 20261216-project-ledger-balance-anchors
date: 2026-12-16
branch: edit/ekb-016-project-ledger
status: reviewed
ticket: EKBT-037
affected_skills:
  - project-ledger (1.1.0 -> 1.2.0)
---

# 2026-12-16 — Balance Anchors, Balance Record, and Overlap Guard (EKBT-037)

## Goal Statement

Make the ledger self-checking against bank balances and protect cross-format re-imports: committed `ledger/balances.csv` anchors (opening + snapshots), a `ledger balance check` command with non-zero exit on differences, and an import overlap guard that warns on near-duplicates with a different deterministic transaction ID.

## Summary

- **`project-ledger` (`1.1.0 -> 1.2.0`):**
  - Added `ledger/balances.csv` (`as_of;account_id;kind;balance_eur;source`) as committed lookup data with `kind=opening|snapshot`; opening anchors come from the earliest non-voided statement opening balance and are back-calculated from a snapshot minus transactions (source prefixed `derived:`) when no statement exists.
  - Added CLI `ledger balance derive [--json]`, `ledger balance add --account --kind --as-of --amount --source`, and `ledger balance check [--json]` (opening + transactions through each snapshot date versus every snapshot; exits non-zero on mismatch).
  - Added an overlap guard in `prepare_statement_event`: incoming rows matching an existing active transaction on `(account_id, booked_on, amount_cents, counterparty_iban)` with a different `T-<hash8>` produce `overlap_warnings` in the JSON report and a stderr `near-duplicate` warning.
  - Updated `SKILL.md`, `references/cli-and-queries.md`, `references/schema-and-events.md`, and `references/import-mapping.md`.

## Conceptual Deltas

- **Bank balances become first-class lookup data:** `balances.csv` captures the bank's reported snapshots and opening anchors separately from the append-only journal; `ledger balance check` reconciles the journal against them and catches missing or duplicate bookings.
- **Cross-format overlaps become visible:** deterministic `T-<hash8>` IDs still avoid duplicates within one byte-identical format, and the new overlap guard warns when CAMT versus CSV spelling produces a different ID for the same date/amount/IBAN.

## Verification

- `python3 -B scripts/test_ledger.py` passes (51 tests; balance derive/check/mismatch, derived opening, overlap warnings, status, upsert, and backfilled-opening edge cases).
- `ledger balance check --json` on `erbe-dieter` reports `ok: true`, zero differences across all five accounts.
- `ledger lint` remains clean.
