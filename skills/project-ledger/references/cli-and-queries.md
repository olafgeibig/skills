# CLI and Queries

Invoke from the project root through the portable launcher:

```bash
<skill_dir>/scripts/ledger-run <command>
```

`ledger-run` resolves Python ≥ 3.9 in this order: `LEDGER_PYTHON`, the Hermes-bundled interpreter (resolved from `hermes` on `PATH`), `$HERMES_HOME/hermes-agent/venv/bin/python`, then `python3`. No machine-specific interpreter path is needed in project `AGENTS.md`. `--root <project-root>` or `LEDGER_ROOT` overrides the working directory.

## Commands

| Command | Purpose |
|---|---|
| `init` | create `ledger/`, empty `journal.jsonl`, `import.json` skeleton, and `.gitignore` entries |
| `account add --name --kind --institution --iban --owner [--id]` | register an account (next `A-NNN` by default) |
| `statement import <file> --profile <name> --original-path <archive-relative> [--dry-run] [--opening-balance] [--closing-balance]` | import a CSV export; computes `original_sha256`; warns on near-duplicate rows (`overlap_warnings` + stderr) |
| `statement void <statement_id> --reason` | void a statement (refused if an active match would be orphaned) |
| `voucher add --kind --issuer --number --issued-on --amount [--settlement] [--category] [--case-id] --source-path [--source-sha256] [--lines-from-json]` | record a voucher; computes the source-note hash when the file exists |
| `voucher void <voucher_id> --reason` | void a voucher (refused while active matches exist) |
| `match propose [--kind payment\|internal_transfer\|reversal] [--voucher] [--transaction] [--counterpart] [--amount] [--reason]` | propose a match; `--voucher` alone prints candidates without writing |
| `match confirm\|reject\|revert <match_id> [--reason]` | human transitions; requires a `human:<name>` actor |
| `balance derive [--json]` | populate missing opening anchors and statement-closing snapshots in `ledger/balances.csv` |
| `balance add --account --kind opening\|snapshot --as-of --amount --source` | add or update a manual balance row (e.g. Finanzübersicht snapshot) |
| `balance check [--json]` | verify opening + transactions through each snapshot date against every snapshot; exits non-zero on mismatch |
| `rebuild [--full]` | incrementally rebuild or fully rebuild `ledger.db` |
| `lint [--json] [--archive-root]` | validate the journal, invariants, mapping, and provenance |
| `hooks install` | write `.git/hooks/pre-commit` running `ledger lint` |

Common options: `--actor human:<name>` / `agent:<role>` where not fixed. Agents only write `match.proposed`; a human confirms, rejects, or reverts.

## Examples

```bash
python scripts/ledger.py init
python scripts/ledger.py account add --name "Volksbank Giro" --kind checking \
  --institution "Hamburger Volksbank" --iban DE87201900030037085220 --owner "Nachlass Dieter"
python scripts/ledger.py statement import export.csv --profile volksbank-csv \
  --original-path erbe-dieter/ledger/20260122-volksbank-5220-2025-01-01_2025-12-31.csv --dry-run
python scripts/ledger.py statement import export.csv --profile volksbank-csv \
  --original-path erbe-dieter/ledger/20260122-volksbank-5220-2025-01-01_2025-12-31.csv
python scripts/ledger.py match propose --voucher V-0001
python scripts/ledger.py match propose --kind payment --voucher V-0001 --transaction T-1a2b3c4d
python scripts/ledger.py match confirm M-0001 --actor human:olaf
python scripts/ledger.py balance derive
python scripts/ledger.py balance add --account A-001 --kind snapshot --as-of 2026-12-16 --amount 240.96 --source "Finanzübersicht 16.12.2026"
python scripts/ledger.py balance check --json
python scripts/ledger.py rebuild
python scripts/ledger.py lint --archive-root ~/Documents/Personal/archive --json
```

## SQL views

Open `ledger/ledger.db` read-only with `sqlite3`.

| View | Content |
|---|---|
| `v_account` | accounts |
| `v_statement` | statements with formatted opening/closing |
| `v_transaction` | active transactions with formatted amounts |
| `v_voucher` | active vouchers with formatted amounts |
| `v_voucher_line` | voucher lines for active vouchers |
| `v_match` | all matches with status and formatted amounts |
| `v_open_voucher` | expected bank settlements without a matching transaction yet — documents without money, including expected vouchers recorded before the bank movement exists |
| `v_unmatched_transaction` | active transactions with nonzero unmatched remaining — money without a voucher |

`v_unmatched_transaction` and `v_open_voucher` are the two-sided completeness pair: money without a voucher vs. voucher without money. Run both after every statement import and voucher batch.

Example queries:

```sql
-- open vouchers for one case
SELECT voucher_id, issuer, number, due_on, remaining_eur
FROM v_open_voucher WHERE case_id = 'ERBDI-013' ORDER BY due_on;

-- unmatched bank movements
SELECT transaction_id, booked_on, amount_eur, counterparty_name, purpose
FROM v_unmatched_transaction ORDER BY booked_on;

-- confirmed health-cost totals by category (cents exact)
SELECT v.category, SUM(m.amount_cents) AS matched_cents
FROM v_match m JOIN v_voucher v ON v.voucher_id = m.voucher_id
WHERE m.status = 'confirmed' AND v.category IS NOT NULL
GROUP BY v.category;
```

## Balance record and overlap guard

`ledger/balances.csv` is committed lookup data with header `as_of;account_id;kind;balance_eur;source`. `kind=opening` is the account's opening anchor (the earliest non-voided statement opening balance, or a `derived:` back-calculation from a snapshot minus transactions when no statement exists); `kind=snapshot` records bank snapshots and every statement closing. `ledger balance check` sums transactions up to each snapshot date, compares `opening + sum(transactions)` with the snapshot, and exits non-zero on any difference (missing or duplicate bookings).

`statement import` also runs an overlap guard: when an incoming row has the same `booked_on`, `amount_cents`, and `counterparty_iban` as an existing active transaction but receives a different deterministic `T-<hash8>` ID (typical when switching CAMT/CSV formats), the report includes `overlap_warnings` and stderr prints a `near-duplicate` warning. The import is not silently dropped; review the warning before continuing.

## Archive root

`lint` and `rebuild` accept `--archive-root <path>` (or `LEDGER_ARCHIVE_ROOT`) to resolve `statement.original_path`. Without it the statement hash check is skipped with a warning; vault source-note checks always run.
