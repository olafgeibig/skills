# Schema and Events

## Journal envelope

`ledger/journal.jsonl` stores one canonical JSON object per line (UTF-8, sorted keys, compact separators).

```json
{"v":1,"id":"01J...","ts":"2026-12-16T09:00:00+01:00","actor":"human:olaf","type":"account.created","data":{}}
```

| Field | Meaning |
|---|---|
| `v` | schema version (currently `1`) |
| `id` | 26-character ULID |
| `ts` | ISO-8601 timestamp with offset |
| `actor` | `human:<name>` or `agent:<role>` |
| `type` | event type |
| `data` | event payload |

## Entities and fields

| Entity | Fields |
|---|---|
| `account` | `account_id` (`A-001`), `name`, `kind` (`checking \| credit_card \| investment \| other`), `institution`, `iban`, `owner` |
| `statement` | `statement_id` (`S-0001`), `account_id`, `period_from`, `period_to`, `opening_balance_cents`, `closing_balance_cents`, `currency`, `original_path`, `original_sha256` |
| `balance row` | `ledger/balances.csv` (committed lookup, not an event): `as_of`, `account_id`, `kind` (`opening \| snapshot`), `balance_eur`, `source` |
| `transaction` | `transaction_id` (`T-<hash8>`), `account_id`, `booked_on`, `valued_on`, `amount_cents`, `currency`, `booking_text`, `purpose`, `counterparty_name` (optional), `counterparty_iban`, `creditor_id`, `mandate_ref`, `bank_category`, `balance_after_cents` (optional) |
| `voucher` | `voucher_id` (`V-0001`), `kind` (`invoice \| benefit_statement \| credit_note \| receipt \| other`), `issuer`, `number`, `issued_on`, `due_on` (optional), `amount_cents`, `currency`, `settlement` (`bank \| third_party \| none`), `category` (optional, project-defined), `case_id` (optional), `source_path`, `source_sha256` |
| `voucher_line` | `line_no`, `description`, `service`, `amount_cents`, `covered_amount_cents`, `deductible_cents` |
| `match` | `match_id` (`M-0001`), `kind` (`payment \| internal_transfer \| reversal`), `voucher_id` (payment), `transaction_id`, `counterpart_transaction_id` (internal_transfer, reversal), `amount_cents`, `status` (`proposed \| confirmed \| rejected \| reverted`), `reason` |

## Amounts, signs, dates, vocabulary

- Every `*_cents` field is an integer; `voucher_line` amounts are non-negative document magnitudes.
- Transaction amounts are signed from the account's perspective (debit negative, credit positive).
- `voucher.amount_cents` is the expected account settlement with the opposite sign of the bank movement: positive for charges (`invoice`, `receipt`), negative for expected inflows (`benefit_statement`, refund `credit_note`), `0` when `settlement` is `third_party` or `none`.
- Every persisted date is ISO `YYYY-MM-DD`; event timestamps are ISO-8601 with offset. German day-first strings are raw import input only (`source_date_formats`); raw German values (`booking_text`, `purpose`, names) stay as received.
- Schema keys, enums, event types, and entity names are English.

## Events and state machine

| Event | Data |
|---|---|
| `account.created` | full account record |
| `statement.imported` | statement fields plus embedded `transactions` list (chronological order) |
| `statement.voided` | `statement_id`, `reason` |
| `voucher.created` | full voucher record plus optional `lines` |
| `voucher.voided` | `voucher_id`, `reason` |
| `match.proposed` | `match_id`, `kind`, `transaction_id`, `voucher_id` (payment) or `counterpart_transaction_id` (internal_transfer, reversal), `amount_cents`, `reason` |
| `match.confirmed` | `match_id` |
| `match.rejected` | `match_id`, `reason` |
| `match.reverted` | `match_id`, `reason` |

- Match transitions: `proposed → confirmed | rejected`; `confirmed → reverted`. All transitions are terminal for that match; propose a new match instead of editing one.
- `match.confirmed`, `match.rejected`, and `match.reverted` require an `actor` starting with `human:`.
- Voiding a voucher is refused while any active (`proposed` or `confirmed`) match references it. Voiding a statement is refused while an active match references a transaction that would lose its last active statement.
- A transaction stays active while at least one non-voided statement references it through `statement_transactions`; transactions with no remaining active statement are dropped from the derived database.
- Corrections are events: void and recreate; never edit the journal in place.

## IDs

- Human record IDs are short per project: `A-001`, `S-0001`, `V-0001`, `M-0001`; the CLI allocates the next number from the current journal, including uncommitted local appends.
- `transaction_id` is `T-` plus 8 hex characters of SHA-256 over `account_id`, `booked_on`, `valued_on`, `amount_cents`, `booking_text`, `purpose`, `counterparty_iban`, `balance_after_cents` when present, and the occurrence index among identical tuples after chronological ordering (`row_order`). Re-imports and overlapping exports produce the same ID for the same row.
- The CLI refuses to append while `journal.jsonl` is in a Git merge-conflict state; it warns when the branch is behind its cached upstream (`--strict-git` makes it fatal).

## Invariants (writer and lint)

- Unique IDs per entity; referential integrity.
- Provenance: `voucher.source_path` exists under the project root, is a Markdown source note with frontmatter `source:` and `sha256:`, and its file SHA-256 equals `voucher.source_sha256`. `statement.original_path` resolves under the archive root (`--archive-root` / `LEDGER_ARCHIVE_ROOT`) and its SHA-256 equals `statement.original_sha256` when mounted; missing archive root is a warning.
- Statement balance proof on raw rows before deduplication: with `balance_after` present, every consecutive chronological pair satisfies `balance_after[i-1] + amount[i] = balance_after[i]`, `opening = balance_after[0] - amount[0]`, `closing = balance_after[-1]`; without it, explicit `--opening-balance` and `--closing-balance` are required and checked as `opening + sum(amounts) = closing`.
- Match bounds: `amount_cents > 0`; confirmed totals never exceed the absolute voucher/transaction amount; at most one active match per pair; `payment` pairs `(voucher_id, transaction_id)` with opposite signs; `internal_transfer` uses two distinct transactions on different accounts with opposite signs; `reversal` uses opposite signs (e.g. duplicate payment and refund) without a voucher; canonical unordered pair uniqueness for both transfer kinds.
- Voucher lines: `covered + deductible = amount` when both present. For `benefit_statement`, `sum(covered)` equals `abs(voucher.amount_cents)` when `settlement = bank`; for `third_party`/`none`, lines record the document benefit total with `voucher.amount_cents = 0`. For other kinds with lines and `settlement = bank`, `sum(line.amount_cents) = abs(voucher.amount_cents)`.
- Event timestamps are non-decreasing in file order; lint warnings: duplicate active `(issuer, number)` pair (not enforced in v1).
- Balance record: each account with ledger activity has exactly one `opening` anchor in `ledger/balances.csv` and at least one `snapshot`; `opening + sum(transactions with booked_on <= snapshot.as_of) = snapshot.balance` must hold for every snapshot (checked by `ledger balance check`). A back-calculated opening is flagged by a `derived:` source prefix.
- Overlap guard: during statement import, an incoming transaction sharing `(account_id, booked_on, amount_cents, counterparty_iban)` with an existing active transaction but carrying a different `T-<hash8>` emits an `overlap_warnings` report entry and a stderr warning; it does not block the import. A cross-format CAMT/CSV duplicate is visible before acceptance.

## Provenance chain

```text
voucher ──source_path + source_sha256──▶ sources/documents/<slug>.md
                                          └─ source: archive/<project>/<slug>.pdf
                                             sha256: <pdf hash>

statement ──original_path + original_sha256──▶ archive/<project>/ledger/<file>.csv
```
