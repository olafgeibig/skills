# Import Mapping

`ledger/import.json` holds named profiles; the generic engine owns reading, encoding fallbacks, amount/date parsing, idempotency, balance checking, and validation. JSON (stdlib `json`) is used because the Python standard library has no YAML parser.

Copy `assets/template-import-volksbank.json` and adapt the concrete profile per project. A profile:

```json
{
  "profiles": {
    "volksbank-csv": {
      "format": "csv",
      "delimiter": ";",
      "encoding": ["utf-8-sig", "cp1252"],
      "decimal_separator": ",",
      "thousands_separator": ".",
      "row_order": "descending",
      "source_date_formats": ["%d.%m.%Y", "%Y-%m-%d"],
      "columns": {
        "account_iban": "IBAN Auftragskonto",
        "booked_on": "Buchungstag",
        "valued_on": "Valutadatum",
        "booking_text": "Buchungstext",
        "purpose": "Verwendungszweck",
        "counterparty_name": "Name Zahlungsbeteiligter",
        "counterparty_iban": "IBAN Zahlungsbeteiligter",
        "creditor_id": "Glaeubiger ID",
        "mandate_ref": "Mandatsreferenz",
        "bank_category": "Gekennzeichneter Umsatz",
        "amount": "Betrag",
        "currency": "Waehrung",
        "balance_after": "Saldo nach Buchung"
      },
      "ignore": ["Bezeichnung Auftragskonto", "BIC Auftragskonto"]
    }
  }
}
```

## Profile fields

| Field | Rule |
|---|---|
| `format` | `csv` in v1 |
| `delimiter` | CSV delimiter (Volksbank `;`) |
| `encoding` | tried in order (`utf-8-sig`, `cp1252`) |
| `decimal_separator` / `thousands_separator` | raw amount separators |
| `row_order` | `descending` for reverse-chronological bank exports; rows are reversed before the balance proof |
| `source_date_formats` | input-only `strptime` formats; all stored dates become ISO `YYYY-MM-DD` |
| `columns` | canonical target → source column name; targets: `account_iban`, `booked_on`, `valued_on`, `booking_text`, `purpose`, `counterparty_name`, `counterparty_iban`, `creditor_id`, `mandate_ref`, `bank_category`, `amount`, `currency`, `balance_after` |
| `ignore` | known columns to ignore without warning |
| `allow_extra_columns` | optional boolean, default `false`; when `true`, rows with more fields than the header are truncated to the header width and counted in the report (`extra_columns_ignored`) — for legacy exports with shifted creditor/mandate trailing fields |

Required targets: `account_iban`, `booked_on`, `amount`. Unknown targets are lint errors.

## Import rules

- **Deduplication is byte-exact.** A transaction's `T-<hash8>` ID hashes `account_id`, `booked_on`, `valued_on`, `amount_cents`, `booking_text`, `purpose`, `counterparty_iban`, `balance_after_cents` and the occurrence index. A different export format for the same booking (CAMT XML vs CSV) changes the text fields and therefore the ID: re-importing an overlapping file in the other format inserts duplicates. Import only the new rows (filtered file, explicit opening/closing), or keep one format per account; compare `booked_on` + `amount_cents` + `counterparty_iban` with existing transactions first.
- **Drop pending rows** (`PDNG` / "Umsatz vorgemerkt") before import; they are not bookings and return as booked rows in the next export.

- `ledger statement import <file> --profile <name> --original-path <archive-relative> [--dry-run]` reports row count, raw sum, opening/closing balance, unknown IBAN, and unmapped columns (warning).
- Missing required columns, a row whose field count differs from the header (e.g. 19 fields vs 18) unless the profile sets `allow_extra_columns: true` (then trailing extras are dropped and counted), an unknown IBAN, a failed balance proof, or an unparseable amount abort the import.
- A header-only export with zero rows is skipped with a warning and appends no event.
- Balance proof on raw rows before deduplication:
  - with `balance_after` present: chronological chain `balance_after[i-1] + amount[i] = balance_after[i]`, `opening = balance_after[0] - amount[0]`, `closing = balance_after[-1]`;
  - without `balance_after`: `--opening-balance` and `--closing-balance` are mandatory and checked as `opening + sum(amounts) = closing`.
- Transactions get deterministic `T-<hash8>` IDs; re-imports and overlapping exports insert only unknown transaction IDs, while each statement still records its own period and balances.
- Overlap guard: imports warn when `booked_on` + `amount_cents` + `counterparty_iban` match an existing active transaction with a different `T-<hash8>` (cross-format duplicate risk); see `overlap_warnings` in the import report and the stderr warning.
- The original export is archived once under `<archive root>/<project>/ledger/` as `YYYYMMDD-<bank>-<konto-slug>-<from>_<to>.csv`; `original_path` is archive-relative and `original_sha256` is the file hash.

## Adding a second bank format

Define a second profile in the same file (different delimiter/encoding/column names/date formats). If the export has no running balance, omit `balance_after` and pass explicit opening/closing balances on import.
