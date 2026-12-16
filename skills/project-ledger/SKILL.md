---
name: project-ledger
description: "Use when tracking project money records in a ledger."
version: "1.2.0"
author: Olaf Geibig
license: MIT
metadata:
  source: https://github.com/olafgeibig/skills
  scope: companion
  hermes:
    category: personal
    tags:
      - projects
      - finance
      - ledger
      - bookkeeping
      - vault
    related_skills:
      - project-wiki
      - dossier-project
      - product-project
---

# Project Ledger

Companion skill for structured money records outside the epistemic wiki: an append-only `ledger/journal.jsonl` is the source of truth, a gitignored SQLite database `ledger/ledger.db` is derived from it, and all writes go through the `ledger` CLI. It owns accounts, balance anchors/snapshots, bank statements, transactions, billing vouchers (`Belege`), matches, validation/lint, and the CSV import engine configured by JSON mapping profiles. It declares no Containertyp and stays project-agnostic.

The wiki keeps immutable source transcriptions (`sources/documents/`) and durable facts/claims (`knowledge/`); the ledger keeps transactional rows that must be summed and reconciled. The ledger points one-way to a source note (`source_path`, `source_sha256`); the source note points to the archived original. Never write processing flags into raw notes.

## When to Use

- A project accumulates bank exports, invoices, benefit statements, receipts, or other vouchers that must be reconciled and summed.
- Import a bank CSV export using a JSON mapping profile, record vouchers, propose/confirm matches, or query open vouchers and unmatched transactions.
- Run `ledger lint`, rebuild the derived database, or install the optional git pre-commit hook.

Not for: wiki source triage (`project-wiki`), ticket/Case workflow (host skill), or generic bookkeeping without a project vault.

## Requirements

- A Git-versioned project with a project `AGENTS.md` that binds this skill (config only) and lists a project archive key/path.
- Python ≥ 3.9, standard library only. Invoke through `scripts/ledger-run`, which prefers the Hermes-bundled interpreter (`hermes` on `PATH`, then `$HERMES_HOME/hermes-agent/venv/bin/python`) and falls back to `python3`; override with `LEDGER_PYTHON` on a machine-specific path.
- Invocation: `<skill_dir>/scripts/ledger-run <command>` from the project root (or `LEDGER_PYTHON=... scripts/ledger-run ...`), or set `LEDGER_ROOT`.

## Layout

```text
<project>/ledger/
├── journal.jsonl     committed source of truth (append-only events)
├── import.json       committed per-project mapping profiles
├── balances.csv      committed opening anchors and bank snapshots (as_of;account_id;kind;balance_eur;source)
└── ledger.db         gitignored, derived; rebuilt by `ledger rebuild`
```

The project `.gitignore` contains `ledger/ledger.db` and `ledger/ledger.db-*`; generic conventions live in this skill, not in project `AGENTS.md`.

## Procedure

1. **Read the governing design** (`references/schema-and-events.md`, `references/cli-and-queries.md`, `references/import-mapping.md`, `references/integration.md`) before changing ledger data.
2. **Initialize** with `ledger init`, then register accounts (`ledger account add`) with their IBANs.
3. **Archive originals first**: PDFs stay in the project archive and get a Markdown source note in `sources/documents/`; bank exports go to `<archive root>/<project>/ledger/` with filename `YYYYMMDD-<bank>-<konto-slug>-<from>_<to>.csv`.
4. **Import statements** with `ledger statement import <file> --profile <name> --original-path <archive-relative> --dry-run`, then without `--dry-run`. The balance proof must pass; a header-only export is skipped with a warning; the import warns when a row matches an existing active transaction on `booked_on` + `amount_cents` + `counterparty_iban` with a different `T-<hash8>` (cross-format overlap guard).
5. **Record vouchers** with `ledger voucher add` (including `settlement`, optional `category`, optional `--lines-from-json`), referencing the source note via `source_path`; `source_sha256` is the SHA-256 of the Markdown source note file. Record a voucher as soon as a definite document fixes the amount, even before the bank transaction exists (an *expected voucher*): an `invoice`, `benefit_statement`, or `credit_note` with `settlement: bank` and the signed amount stays in `v_open_voucher` until a confirmed match closes it. Never treat an expected voucher as settled without a matching transaction.
6. **Match** on voucher level: agents and the rule helper only write `match.proposed`; a human confirms/rejects/reverts (`human:` actor). Use `payment`, `internal_transfer`, or `reversal`.
7. **Balance check:** `ledger balance derive` records missing opening anchors (earliest statement opening balance) and statement-closing snapshots in `ledger/balances.csv`; `ledger balance add` records a manual bank snapshot (e.g. a Finanzübersicht); `ledger balance check` verifies opening + transactions through each snapshot date against every snapshot and exits non-zero on mismatch. Back-calculated openings (snapshot minus transactions when no statement exists) carry a `derived:` marker in `source`.
8. **Rebuild and lint** after writes: `ledger rebuild`, then `ledger lint --archive-root <archive root>` (or `LEDGER_ARCHIVE_ROOT`). Lint runs before every CLI append as well; `ledger hooks install` adds an optional git pre-commit hook.
9. **Query** through the standard SQL views (`v_account`, `v_statement`, `v_transaction`, `v_voucher`, `v_voucher_line`, `v_match`, `v_open_voucher`, `v_unmatched_transaction`) with `sqlite3 ledger/ledger.db`.

## Hard Rules

- `journal.jsonl` is append-only; corrections are new events (`voided`, `reverted`), never edits. Only the CLI appends events; ad-hoc SQL is read-only.
- All amounts are integer cents (`*_cents`), never floats; dates are ISO `YYYY-MM-DD`; schema keys and enums are English while raw German values stay as received.
- Voucher `amount_cents` is the expected account settlement in opposite sign: positive for charges (`invoice`, `receipt`), negative for expected inflows (`benefit_statement`, refund `credit_note`), `0` for `settlement` `third_party` or `none`.
- Expected vouchers are documents, not payments: record a definite `invoice`, `benefit_statement`, or `credit_note` with `settlement: bank` as soon as it fixes the amount, before the bank transaction exists. Offers, quotes, and undetermined letters are not vouchers. `v_unmatched_transaction` (money without voucher) and `v_open_voucher` (voucher without matching money) form the two-sided completeness pair — query both after every statement import and voucher batch.
- A voucher carries no `original_path`; the source note owns the archive path and PDF hash.
- Do not edit `ledger.db` by hand, do not commit it, and never write into `sources/` raw notes.
- `ledger/balances.csv` is committed lookup data: one `opening` anchor per account (statement opening or a `derived:` back-calculation) plus every bank snapshot; `ledger balance check` must report zero differences before closing a statement period.

## Pitfalls

- A statement balance is proven from the chronological `balance_after` chain (profile `row_order`), not from a tautological opening/closing derivation; a file with a 19-field row against an 18-column header aborts unless the profile opts into `allow_extra_columns: true` for legacy shifted-column exports (extras are truncated and counted).
- Overlapping exports deduplicate only when every hashed field matches byte for byte (`booked_on`, `valued_on`, `amount_cents`, `booking_text`, `purpose`, `counterparty_iban`). Two export formats of the same bank (e.g. CAMT XML vs CSV) spell `booking_text`/`purpose` differently (umlauts, spacing, separators), produce new `T-<hash8>` IDs for bookings already in the ledger and import as duplicates. The import now emits an `overlap_warnings` report entry and a stderr warning whenever a row matches an existing active transaction on `booked_on` + `amount_cents` + `counterparty_iban` with a different `T-<hash8>`; resolve those warnings before accepting the import, stay within one format per account, or import only genuinely new rows with explicit opening/closing balance.
- Pending rows (`PDNG` status / "Umsatz vorgemerkt") are not bookings: filter them out of the import file. They reappear as booked transactions in the next export.
- `ledger lint` needs `--archive-root` to check raw-export hashes; without it, only a warning is emitted while source-note checks still run.
- Rejected/reverted pairs are not auto-proposed again; a new match needs an explicit proposal.
- `voucher.kind` starts with five values; extend only when a real document demands it.

## Verification

- `python3 -B scripts/test_ledger.py` passes (stdlib `unittest`).
- `ledger lint --json` returns `{"ok": true, ...}` with zero errors.
- `ledger balance check --json` returns `{"ok": true, ...}` with zero differences for every account.
- `ledger rebuild` followed by view queries returns the expected open vouchers/unmatched transactions.
