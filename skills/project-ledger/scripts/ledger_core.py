#!/usr/bin/env python3
"""Core library for the project-ledger companion skill.

Standard-library only; compatible with Python 3.9+.
"""

from __future__ import annotations

import csv
import datetime as _dt
import hashlib
import io
import json
import os
import re
import secrets
import sqlite3
import sys
import time
from typing import Any, Dict, Iterable, List, Optional, Tuple

SCHEMA_VERSION = 1
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"

ACCOUNT_KINDS = ("checking", "credit_card", "investment", "other")
VOUCHER_KINDS = ("invoice", "benefit_statement", "credit_note", "receipt", "other")
SETTLEMENTS = ("bank", "third_party", "none")
MATCH_KINDS = ("payment", "internal_transfer", "reversal")
MATCH_STATUSES = ("proposed", "confirmed", "rejected", "reverted")

MAPPING_TARGETS = (
    "account_iban",
    "booked_on",
    "valued_on",
    "booking_text",
    "purpose",
    "counterparty_name",
    "counterparty_iban",
    "creditor_id",
    "mandate_ref",
    "bank_category",
    "amount",
    "currency",
    "balance_after",
)
REQUIRED_MAPPING_TARGETS = ("account_iban", "booked_on", "amount")
PROFILE_KEYS = (
    "format",
    "delimiter",
    "encoding",
    "decimal_separator",
    "thousands_separator",
    "row_order",
    "source_date_formats",
    "allow_extra_columns",
    "columns",
    "ignore",
)

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
TX_ID_RE = re.compile(r"^T-[0-9a-f]{8}$")
REC_ID_RE = {
    "account": re.compile(r"^A-\d{3}$"),
    "statement": re.compile(r"^S-\d{4}$"),
    "voucher": re.compile(r"^V-\d{4}$"),
    "match": re.compile(r"^M-\d{4}$"),
}


class LedgerError(Exception):
    """Validation or domain error."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ulid() -> str:
    """Return a 26-character Crockford base32 ULID."""
    ms = int(time.time() * 1000)
    raw = ms.to_bytes(6, "big") + secrets.token_bytes(10)
    value = int.from_bytes(raw, "big")
    chars = []
    for _ in range(26):
        chars.append(CROCKFORD[value & 31])
        value >>= 5
    return "".join(reversed(chars))


def now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def default_actor(prefix: str = "human") -> str:
    user = os.environ.get("USER") or os.environ.get("USERNAME") or "unknown"
    if prefix == "human":
        return "human:" + user
    return "agent:" + prefix


def parse_eur_to_cents(value: Any, decimal_separator: str = ",", thousands_separator: str = ".") -> int:
    """Parse a strict EUR amount into integer cents; unknown formats abort."""
    if isinstance(value, bool):
        raise LedgerError("invalid amount: boolean")
    if isinstance(value, int):
        return value
    if not isinstance(value, str):
        raise LedgerError("invalid amount: %r" % (value,))
    text = value.strip()
    if not text:
        raise LedgerError("invalid amount: empty string")
    if text.startswith("+"):
        text = text[1:]
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    whole_part = text
    frac = "00"
    if decimal_separator:
        if text.count(decimal_separator) > 1:
            raise LedgerError("invalid amount: %r" % (value,))
        if decimal_separator in text:
            whole_part, frac_part = text.split(decimal_separator, 1)
            if not re.match(r"^\d{1,2}$", frac_part):
                raise LedgerError("invalid amount: %r" % (value,))
            frac = frac_part.ljust(2, "0")
    if thousands_separator:
        if thousands_separator in whole_part:
            pattern = r"^\d{1,3}(?:%s\d{3})+$" % re.escape(thousands_separator)
            if not re.match(pattern, whole_part):
                raise LedgerError("invalid amount: %r" % (value,))
        elif not re.match(r"^\d+$", whole_part):
            raise LedgerError("invalid amount: %r" % (value,))
        whole = whole_part.replace(thousands_separator, "")
    else:
        if not re.match(r"^\d+$", whole_part):
            raise LedgerError("invalid amount: %r" % (value,))
        whole = whole_part
    cents = int(whole) * 100 + int(frac)
    if negative:
        cents = -cents
    return cents


def parse_amount_arg(value: str) -> int:
    """Parse a CLI amount accepting German (1.234,56) or dot (1234.56) decimals."""
    if not isinstance(value, str) or not value.strip():
        raise LedgerError("invalid amount: %r" % (value,))
    text = value.strip()
    if "," in text:
        return parse_eur_to_cents(text, ",", ".")
    if "." in text:
        if re.match(r"^[+-]?\d+\.\d{1,2}$", text):
            return parse_eur_to_cents(text, ".", "")
        if re.match(r"^[+-]?\d{1,3}(?:\.\d{3})+$", text):
            return parse_eur_to_cents(text, ",", ".")
        raise LedgerError("invalid amount: %r" % (value,))
    return parse_eur_to_cents(text, ".", "")


def fmt_eur(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(int(cents))
    return "%s%d.%02d" % (sign, cents // 100, cents % 100)


def parse_iso_date(value: Any, field: str = "date") -> _dt.date:
    if not isinstance(value, str) or not ISO_DATE_RE.match(value):
        raise LedgerError("%s must be ISO YYYY-MM-DD, got %r" % (field, value))
    try:
        return _dt.date.fromisoformat(value)
    except ValueError:
        raise LedgerError("%s is not a valid date: %r" % (field, value))


def parse_source_date(value: str, formats: List[str]) -> _dt.date:
    for fmt in formats:
        try:
            return _dt.datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise LedgerError("unparseable source date %r (formats: %s)" % (value, formats))


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _require_str(data: Dict[str, Any], key: str, allow_empty: bool = False) -> List[str]:
    errors: List[str] = []
    if key not in data or not isinstance(data[key], str):
        errors.append("missing or non-string field %r" % key)
    elif not allow_empty and not data[key]:
        errors.append("field %r must not be empty" % key)
    return errors


def _safe_relative_path(path: Any) -> bool:
    if not isinstance(path, str) or not path:
        return False
    norm = path.replace("\\", "/")
    if norm.startswith("/") or re.match(r"^[A-Za-z]:", norm):
        return False
    parts = norm.split("/")
    if ".." in parts:
        return False
    return bool(os.path.normpath(norm)) and os.path.normpath(norm) != "."


# ---------------------------------------------------------------------------
# Event envelope and schema validation
# ---------------------------------------------------------------------------


def validate_event_schema(event: Any) -> List[str]:
    """Validate one journal event against schema v1 (no referential checks)."""
    errors: List[str] = []
    if not isinstance(event, dict):
        return ["event is not a JSON object"]
    if event.get("v") != SCHEMA_VERSION:
        errors.append("event.v must be %d" % SCHEMA_VERSION)
    for key in ("id", "ts", "actor", "type", "data"):
        if key not in event:
            errors.append("missing envelope field %r" % key)
    if not isinstance(event.get("id"), str) or len(event.get("id", "")) != 26:
        errors.append("event.id must be a 26-character ULID string")
    ts = event.get("ts")
    if not isinstance(ts, str):
        errors.append("event.ts must be an ISO-8601 string")
    else:
        try:
            parsed_ts = _dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if parsed_ts.tzinfo is None:
                errors.append("event.ts must include a timezone offset")
        except ValueError:
            errors.append("event.ts is not a valid ISO-8601 timestamp")
    actor = event.get("actor")
    if not isinstance(actor, str) or not (actor.startswith("human:") or actor.startswith("agent:")):
        errors.append("event.actor must start with human: or agent:")
    etype = event.get("type")
    data = event.get("data")
    if not isinstance(data, dict):
        errors.append("event.data must be an object")
        return errors
    if isinstance(etype, str):
        errors.extend(_validate_event_data(etype, data, event))
    else:
        errors.append("event.type must be a string")
    return errors


def _validate_event_data(etype: str, data: Dict[str, Any], event: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if etype == "account.created":
        for key in ("account_id", "name", "kind", "institution", "iban", "owner"):
            errors.extend(_require_str(data, key))
        if data.get("kind") not in ACCOUNT_KINDS:
            errors.append("account.kind must be one of %s" % (ACCOUNT_KINDS,))
        if isinstance(data.get("account_id"), str) and not REC_ID_RE["account"].match(data["account_id"]):
            errors.append("account_id must match A-NNN")
    elif etype == "statement.imported":
        for key in ("statement_id", "account_id", "period_from", "period_to", "currency", "original_path"):
            errors.extend(_require_str(data, key))
        if isinstance(data.get("statement_id"), str) and not REC_ID_RE["statement"].match(data["statement_id"]):
            errors.append("statement_id must match S-NNNN")
        try:
            parse_iso_date(data.get("period_from"), "period_from")
            parse_iso_date(data.get("period_to"), "period_to")
        except LedgerError as exc:
            errors.append(str(exc))
        for key in ("opening_balance_cents", "closing_balance_cents"):
            if not _is_int(data.get(key)):
                errors.append("%s must be an integer" % key)
        if not isinstance(data.get("original_sha256"), str) or not HEX64_RE.match(data.get("original_sha256", "")):
            errors.append("original_sha256 must be a 64-char lowercase hex SHA-256")
        if not _safe_relative_path(data.get("original_path")):
            errors.append("original_path must be a safe archive-relative path")
        txs = data.get("transactions")
        if not isinstance(txs, list) or not txs:
            errors.append("statement.transactions must be a non-empty list")
        else:
            seen = set()
            for idx, tx in enumerate(txs):
                prefix = "transactions[%d]" % idx
                if not isinstance(tx, dict):
                    errors.append(prefix + " is not an object")
                    continue
                errors.extend(_validate_transaction_data(tx, prefix))
                tid = tx.get("transaction_id")
                if isinstance(tid, str):
                    if tid in seen:
                        errors.append("duplicate transaction_id %s within statement" % tid)
                    seen.add(tid)
            if not errors:
                errors.extend(_validate_statement_balance(data))
    elif etype == "statement.voided":
        errors.extend(_require_str(data, "statement_id"))
        errors.extend(_require_str(data, "reason"))
    elif etype == "voucher.created":
        for key in ("voucher_id", "kind", "issuer", "number", "issued_on", "currency", "settlement", "source_path"):
            errors.extend(_require_str(data, key, allow_empty=(key == "number")))
        if isinstance(data.get("voucher_id"), str) and not REC_ID_RE["voucher"].match(data["voucher_id"]):
            errors.append("voucher_id must match V-NNNN")
        if data.get("kind") not in VOUCHER_KINDS:
            errors.append("voucher.kind must be one of %s" % (VOUCHER_KINDS,))
        if data.get("settlement") not in SETTLEMENTS:
            errors.append("voucher.settlement must be one of %s" % (SETTLEMENTS,))
        if not _is_int(data.get("amount_cents")):
            errors.append("voucher.amount_cents must be an integer")
        try:
            parse_iso_date(data.get("issued_on"), "issued_on")
            if data.get("due_on") is not None:
                parse_iso_date(data.get("due_on"), "due_on")
        except LedgerError as exc:
            errors.append(str(exc))
        if not isinstance(data.get("source_sha256"), str) or not HEX64_RE.match(data.get("source_sha256", "")):
            errors.append("voucher.source_sha256 must be a 64-char lowercase hex SHA-256")
        if not _safe_relative_path(data.get("source_path")):
            errors.append("voucher.source_path must be a safe vault-relative path")
        for opt in ("category", "case_id", "due_on"):
            if opt in data and data[opt] is not None and not isinstance(data[opt], str):
                errors.append("voucher.%s must be a string or null" % opt)
        if _is_int(data.get("amount_cents")) and data.get("settlement") in ("third_party", "none"):
            if data["amount_cents"] != 0:
                errors.append("voucher with settlement %s must have amount_cents 0" % data.get("settlement"))
        if data.get("settlement") == "bank" and _is_int(data.get("amount_cents")):
            amt = data["amount_cents"]
            if data.get("kind") in ("benefit_statement", "credit_note") and amt > 0:
                errors.append("voucher.kind %s must have amount_cents <= 0 (expected inflow)" % data.get("kind"))
            if data.get("kind") in ("invoice", "receipt") and amt < 0:
                errors.append("voucher.kind %s must have amount_cents >= 0 (expected outflow)" % data.get("kind"))
        lines = data.get("lines")
        if lines is not None:
            if not isinstance(lines, list):
                errors.append("voucher.lines must be a list when present")
            else:
                seen_lines = set()
                for idx, line in enumerate(lines):
                    prefix = "lines[%d]" % idx
                    if not isinstance(line, dict):
                        errors.append(prefix + " is not an object")
                        continue
                    for key in ("description",):
                        if key not in line or not isinstance(line[key], str):
                            errors.append(prefix + " missing string %r" % key)
                    for key in ("amount_cents",):
                        if not _is_int(line.get(key)) or line.get(key) < 0:
                            errors.append(prefix + " amount_cents must be a non-negative integer")
                    for key in ("covered_amount_cents", "deductible_cents"):
                        if key in line and line[key] is not None:
                            if not _is_int(line[key]) or line[key] < 0:
                                errors.append(prefix + " %s must be a non-negative integer" % key)
                    ln = line.get("line_no", idx + 1)
                    if not _is_int(ln) or ln < 1:
                        errors.append(prefix + " line_no must be a positive integer")
                    elif ln in seen_lines:
                        errors.append(prefix + " duplicate line_no %d" % ln)
                    else:
                        seen_lines.add(ln)
                    if line.get("service") is not None and not isinstance(line.get("service"), str):
                        errors.append(prefix + " service must be a string or null")
    elif etype == "voucher.voided":
        errors.extend(_require_str(data, "voucher_id"))
        errors.extend(_require_str(data, "reason"))
    elif etype == "match.proposed":
        for key in ("match_id", "kind", "transaction_id", "reason"):
            errors.extend(_require_str(data, key))
        if isinstance(data.get("match_id"), str) and not REC_ID_RE["match"].match(data["match_id"]):
            errors.append("match_id must match M-NNNN")
        if data.get("kind") not in MATCH_KINDS:
            errors.append("match.kind must be one of %s" % (MATCH_KINDS,))
        if not _is_int(data.get("amount_cents")) or data.get("amount_cents") <= 0:
            errors.append("match.amount_cents must be a positive integer")
        if data.get("kind") == "payment":
            errors.extend(_require_str(data, "voucher_id"))
            if data.get("counterpart_transaction_id") is not None:
                errors.append("payment match must not carry counterpart_transaction_id")
        elif data.get("kind") in ("internal_transfer", "reversal"):
            errors.extend(_require_str(data, "counterpart_transaction_id"))
            if data.get("voucher_id") is not None:
                errors.append("%s match must not carry voucher_id" % data.get("kind"))
        if not isinstance(data.get("transaction_id"), str) or not TX_ID_RE.match(data.get("transaction_id", "")):
            errors.append("transaction_id must match T-<8 hex>")
        if data.get("counterpart_transaction_id") is not None and not TX_ID_RE.match(str(data.get("counterpart_transaction_id"))):
            errors.append("counterpart_transaction_id must match T-<8 hex>")
    elif etype in ("match.confirmed", "match.rejected", "match.reverted"):
        errors.extend(_require_str(data, "match_id"))
        if etype in ("match.rejected", "match.reverted"):
            errors.extend(_require_str(data, "reason"))
        if etype in ("match.confirmed", "match.rejected", "match.reverted"):
            actor = event.get("actor", "")
            if not isinstance(actor, str) or not actor.startswith("human:"):
                errors.append("%s requires a human:<name> actor" % etype)
    else:
        errors.append("unknown event type %r" % etype)
    return errors


def _validate_transaction_data(tx: Dict[str, Any], prefix: str) -> List[str]:
    errors: List[str] = []
    for key in ("transaction_id", "account_id", "booked_on", "valued_on", "currency", "booking_text"):
        if key not in tx:
            errors.append(prefix + " missing %r" % key)
    if not isinstance(tx.get("transaction_id"), str) or not TX_ID_RE.match(tx.get("transaction_id", "")):
        errors.append(prefix + " transaction_id must match T-<8 hex>")
    for key in ("booked_on", "valued_on"):
        try:
            parse_iso_date(tx.get(key), prefix + " " + key)
        except LedgerError as exc:
            errors.append(str(exc))
    if not _is_int(tx.get("amount_cents")):
        errors.append(prefix + " amount_cents must be an integer")
    if tx.get("balance_after_cents") is not None and not _is_int(tx.get("balance_after_cents")):
        errors.append(prefix + " balance_after_cents must be an integer or null")
    for key in ("purpose", "counterparty_name", "counterparty_iban", "creditor_id", "mandate_ref", "bank_category"):
        if key in tx and tx[key] is not None and not isinstance(tx[key], str):
            errors.append(prefix + " %s must be a string or null" % key)
    return errors


def _validate_statement_balance(data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    txs = data["transactions"]
    opening = data["opening_balance_cents"]
    closing = data["closing_balance_cents"]
    amounts = [tx["amount_cents"] for tx in txs]
    if all(tx.get("balance_after_cents") is not None for tx in txs):
        bals = [tx["balance_after_cents"] for tx in txs]
        for i in range(1, len(txs)):
            if bals[i - 1] + amounts[i] != bals[i]:
                errors.append(
                    "balance chain broken at transaction index %d: %d + %d != %d"
                    % (i, bals[i - 1], amounts[i], bals[i])
                )
                break
        if bals[0] - amounts[0] != opening:
            errors.append("opening_balance_cents does not match first running balance")
        if bals[-1] != closing:
            errors.append("closing_balance_cents does not match last running balance")
    else:
        if opening + sum(amounts) != closing:
            errors.append("opening + sum(amounts) != closing")
    return errors


# ---------------------------------------------------------------------------
# Transaction IDs
# ---------------------------------------------------------------------------


def transaction_id_for(
    account_id: str,
    booked_on: str,
    valued_on: str,
    amount_cents: int,
    booking_text: str,
    purpose: str,
    counterparty_iban: str,
    balance_after_cents: Optional[int],
    occurrence_index: int,
) -> str:
    payload = [
        account_id,
        booked_on,
        valued_on,
        amount_cents,
        booking_text,
        purpose,
        counterparty_iban,
        balance_after_cents,
        occurrence_index,
    ]
    digest = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
    return "T-" + digest[:8]


# ---------------------------------------------------------------------------
# Journal IO
# ---------------------------------------------------------------------------


def read_journal(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        return []
    events: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            if line.startswith("<<<<<<<") or line.startswith(">>>>>>>"):
                raise LedgerError("journal contains Git conflict markers (line %d)" % lineno)
            try:
                event = json.loads(line)
            except Exception as exc:
                raise LedgerError("journal line %d is not valid JSON: %s" % (lineno, exc))
            events.append(event)
    return events


def append_journal_event(path: str, event: Dict[str, Any]) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(canonical_json(event) + "\n")


def make_event(etype: str, data: Dict[str, Any], actor: str, ts: Optional[str] = None) -> Dict[str, Any]:
    return {
        "v": SCHEMA_VERSION,
        "id": ulid(),
        "ts": ts or now_iso(),
        "actor": actor,
        "type": etype,
        "data": data,
    }


# ---------------------------------------------------------------------------
# SQLite store / reducer
# ---------------------------------------------------------------------------

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY,
  value TEXT
);
CREATE TABLE IF NOT EXISTS accounts (
  account_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  kind TEXT NOT NULL,
  institution TEXT NOT NULL,
  iban TEXT NOT NULL,
  owner TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS statements (
  statement_id TEXT PRIMARY KEY,
  account_id TEXT NOT NULL,
  period_from TEXT NOT NULL,
  period_to TEXT NOT NULL,
  opening_balance_cents INTEGER NOT NULL,
  closing_balance_cents INTEGER NOT NULL,
  currency TEXT NOT NULL,
  original_path TEXT NOT NULL,
  original_sha256 TEXT NOT NULL,
  voided INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS transactions (
  transaction_id TEXT PRIMARY KEY,
  account_id TEXT NOT NULL,
  booked_on TEXT NOT NULL,
  valued_on TEXT NOT NULL,
  amount_cents INTEGER NOT NULL,
  currency TEXT NOT NULL,
  booking_text TEXT NOT NULL,
  purpose TEXT,
  counterparty_name TEXT,
  counterparty_iban TEXT,
  creditor_id TEXT,
  mandate_ref TEXT,
  bank_category TEXT,
  balance_after_cents INTEGER
);
CREATE TABLE IF NOT EXISTS statement_transactions (
  statement_id TEXT NOT NULL,
  transaction_id TEXT NOT NULL,
  PRIMARY KEY (statement_id, transaction_id)
);
CREATE TABLE IF NOT EXISTS vouchers (
  voucher_id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  issuer TEXT NOT NULL,
  number TEXT NOT NULL,
  issued_on TEXT NOT NULL,
  due_on TEXT,
  amount_cents INTEGER NOT NULL,
  currency TEXT NOT NULL,
  settlement TEXT NOT NULL,
  category TEXT,
  case_id TEXT,
  source_path TEXT NOT NULL,
  source_sha256 TEXT NOT NULL,
  voided INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS voucher_lines (
  voucher_id TEXT NOT NULL,
  line_no INTEGER NOT NULL,
  description TEXT NOT NULL,
  service TEXT,
  amount_cents INTEGER NOT NULL,
  covered_amount_cents INTEGER,
  deductible_cents INTEGER,
  PRIMARY KEY (voucher_id, line_no)
);
CREATE TABLE IF NOT EXISTS matches (
  match_id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  voucher_id TEXT,
  transaction_id TEXT NOT NULL,
  counterpart_transaction_id TEXT,
  amount_cents INTEGER NOT NULL,
  status TEXT NOT NULL,
  reason TEXT NOT NULL
);
"""

VIEWS_SQL = """
CREATE VIEW IF NOT EXISTS v_account AS
  SELECT account_id, name, kind, institution, iban, owner FROM accounts;

CREATE VIEW IF NOT EXISTS v_statement AS
  SELECT statement_id, account_id, period_from, period_to,
         opening_balance_cents,
         printf('%.2f', opening_balance_cents / 100.0) AS opening_eur,
         closing_balance_cents,
         printf('%.2f', closing_balance_cents / 100.0) AS closing_eur,
         currency, original_path, original_sha256
  FROM statements
  WHERE voided = 0;

CREATE VIEW IF NOT EXISTS v_transaction AS
  SELECT t.transaction_id, t.account_id, t.booked_on, t.valued_on,
         t.amount_cents,
         printf('%.2f', t.amount_cents / 100.0) AS amount_eur,
         t.currency, t.booking_text, t.purpose, t.counterparty_name,
         t.counterparty_iban, t.creditor_id, t.mandate_ref, t.bank_category,
         t.balance_after_cents
  FROM transactions t
  WHERE EXISTS (SELECT 1 FROM statement_transactions st
                WHERE st.transaction_id = t.transaction_id);

CREATE VIEW IF NOT EXISTS v_voucher AS
  SELECT voucher_id, kind, issuer, number, issued_on, due_on,
         amount_cents,
         printf('%.2f', amount_cents / 100.0) AS amount_eur,
         currency, settlement, category, case_id, source_path, source_sha256
  FROM vouchers
  WHERE voided = 0;

CREATE VIEW IF NOT EXISTS v_voucher_line AS
  SELECT l.voucher_id, l.line_no, l.description, l.service,
         l.amount_cents,
         printf('%.2f', l.amount_cents / 100.0) AS amount_eur,
         l.covered_amount_cents, l.deductible_cents
  FROM voucher_lines l
  JOIN vouchers v ON v.voucher_id = l.voucher_id
  WHERE v.voided = 0;

CREATE VIEW IF NOT EXISTS v_match AS
  SELECT match_id, kind, voucher_id, transaction_id, counterpart_transaction_id,
         amount_cents,
         printf('%.2f', amount_cents / 100.0) AS amount_eur,
         status, reason
  FROM matches;

CREATE VIEW IF NOT EXISTS v_open_voucher AS
  WITH matched AS (
    SELECT voucher_id, COALESCE(SUM(amount_cents), 0) AS matched_cents
    FROM matches
    WHERE kind = 'payment' AND status = 'confirmed'
    GROUP BY voucher_id
  )
  SELECT v.voucher_id, v.kind, v.issuer, v.number, v.issued_on, v.due_on,
         v.amount_cents, v.currency, v.category, v.case_id,
         COALESCE(m.matched_cents, 0) AS matched_cents,
         ABS(v.amount_cents) - COALESCE(m.matched_cents, 0) AS remaining_cents,
         printf('%.2f', (ABS(v.amount_cents) - COALESCE(m.matched_cents, 0)) / 100.0) AS remaining_eur
  FROM vouchers v
  LEFT JOIN matched m ON m.voucher_id = v.voucher_id
  WHERE v.voided = 0
    AND v.settlement = 'bank'
    AND v.amount_cents != 0
    AND ABS(v.amount_cents) - COALESCE(m.matched_cents, 0) != 0;

CREATE VIEW IF NOT EXISTS v_unmatched_transaction AS
  WITH matched AS (
    SELECT transaction_id, SUM(amount_cents) AS matched_cents
    FROM (
      SELECT transaction_id, amount_cents FROM matches WHERE status = 'confirmed'
      UNION ALL
      SELECT counterpart_transaction_id, amount_cents FROM matches
        WHERE status = 'confirmed' AND counterpart_transaction_id IS NOT NULL
    )
    GROUP BY transaction_id
  )
  SELECT t.transaction_id, t.account_id, t.booked_on, t.valued_on,
         t.amount_cents,
         printf('%.2f', t.amount_cents / 100.0) AS amount_eur,
         t.currency, t.booking_text, t.purpose, t.counterparty_name,
         COALESCE(m.matched_cents, 0) AS matched_cents,
         ABS(t.amount_cents) - COALESCE(m.matched_cents, 0) AS remaining_cents
  FROM transactions t
  LEFT JOIN matched m ON m.transaction_id = t.transaction_id
  WHERE EXISTS (SELECT 1 FROM statement_transactions st
                WHERE st.transaction_id = t.transaction_id)
    AND ABS(t.amount_cents) - COALESCE(m.matched_cents, 0) != 0;
"""


class Store:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self.conn.executescript(SCHEMA_SQL)
        self.conn.executescript(VIEWS_SQL)

    def set_meta(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO meta(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )

    def get_meta(self, key: str) -> Optional[str]:
        row = self.conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row[0] if row else None

    def active_match_pair_exists(self, kind: str, key: str) -> bool:
        if kind == "payment":
            voucher_id, tx_id = key.split("|", 1)
            row = self.conn.execute(
                "SELECT 1 FROM matches WHERE kind='payment' AND voucher_id=? AND transaction_id=? "
                "AND status IN ('proposed','confirmed')",
                (voucher_id, tx_id),
            ).fetchone()
        else:
            a, b = key.split("|", 1)
            row = self.conn.execute(
                "SELECT 1 FROM matches WHERE kind=? AND status IN ('proposed','confirmed') "
                "AND ((transaction_id=? AND counterpart_transaction_id=?) OR "
                "(transaction_id=? AND counterpart_transaction_id=?))",
                (kind, a, b, b, a),
            ).fetchone()
        return row is not None

    def _insert_tx(self, tx: Dict[str, Any], account_id: str) -> None:
        if tx.get("account_id") != account_id:
            raise LedgerError("transaction %s account_id does not match statement account" % tx.get("transaction_id"))
        existing = self.conn.execute(
            "SELECT account_id FROM transactions WHERE transaction_id=?", (tx["transaction_id"],)
        ).fetchone()
        if existing is not None:
            if existing[0] != account_id:
                raise LedgerError("transaction_id collision on different account: %s" % tx["transaction_id"])
            return
        self.conn.execute(
            "INSERT INTO transactions(transaction_id, account_id, booked_on, valued_on, amount_cents, "
            "currency, booking_text, purpose, counterparty_name, counterparty_iban, creditor_id, "
            "mandate_ref, bank_category, balance_after_cents) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                tx["transaction_id"],
                tx["account_id"],
                tx["booked_on"],
                tx["valued_on"],
                tx["amount_cents"],
                tx["currency"],
                tx["booking_text"],
                tx.get("purpose"),
                tx.get("counterparty_name"),
                tx.get("counterparty_iban"),
                tx.get("creditor_id"),
                tx.get("mandate_ref"),
                tx.get("bank_category"),
                tx.get("balance_after_cents"),
            ),
        )

    def _confirmed_sum_for_voucher(self, voucher_id: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE voucher_id=? AND "
            "kind='payment' AND status='confirmed'",
            (voucher_id,),
        ).fetchone()
        return int(row[0])

    def _confirmed_sum_for_tx(self, tx_id: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE status='confirmed' AND "
            "(transaction_id=? OR counterpart_transaction_id=?)",
            (tx_id, tx_id),
        ).fetchone()
        return int(row[0])

    def _pending_sum_for_voucher(self, voucher_id: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE voucher_id=? AND "
            "kind='payment' AND status IN ('proposed','confirmed')",
            (voucher_id,),
        ).fetchone()
        return int(row[0])

    def _pending_sum_for_tx(self, tx_id: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE status IN ('proposed','confirmed') AND "
            "(transaction_id=? OR counterpart_transaction_id=?)",
            (tx_id, tx_id),
        ).fetchone()
        return int(row[0])

    def apply(self, event: Dict[str, Any]) -> None:
        etype = event["type"]
        data = event["data"]
        if etype == "account.created":
            try:
                self.conn.execute(
                    "INSERT INTO accounts(account_id,name,kind,institution,iban,owner) VALUES (?,?,?,?,?,?)",
                    (
                        data["account_id"],
                        data["name"],
                        data["kind"],
                        data["institution"],
                        data["iban"],
                        data["owner"],
                    ),
                )
            except sqlite3.IntegrityError:
                raise LedgerError("duplicate account_id %s" % data["account_id"])
        elif etype == "statement.imported":
            acct = self.conn.execute(
                "SELECT 1 FROM accounts WHERE account_id=?", (data["account_id"],)
            ).fetchone()
            if not acct:
                raise LedgerError("statement references unknown account %s" % data["account_id"])
            if self.conn.execute(
                "SELECT 1 FROM statements WHERE statement_id=?", (data["statement_id"],)
            ).fetchone():
                raise LedgerError("duplicate statement_id %s" % data["statement_id"])
            self.conn.execute(
                "INSERT INTO statements(statement_id,account_id,period_from,period_to,"
                "opening_balance_cents,closing_balance_cents,currency,original_path,original_sha256) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    data["statement_id"],
                    data["account_id"],
                    data["period_from"],
                    data["period_to"],
                    data["opening_balance_cents"],
                    data["closing_balance_cents"],
                    data["currency"],
                    data["original_path"],
                    data["original_sha256"],
                ),
            )
            for tx in data["transactions"]:
                if tx["account_id"] != data["account_id"]:
                    raise LedgerError("transaction account_id mismatch for %s" % tx["transaction_id"])
                self._insert_tx(tx, data["account_id"])
                self.conn.execute(
                    "INSERT OR IGNORE INTO statement_transactions(statement_id, transaction_id) VALUES (?,?)",
                    (data["statement_id"], tx["transaction_id"]),
                )
        elif etype == "statement.voided":
            sid = data["statement_id"]
            row = self.conn.execute("SELECT voided FROM statements WHERE statement_id=?", (sid,)).fetchone()
            if not row:
                raise LedgerError("unknown statement %s" % sid)
            if row[0]:
                raise LedgerError("statement %s is already voided" % sid)
            rows = self.conn.execute(
                "SELECT transaction_id FROM statement_transactions WHERE statement_id=? AND transaction_id NOT IN "
                "(SELECT transaction_id FROM statement_transactions WHERE statement_id != ?)",
                (sid, sid),
            ).fetchall()
            orphan_ids = [r[0] for r in rows]
            for tid in orphan_ids:
                active = self.conn.execute(
                    "SELECT match_id FROM matches WHERE status IN ('proposed','confirmed') AND "
                    "(transaction_id=? OR counterpart_transaction_id=?)",
                    (tid, tid),
                ).fetchone()
                if active:
                    raise LedgerError(
                        "cannot void statement %s: transaction %s has active match %s" % (sid, tid, active[0])
                    )
            self.conn.execute("DELETE FROM statement_transactions WHERE statement_id=?", (sid,))
            self.conn.execute("UPDATE statements SET voided=1 WHERE statement_id=?", (sid,))
            for tid in orphan_ids:
                remaining = self.conn.execute(
                    "SELECT 1 FROM statement_transactions WHERE transaction_id=?", (tid,)
                ).fetchone()
                if not remaining:
                    self.conn.execute("DELETE FROM transactions WHERE transaction_id=?", (tid,))
        elif etype == "voucher.created":
            try:
                self.conn.execute(
                    "INSERT INTO vouchers(voucher_id,kind,issuer,number,issued_on,due_on,amount_cents,"
                    "currency,settlement,category,case_id,source_path,source_sha256) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        data["voucher_id"],
                        data["kind"],
                        data["issuer"],
                        data["number"],
                        data["issued_on"],
                        data.get("due_on"),
                        data["amount_cents"],
                        data["currency"],
                        data["settlement"],
                        data.get("category"),
                        data.get("case_id"),
                        data["source_path"],
                        data["source_sha256"],
                    ),
                )
            except sqlite3.IntegrityError:
                raise LedgerError("duplicate voucher_id %s" % data["voucher_id"])
            for idx, line in enumerate(data.get("lines") or []):
                self.conn.execute(
                    "INSERT INTO voucher_lines(voucher_id,line_no,description,service,amount_cents,"
                    "covered_amount_cents,deductible_cents) VALUES (?,?,?,?,?,?,?)",
                    (
                        data["voucher_id"],
                        line.get("line_no", idx + 1),
                        line["description"],
                        line.get("service"),
                        line["amount_cents"],
                        line.get("covered_amount_cents"),
                        line.get("deductible_cents"),
                    ),
                )
        elif etype == "voucher.voided":
            vid = data["voucher_id"]
            row = self.conn.execute("SELECT voided FROM vouchers WHERE voucher_id=?", (vid,)).fetchone()
            if not row:
                raise LedgerError("unknown voucher %s" % vid)
            if row[0]:
                raise LedgerError("voucher %s is already voided" % vid)
            active = self.conn.execute(
                "SELECT match_id FROM matches WHERE voucher_id=? AND status IN ('proposed','confirmed')",
                (vid,),
            ).fetchone()
            if active:
                raise LedgerError("cannot void voucher %s: active match %s" % (vid, active[0]))
            self.conn.execute("UPDATE vouchers SET voided=1 WHERE voucher_id=?", (vid,))
        elif etype == "match.proposed":
            mid = data["match_id"]
            if self.conn.execute("SELECT 1 FROM matches WHERE match_id=?", (mid,)).fetchone():
                raise LedgerError("duplicate match_id %s" % mid)
            kind = data["kind"]
            amt = data["amount_cents"]
            tx_id = data["transaction_id"]
            tx = self.conn.execute(
                "SELECT amount_cents, account_id FROM transactions WHERE transaction_id=?", (tx_id,)
            ).fetchone()
            if not tx:
                raise LedgerError("unknown transaction %s" % tx_id)
            tx_amt, tx_acct = tx[0], tx[1]
            if kind == "payment":
                vid = data["voucher_id"]
                v = self.conn.execute(
                    "SELECT amount_cents, settlement, voided FROM vouchers WHERE voucher_id=?", (vid,)
                ).fetchone()
                if not v:
                    raise LedgerError("unknown voucher %s" % vid)
                if v[2]:
                    raise LedgerError("voucher %s is voided" % vid)
                if v[1] != "bank" or v[0] == 0:
                    raise LedgerError("voucher %s is not bank-matchable" % vid)
                if (tx_amt > 0 and v[0] > 0) or (tx_amt < 0 and v[0] < 0):
                    raise LedgerError("payment match signs must be opposite")
                if tx_amt == 0:
                    raise LedgerError("zero-amount transaction cannot be matched")
                if self.active_match_pair_exists("payment", vid + "|" + tx_id):
                    raise LedgerError("active match already exists for voucher %s and transaction %s" % (vid, tx_id))
                v_pending = self._pending_sum_for_voucher(vid)
                t_pending = self._pending_sum_for_tx(tx_id)
                if v_pending + amt > abs(v[0]):
                    raise LedgerError("match exceeds voucher remaining amount")
                if t_pending + amt > abs(tx_amt):
                    raise LedgerError("match exceeds transaction remaining amount")
            else:
                cp_id = data["counterpart_transaction_id"]
                if cp_id == tx_id:
                    raise LedgerError("transaction cannot be matched with itself")
                cp = self.conn.execute(
                    "SELECT amount_cents, account_id FROM transactions WHERE transaction_id=?", (cp_id,)
                ).fetchone()
                if not cp:
                    raise LedgerError("unknown counterpart transaction %s" % cp_id)
                cp_amt, cp_acct = cp[0], cp[1]
                if kind == "internal_transfer" and tx_acct == cp_acct:
                    raise LedgerError("internal_transfer requires different accounts")
                if (tx_amt > 0 and cp_amt > 0) or (tx_amt < 0 and cp_amt < 0) or tx_amt == 0 or cp_amt == 0:
                    raise LedgerError("%s match requires opposite non-zero signs" % kind)
                a, b = sorted([tx_id, cp_id])
                if self.active_match_pair_exists(kind, a + "|" + b):
                    raise LedgerError("active %s match already exists for pair %s / %s" % (kind, a, b))
                if self._pending_sum_for_tx(tx_id) + amt > abs(tx_amt) or self._pending_sum_for_tx(cp_id) + amt > abs(cp_amt):
                    raise LedgerError("match exceeds transaction remaining amount")
            self.conn.execute(
                "INSERT INTO matches(match_id,kind,voucher_id,transaction_id,counterpart_transaction_id,"
                "amount_cents,status,reason) VALUES (?,?,?,?,?,?,?,?)",
                (
                    mid,
                    kind,
                    data.get("voucher_id"),
                    tx_id,
                    data.get("counterpart_transaction_id"),
                    amt,
                    "proposed",
                    data["reason"],
                ),
            )
        elif etype in ("match.confirmed", "match.rejected", "match.reverted"):
            mid = data["match_id"]
            row = self.conn.execute("SELECT status, kind, voucher_id, transaction_id, counterpart_transaction_id, amount_cents FROM matches WHERE match_id=?", (mid,)).fetchone()
            if not row:
                raise LedgerError("unknown match %s" % mid)
            status, kind, voucher_id, tx_id, cp_id, amt = row
            if etype == "match.confirmed":
                if status != "proposed":
                    raise LedgerError("cannot confirm match in status %s" % status)
                new_status = "confirmed"
            elif etype == "match.rejected":
                if status != "proposed":
                    raise LedgerError("cannot reject match in status %s" % status)
                new_status = "rejected"
            else:
                if status != "confirmed":
                    raise LedgerError("cannot revert match in status %s" % status)
                new_status = "reverted"
            self.conn.execute("UPDATE matches SET status=? WHERE match_id=?", (new_status, mid))
            if new_status == "confirmed":
                if kind == "payment":
                    v = self.conn.execute("SELECT amount_cents FROM vouchers WHERE voucher_id=?", (voucher_id,)).fetchone()
                    if v and self._confirmed_sum_for_voucher(voucher_id) > abs(v[0]):
                        raise LedgerError("confirmed matches exceed voucher amount")
                tx_row = self.conn.execute("SELECT amount_cents FROM transactions WHERE transaction_id=?", (tx_id,)).fetchone()
                if tx_row and self._confirmed_sum_for_tx(tx_id) > abs(tx_row[0]):
                    raise LedgerError("confirmed matches exceed transaction amount")
                if cp_id:
                    cp_row = self.conn.execute("SELECT amount_cents FROM transactions WHERE transaction_id=?", (cp_id,)).fetchone()
                    if cp_row and self._confirmed_sum_for_tx(cp_id) > abs(cp_row[0]):
                        raise LedgerError("confirmed matches exceed counterpart transaction amount")
        else:
            raise LedgerError("unknown event type %s" % etype)


# ---------------------------------------------------------------------------
# Whole-journal validation and lint
# ---------------------------------------------------------------------------


def _parse_event_ts(value: str) -> Optional[_dt.datetime]:
    try:
        return _dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None


def replay_events(events: List[Dict[str, Any]], conn: Optional[sqlite3.Connection] = None) -> Tuple[Optional[Store], List[str]]:
    own = conn is None
    if conn is None:
        conn = sqlite3.connect(":memory:")
    store = Store(conn)
    errors: List[str] = []
    prev_ts: Optional[_dt.datetime] = None
    for idx, event in enumerate(events, 1):
        ev_errors = validate_event_schema(event)
        if ev_errors:
            errors.extend("event %d: %s" % (idx, e) for e in ev_errors)
            continue
        if isinstance(event.get("ts"), str):
            ts = _parse_event_ts(event["ts"])
            if ts is not None and ts.tzinfo is not None:
                if prev_ts is not None and ts < prev_ts:
                    errors.append("event %d: timestamp precedes previous event" % idx)
                prev_ts = ts
        try:
            with conn:
                store.apply(event)
        except LedgerError as exc:
            errors.append("event %d (%s): %s" % (idx, event.get("type"), exc))
    if errors:
        if own:
            conn.close()
        return None, errors
    return store, errors


def _check_store_invariants(store: Store) -> List[str]:
    errors: List[str] = []
    cur = store.conn.cursor()
    # Voucher line invariants
    for row in cur.execute(
        "SELECT v.voucher_id, v.kind, v.settlement, v.amount_cents, COUNT(l.line_no), "
        "COALESCE(SUM(l.amount_cents),0), COALESCE(SUM(COALESCE(l.covered_amount_cents,0)),0) "
        "FROM vouchers v LEFT JOIN voucher_lines l ON l.voucher_id=v.voucher_id GROUP BY v.voucher_id"
    ):
        vid, kind, settlement, amount, n_lines, sum_amount, sum_covered = row
        if n_lines:
            if kind == "benefit_statement":
                if settlement == "bank" and sum_covered != abs(amount):
                    errors.append("voucher %s: benefit_statement covered lines do not sum to abs(amount)" % vid)
            elif settlement == "bank":
                if sum_amount != abs(amount):
                    errors.append("voucher %s: line amounts do not sum to abs(voucher.amount_cents)" % vid)
    # Voucher line internal arithmetic
    for row in cur.execute(
        "SELECT voucher_id, line_no, amount_cents, covered_amount_cents, deductible_cents "
        "FROM voucher_lines WHERE covered_amount_cents IS NOT NULL AND deductible_cents IS NOT NULL"
    ):
        vid, ln, amount, covered, deductible = row
        if covered + deductible != amount:
            errors.append("voucher %s line %s: covered + deductible != amount" % (vid, ln))
    return errors


def validate_event_sequence(events: List[Dict[str, Any]]) -> List[str]:
    store, errors = replay_events(events)
    if errors or store is None:
        return errors
    errors = _check_store_invariants(store)
    store.conn.close()
    return errors


def _parse_frontmatter_fields(text: str) -> Dict[str, str]:
    if not text.startswith("---"):
        return {}
    lines = text.splitlines()
    result: Dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            result[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return result


def validate_mapping_file(mapping_path: str) -> List[str]:
    errors: List[str] = []
    if not os.path.exists(mapping_path):
        return errors
    try:
        with open(mapping_path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
    except Exception as exc:
        return ["import mapping is not valid JSON: %s" % exc]
    profiles = doc.get("profiles") if isinstance(doc, dict) else None
    if not isinstance(profiles, dict):
        return ["import mapping must contain a 'profiles' object"]
    for pname, profile in profiles.items():
        if not isinstance(profile, dict):
            errors.append("profile %s is not an object" % pname)
            continue
        for key in profile:
            if key not in PROFILE_KEYS:
                errors.append("profile %s has unknown key %r" % (pname, key))
        columns = profile.get("columns")
        if not isinstance(columns, dict):
            errors.append("profile %s missing columns object" % pname)
            continue
        targets = set(columns.keys())
        for target in targets:
            if target not in MAPPING_TARGETS:
                errors.append("profile %s maps unknown target %r" % (pname, target))
        for req in REQUIRED_MAPPING_TARGETS:
            if req not in targets:
                errors.append("profile %s missing required target %r" % (pname, req))
        if profile.get("row_order") not in (None, "ascending", "descending"):
            errors.append("profile %s row_order must be ascending or descending" % pname)
        if not isinstance(profile.get("encoding", ["utf-8-sig"]), list):
            errors.append("profile %s encoding must be a list" % pname)
        if "allow_extra_columns" in profile and not isinstance(profile.get("allow_extra_columns"), bool):
            errors.append("profile %s allow_extra_columns must be a boolean" % pname)
    return errors


def check_event_provenance(
    project_root: str,
    event: Dict[str, Any],
    idx: int = 0,
    archive_root: Optional[str] = None,
    voided_ids: Optional[set] = None,
) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(event, dict):
        return errors, warnings
    prefix = ("event %d: " % idx) if idx else "candidate event: "
    etype = event.get("type")
    data = event.get("data") or {}
    voided_ids = voided_ids or set()
    if etype == "voucher.created" and data.get("voucher_id") in voided_ids:
        return errors, warnings
    if etype == "statement.imported" and data.get("statement_id") in voided_ids:
        return errors, warnings
    if etype == "voucher.created":
        sp = data.get("source_path")
        expected = data.get("source_sha256")
        if isinstance(sp, str) and isinstance(expected, str):
            if not _safe_relative_path(sp):
                errors.append(prefix + "voucher source_path escapes vault: %s" % sp)
            else:
                full = os.path.join(project_root, os.path.normpath(sp))
                real_root = os.path.realpath(project_root)
                real_full = os.path.realpath(full)
                try:
                    inside = os.path.commonpath([real_root, real_full]) == real_root
                except ValueError:
                    inside = False
                if not inside:
                    errors.append(prefix + "voucher source_path escapes vault: %s" % sp)
                elif not os.path.isfile(full):
                    errors.append(prefix + "voucher source note missing: %s" % sp)
                else:
                    try:
                        actual = sha256_file(full)
                    except OSError as exc:
                        errors.append(prefix + "cannot read source note: %s" % exc)
                    else:
                        if actual != expected:
                            errors.append(prefix + "voucher source_sha256 mismatch for %s" % sp)
                    try:
                        with open(full, "r", encoding="utf-8") as note_fh:
                            fm = _parse_frontmatter_fields(note_fh.read())
                    except Exception:
                        fm = {}
                    if "source" not in fm or "sha256" not in fm:
                        errors.append(prefix + "source note %s lacks source: or sha256: frontmatter" % sp)
    if etype == "statement.imported":
        op = data.get("original_path")
        if isinstance(op, str) and "/ledger/" not in op.replace("\\", "/"):
            warnings.append(prefix + "statement original_path does not follow <project>/ledger/ convention: %s" % op)
        if archive_root:
            if not os.path.isdir(archive_root):
                warnings.append("archive root not available: %s" % archive_root)
            elif isinstance(op, str):
                if not _safe_relative_path(op):
                    errors.append(prefix + "statement original_path escapes archive: %s" % op)
                else:
                    real_arch = os.path.realpath(archive_root)
                    full = os.path.realpath(os.path.join(os.path.abspath(archive_root), op))
                    try:
                        inside = os.path.commonpath([real_arch, full]) == real_arch
                    except ValueError:
                        inside = False
                    if not inside:
                        errors.append(prefix + "statement original_path escapes archive: %s" % op)
                    elif not os.path.isfile(full):
                        errors.append(prefix + "statement original missing under archive root: %s" % op)
                    else:
                        expected = data.get("original_sha256")
                        try:
                            actual = sha256_file(full)
                        except OSError as exc:
                            errors.append(prefix + "cannot read statement original: %s" % exc)
                        else:
                            if actual != expected:
                                errors.append(prefix + "statement original_sha256 mismatch for %s" % op)
        else:
            warnings.append("archive root not configured; statement original hash checks skipped")
    return errors, warnings


def lint_project(project_root: str, archive_root: Optional[str] = None) -> Tuple[List[str], List[str]]:
    project_root = os.path.abspath(project_root)
    archive_root = archive_root or os.environ.get("LEDGER_ARCHIVE_ROOT")
    journal_path = os.path.join(project_root, "ledger", "journal.jsonl")
    mapping_path = os.path.join(project_root, "ledger", "import.json")
    errors: List[str] = []
    warnings: List[str] = []
    try:
        events = read_journal(journal_path)
    except LedgerError as exc:
        return [str(exc)], warnings
    store, seq_errors = replay_events(events)
    errors.extend(seq_errors)
    if store is not None:
        errors.extend(_check_store_invariants(store))
        for issuer, number, count in store.conn.execute(
            "SELECT issuer, number, COUNT(*) FROM vouchers WHERE voided=0 AND number != '' "
            "GROUP BY issuer, number HAVING COUNT(*) > 1"
        ):
            warnings.append("duplicate active voucher %s / %s (%d)" % (issuer, number, count))
        store.conn.close()
    errors.extend(validate_mapping_file(mapping_path))
    voided_ids = set()
    for event in events:
        if not isinstance(event, dict):
            continue
        data = event.get("data") or {}
        if event.get("type") == "voucher.voided":
            voided_ids.add(data.get("voucher_id"))
        elif event.get("type") == "statement.voided":
            voided_ids.add(data.get("statement_id"))
    for idx, event in enumerate(events, 1):
        pe, pw = check_event_provenance(project_root, event, idx, archive_root, voided_ids=voided_ids)
        errors.extend(pe)
        warnings.extend(pw)
    # Deduplicate repeated global warnings (e.g. missing archive root per statement).
    seen_warnings = set()
    unique_warnings = []
    for warning in warnings:
        if warning not in seen_warnings:
            seen_warnings.add(warning)
            unique_warnings.append(warning)
    return errors, unique_warnings


def rebuild_db(project_root: str, full: bool = False, archive_root: Optional[str] = None) -> List[str]:
    project_root = os.path.abspath(project_root)
    journal_path = os.path.join(project_root, "ledger", "journal.jsonl")
    db_path = os.path.join(project_root, "ledger", "ledger.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    events = read_journal(journal_path)
    errors, warnings = lint_project(project_root, archive_root=archive_root)
    if errors:
        raise LedgerError("journal validation failed: " + "; ".join(errors[:5]))
    db_exists = os.path.exists(db_path)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA busy_timeout = 5000")
    store = Store(conn)
    start_index = 0
    need_full = bool(full or not db_exists)
    if not need_full:
        schema_ver = store.get_meta("schema_version")
        last_id = store.get_meta("last_event_id")
        if schema_ver != str(SCHEMA_VERSION):
            need_full = True
        elif events and last_id:
            ids = [ev.get("id") for ev in events]
            if last_id in ids:
                start_index = ids.index(last_id) + 1
            else:
                need_full = True
        elif events and not last_id:
            need_full = True
        elif not events and last_id:
            need_full = True
    if need_full:
        for view in (
            "v_account",
            "v_statement",
            "v_transaction",
            "v_voucher",
            "v_voucher_line",
            "v_match",
            "v_open_voucher",
            "v_unmatched_transaction",
        ):
            conn.execute("DROP VIEW IF EXISTS %s" % view)
        for table in (
            "matches",
            "voucher_lines",
            "vouchers",
            "statement_transactions",
            "transactions",
            "statements",
            "accounts",
            "meta",
        ):
            conn.execute("DROP TABLE IF EXISTS %s" % table)
        conn.commit()
        store = Store(conn)
    with conn:
        for event in events[start_index:]:
            store.apply(event)
        store.set_meta("schema_version", str(SCHEMA_VERSION))
        if events:
            store.set_meta("last_event_id", events[-1]["id"])
    conn.close()
    return warnings


# ---------------------------------------------------------------------------
# Import engine
# ---------------------------------------------------------------------------


def load_mapping(mapping_path: str) -> Dict[str, Any]:
    if not os.path.exists(mapping_path):
        raise LedgerError("missing import mapping: %s" % mapping_path)
    try:
        with open(mapping_path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
    except Exception as exc:
        raise LedgerError("import mapping is not valid JSON: %s" % exc)
    errors = validate_mapping_file(mapping_path)
    if errors:
        raise LedgerError("; ".join(errors))
    return doc.get("profiles", {})


def _decode_text(raw: bytes, encodings: List[str]) -> str:
    last_err: Optional[Exception] = None
    for enc in encodings:
        try:
            return raw.decode(enc)
        except Exception as exc:  # pragma: no cover - fallback path
            last_err = exc
    raise LedgerError("cannot decode file with encodings %s: %s" % (encodings, last_err))


def _next_id(events: List[Dict[str, Any]], prefix: str, width: int) -> str:
    max_n = 0
    etype_map = {"A": "account.created", "S": "statement.imported", "V": "voucher.created", "M": "match.proposed"}
    for ev in events:
        if ev.get("type") != etype_map.get(prefix):
            continue
        data = ev.get("data") or {}
        key = {
            "A": "account_id",
            "S": "statement_id",
            "V": "voucher_id",
            "M": "match_id",
        }[prefix]
        val = data.get(key, "")
        if isinstance(val, str) and val.startswith(prefix + "-"):
            try:
                max_n = max(max_n, int(val.split("-", 1)[1]))
            except ValueError:
                pass
    return "%s-%0*d" % (prefix, width, max_n + 1)


def next_account_id(events: List[Dict[str, Any]]) -> str:
    return _next_id(events, "A", 3)


def next_statement_id(events: List[Dict[str, Any]]) -> str:
    return _next_id(events, "S", 4)


def next_voucher_id(events: List[Dict[str, Any]]) -> str:
    return _next_id(events, "V", 4)


def next_match_id(events: List[Dict[str, Any]]) -> str:
    return _next_id(events, "M", 4)


def _read_csv_rows(text: str, delimiter: str) -> List[List[str]]:
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    return [row for row in reader]


BALANCE_COLUMNS = ["as_of", "account_id", "kind", "balance_eur", "source"]
BALANCE_KINDS = ("opening", "snapshot")


def balances_path(project_root: str) -> str:
    return os.path.join(project_root, "ledger", "balances.csv")


def read_balances(project_root: str) -> List[Dict[str, Any]]:
    """Read ledger/balances.csv (semicolon or comma separated)."""
    path = balances_path(project_root)
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        text = fh.read()
    if not text.strip():
        return []
    first = text.splitlines()[0]
    delimiter = ";" if ";" in first else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if reader.fieldnames != BALANCE_COLUMNS:
        raise LedgerError(
            "balances.csv header must be %s (got %s)" % (BALANCE_COLUMNS, reader.fieldnames)
        )
    rows = []
    for lineno, raw in enumerate(reader, 2):
        if raw.get(None):
            raise LedgerError("balances.csv line %d: unexpected extra columns" % lineno)
        as_of = (raw.get("as_of") or "").strip()
        account_id = (raw.get("account_id") or "").strip()
        kind = (raw.get("kind") or "").strip()
        amount = (raw.get("balance_eur") or "").strip()
        source = (raw.get("source") or "").strip()
        if not as_of or not account_id or not kind or not amount or not source:
            raise LedgerError("balances.csv line %d: all columns are required" % lineno)
        parse_iso_date(as_of, "as_of")
        if kind not in BALANCE_KINDS:
            raise LedgerError("balances.csv line %d: kind must be opening or snapshot" % lineno)
        if not re.match(r"^A-\d{3}$", account_id):
            raise LedgerError("balances.csv line %d: invalid account_id %s" % (lineno, account_id))
        try:
            cents = parse_amount_arg(amount)
        except LedgerError as exc:
            raise LedgerError("balances.csv line %d: %s" % (lineno, exc))
        rows.append(
            {
                "as_of": as_of,
                "account_id": account_id,
                "kind": kind,
                "balance_cents": cents,
                "source": source,
            }
        )
    return rows


def write_balances(project_root: str, rows: List[Dict[str, Any]]) -> None:
    path = balances_path(project_root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter=";", lineterminator="\n")
        writer.writerow(BALANCE_COLUMNS)
        for row in rows:
            writer.writerow(
                [
                    row["as_of"],
                    row["account_id"],
                    row["kind"],
                    fmt_eur(row["balance_cents"]),
                    row["source"],
                ]
            )


def _ledger_state(events: List[Dict[str, Any]]):
    accounts = []
    voided_statements = set()
    for ev in events:
        if ev.get("type") == "account.created":
            accounts.append(ev.get("data") or {})
        elif ev.get("type") == "statement.voided":
            voided_statements.add((ev.get("data") or {}).get("statement_id"))
    statements = []
    for ev in events:
        if ev.get("type") == "statement.imported":
            data = ev.get("data") or {}
            if data.get("statement_id") not in voided_statements:
                statements.append(data)
    tx_by_id: Dict[str, Dict[str, Any]] = {}
    for stmt in statements:
        for tx in stmt.get("transactions") or []:
            tx_by_id.setdefault(tx["transaction_id"], tx)
    return accounts, statements, list(tx_by_id.values())


def derive_balances(project_root: str) -> Dict[str, Any]:
    """Populate missing opening anchors and statement snapshot rows in balances.csv."""
    journal = os.path.join(project_root, "ledger", "journal.jsonl")
    events = read_journal(journal)
    accounts, statements, transactions = _ledger_state(events)
    rows = read_balances(project_root)
    added = []
    existing_keys = {(r["account_id"], r["kind"], r["as_of"]) for r in rows}
    by_account = {a["account_id"]: a for a in accounts}
    tx_by_account: Dict[str, List[Dict[str, Any]]] = {}
    for tx in transactions:
        tx_by_account.setdefault(tx["account_id"], []).append(tx)
    for account_id in sorted(by_account):
        acct_stmts = sorted(
            [s for s in statements if s.get("account_id") == account_id],
            key=lambda s: (s.get("period_from", ""), s.get("statement_id", "")),
        )
        acct_snaps = sorted(
            [r for r in rows if r["account_id"] == account_id and r["kind"] == "snapshot"],
            key=lambda r: r["as_of"],
        )
        openings = [r for r in rows if r["account_id"] == account_id and r["kind"] == "opening"]
        if acct_stmts:
            first = acct_stmts[0]
            desired = {
                "as_of": first["period_from"],
                "account_id": account_id,
                "kind": "opening",
                "balance_cents": int(first["opening_balance_cents"]),
                "source": "statement %s opening" % first["statement_id"],
            }
            if not openings:
                rows.append(desired)
                added.append(desired)
                existing_keys.add((account_id, "opening", desired["as_of"]))
            elif len(openings) == 1 and (
                openings[0]["source"].startswith("derived:")
                or (
                    openings[0]["source"].startswith("statement ")
                    and first["period_from"] < openings[0]["as_of"]
                )
            ):
                # Replace a derived snapshot-only anchor, or a later statement
                # anchor when an older historical statement is imported later.
                old_key = (account_id, "opening", openings[0]["as_of"])
                existing_keys.discard(old_key)
                idx = rows.index(openings[0])
                rows[idx] = desired
                added.append(desired)
                existing_keys.add((account_id, "opening", desired["as_of"]))
        elif not openings and acct_snaps:
            snap = acct_snaps[0]
            txs = [t for t in tx_by_account.get(account_id, []) if t["booked_on"] <= snap["as_of"]]
            opening = int(snap["balance_cents"]) - sum(int(t["amount_cents"]) for t in txs)
            row = {
                "as_of": snap["as_of"],
                "account_id": account_id,
                "kind": "opening",
                "balance_cents": opening,
                "source": "derived: snapshot %s minus transactions" % snap["as_of"],
            }
            rows.append(row)
            added.append(row)
            existing_keys.add((account_id, "opening", row["as_of"]))
        for stmt in acct_stmts:
            close_date = stmt["period_to"]
            key = (account_id, "snapshot", close_date)
            if key in existing_keys:
                # Do not overwrite an existing manual snapshot at the same date.
                continue
            row = {
                "as_of": close_date,
                "account_id": account_id,
                "kind": "snapshot",
                "balance_cents": int(stmt["closing_balance_cents"]),
                "source": "statement %s closing" % stmt["statement_id"],
            }
            rows.append(row)
            added.append(row)
            existing_keys.add(key)
    if added:
        write_balances(project_root, rows)
    return {"added": added, "rows": len(rows), "written": bool(added)}


def add_balance_row(
    project_root: str, account_id: str, kind: str, as_of: str, amount: str, source: str
) -> Dict[str, Any]:
    journal = os.path.join(project_root, "ledger", "journal.jsonl")
    events = read_journal(journal)
    accounts = {a["account_id"] for a in _ledger_state(events)[0]}
    if account_id not in accounts:
        raise LedgerError("unknown account %s" % account_id)
    if kind not in BALANCE_KINDS:
        raise LedgerError("kind must be opening or snapshot")
    parse_iso_date(as_of, "as_of")
    cents = parse_amount_arg(amount)
    if not source or not source.strip():
        raise LedgerError("source is required")
    rows = read_balances(project_root)
    row = {
        "as_of": as_of,
        "account_id": account_id,
        "kind": kind,
        "balance_cents": cents,
        "source": source.strip(),
    }
    action = "created"
    for i, existing in enumerate(rows):
        same_key = (existing["account_id"], existing["kind"], existing["as_of"]) == (
            account_id,
            kind,
            as_of,
        )
        if kind == "opening" and existing["account_id"] == account_id and existing["kind"] == "opening":
            same_key = True
        if same_key:
            rows[i] = row
            action = "updated"
            break
    else:
        rows.append(row)
    write_balances(project_root, rows)
    return {"action": action, "row": row, "rows": len(rows)}


def compute_balance_report(project_root: str) -> Dict[str, Any]:
    """Check opening anchors and snapshots against the transaction journal."""
    journal = os.path.join(project_root, "ledger", "journal.jsonl")
    events = read_journal(journal)
    accounts, statements, transactions = _ledger_state(events)
    rows = read_balances(project_root)
    errors: List[str] = []
    warnings: List[str] = []
    if not os.path.isfile(balances_path(project_root)):
        errors.append("ledger/balances.csv is missing (run `ledger balance derive`)")
    opened_accounts = {r["account_id"] for r in rows if r["kind"] == "opening"}
    snap_accounts = {r["account_id"] for r in rows if r["kind"] == "snapshot"}
    registered_accounts = {a["account_id"] for a in accounts}
    for unknown in sorted((opened_accounts | snap_accounts) - registered_accounts):
        errors.append("balances.csv references unknown account %s" % unknown)
    account_ids = sorted(
        registered_accounts & ({t["account_id"] for t in transactions} | opened_accounts | snap_accounts)
    )
    result_accounts = []
    for account_id in account_ids:
        acct_rows = [r for r in rows if r["account_id"] == account_id]
        openings = [r for r in acct_rows if r["kind"] == "opening"]
        snapshots = sorted([r for r in acct_rows if r["kind"] == "snapshot"], key=lambda r: r["as_of"])
        txs = [t for t in transactions if t["account_id"] == account_id]
        initial_status = "ok"
        if len(openings) > 1:
            initial_status = "duplicate_opening"
            errors.append("account %s has multiple opening anchors in balances.csv" % account_id)
        elif not openings:
            initial_status = "missing_opening"
            errors.append(
                "account %s: missing opening anchor in ledger/balances.csv (run `ledger balance derive`)"
                % account_id
            )
        if not snapshots:
            if initial_status == "ok":
                initial_status = "missing_snapshot"
            errors.append("account %s: no snapshot row in ledger/balances.csv" % account_id)
        opening = openings[0] if openings else None
        account_report: Dict[str, Any] = {
            "account_id": account_id,
            "opening_as_of": opening["as_of"] if opening else None,
            "opening_source": opening["source"] if opening else None,
            "opening_cents": opening["balance_cents"] if opening else None,
            "opening_eur": fmt_eur(opening["balance_cents"]) if opening else None,
            "transaction_count": len(txs),
            "transaction_sum_cents": sum(int(t["amount_cents"]) for t in txs),
            "snapshots_checked": 0,
            "latest_snapshot": None,
            "status": initial_status,
        }
        if opening is not None:
            before = [t for t in txs if t["booked_on"] < opening["as_of"]]
            if before:
                if account_report["status"] == "ok":
                    account_report["status"] = "transactions_before_opening"
                errors.append(
                    "account %s has %d transaction(s) before opening anchor %s"
                    % (account_id, len(before), opening["as_of"])
                )
            for snap in snapshots:
                tx_sum = sum(int(t["amount_cents"]) for t in txs if t["booked_on"] <= snap["as_of"])
                computed = int(opening["balance_cents"]) + tx_sum
                diff = computed - int(snap["balance_cents"])
                account_report["snapshots_checked"] += 1
                account_report["latest_snapshot"] = {
                    "as_of": snap["as_of"],
                    "balance_cents": snap["balance_cents"],
                    "balance_eur": fmt_eur(snap["balance_cents"]),
                    "computed_cents": computed,
                    "computed_eur": fmt_eur(computed),
                    "diff_cents": diff,
                    "diff_eur": fmt_eur(diff),
                }
                if diff != 0:
                    account_report["status"] = "mismatch"
                    errors.append(
                        "account %s snapshot %s: opening %s + transactions through %s = %s != snapshot %s (diff %s)"
                        % (
                            account_id,
                            snap["as_of"],
                            fmt_eur(opening["balance_cents"]),
                            snap["as_of"],
                            fmt_eur(computed),
                            fmt_eur(snap["balance_cents"]),
                            fmt_eur(diff),
                        )
                    )
            if txs and snapshots and max(t["booked_on"] for t in txs) > snapshots[-1]["as_of"]:
                warnings.append(
                    "account %s has transactions after the latest snapshot %s"
                    % (account_id, snapshots[-1]["as_of"])
                )
        result_accounts.append(account_report)
    return {"ok": not errors, "accounts": result_accounts, "errors": errors, "warnings": warnings}


def prepare_statement_event(
    events: List[Dict[str, Any]],
    profile_name: str,
    profiles: Dict[str, Any],
    source_file: str,
    original_path: str,
    opening_balance: Optional[str] = None,
    closing_balance: Optional[str] = None,
    actor: str = "agent:import",
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Read a CSV export, validate it, and build a statement.imported event.

    Returns (event, report).
    """
    if profile_name not in profiles:
        raise LedgerError("unknown import profile %r" % profile_name)
    profile = profiles[profile_name]
    columns = profile.get("columns", {})
    required_cols = [columns[t] for t in REQUIRED_MAPPING_TARGETS if t in columns]
    with open(source_file, "rb") as fh:
        raw = fh.read()
    digest = hashlib.sha256(raw).hexdigest()
    encodings = profile.get("encoding") or ["utf-8-sig"]
    text = _decode_text(raw, encodings)
    fmt = profile.get("format", "csv")
    if fmt != "csv":
        raise LedgerError("unsupported import format %r (v1 supports csv)" % fmt)
    rows = _read_csv_rows(text, profile.get("delimiter", ";"))
    if not rows:
        raise LedgerError("empty file: no header row")
    header = rows[0]
    data_rows = rows[1:]
    allow_extra = bool(profile.get("allow_extra_columns", False))
    normalized_rows = []
    extra_rows = 0
    for i, row in enumerate(data_rows, 2):
        if not row or all(cell == "" for cell in row):
            continue
        if len(row) != len(header):
            if allow_extra and len(row) > len(header):
                normalized_rows.append(row[: len(header)])
                extra_rows += 1
                continue
            raise LedgerError("line %d has %d fields but header has %d" % (i, len(row), len(header)))
        normalized_rows.append(row)
    if not normalized_rows:
        return {}, {"rows": 0, "warning": "header-only export skipped (0 rows)", "sha256": digest}
    idx = {name: header.index(name) for name in header}
    missing = [c for c in required_cols if c not in idx]
    if missing:
        raise LedgerError("missing required columns: %s" % ", ".join(missing))
    mapped_names = set(columns.values())
    ignore = set(profile.get("ignore") or [])
    unmapped = [h for h in header if h not in mapped_names and h not in ignore]
    def cell(row: List[str], target: str) -> Optional[str]:
        col = columns.get(target)
        if not col or col not in idx:
            return None
        val = row[idx[col]].strip()
        return val if val != "" else None
    decimal_sep = profile.get("decimal_separator", ",")
    thousands_sep = profile.get("thousands_separator", ".")
    date_formats = profile.get("source_date_formats") or ["%Y-%m-%d"]
    parsed_rows = []
    for lineno, row in enumerate(normalized_rows, 2):
        iban = (cell(row, "account_iban") or "").strip()
        if not iban:
            raise LedgerError("row %d: missing account IBAN" % lineno)
        booked = parse_source_date(cell(row, "booked_on") or "", date_formats).isoformat()
        valued_raw = cell(row, "valued_on")
        valued = parse_source_date(valued_raw, date_formats).isoformat() if valued_raw else booked
        amount_cents = parse_eur_to_cents(cell(row, "amount") or "", decimal_sep, thousands_sep)
        cur = cell(row, "currency") or "EUR"
        bal_raw = cell(row, "balance_after")
        balance_after = parse_eur_to_cents(bal_raw, decimal_sep, thousands_sep) if bal_raw is not None else None
        parsed_rows.append(
            {
                "account_iban": iban,
                "booked_on": booked,
                "valued_on": valued,
                "amount_cents": amount_cents,
                "currency": cur,
                "booking_text": cell(row, "booking_text") or "",
                "purpose": cell(row, "purpose") or "",
                "counterparty_name": cell(row, "counterparty_name"),
                "counterparty_iban": cell(row, "counterparty_iban") or "",
                "creditor_id": cell(row, "creditor_id"),
                "mandate_ref": cell(row, "mandate_ref"),
                "bank_category": cell(row, "bank_category"),
                "balance_after_cents": balance_after,
            }
        )
    # account lookup by IBAN
    ibans = set()
    for ev in events:
        if ev.get("type") == "account.created":
            d = ev.get("data") or {}
            ibans.add(d.get("iban"))
    for r in parsed_rows:
        if r["account_iban"] not in ibans:
            raise LedgerError("unknown account IBAN %s (register an account first)" % r["account_iban"])
    # all rows must share one account for one statement
    if len({r["account_iban"] for r in parsed_rows}) != 1:
        raise LedgerError("statement export mixes multiple accounts")
    account_id = next(
        d["account_id"] for ev in events if ev.get("type") == "account.created"
        for d in [ev.get("data") or {}] if d.get("iban") == parsed_rows[0]["account_iban"]
    )
    raw_order = profile.get("row_order", "ascending")
    if raw_order == "descending":
        # Bank exports are in reverse-chronological order; reverse the rows
        # so same-day rows keep their original running order.
        parsed_rows = list(reversed(parsed_rows))
    elif raw_order == "ascending":
        parsed_rows = parsed_rows
    else:
        raise LedgerError("unsupported row_order %r" % raw_order)
    # balance proof
    if all(r["balance_after_cents"] is not None for r in parsed_rows):
        bals = [r["balance_after_cents"] for r in parsed_rows]
        amounts = [r["amount_cents"] for r in parsed_rows]
        for i in range(1, len(parsed_rows)):
            if bals[i - 1] + amounts[i] != bals[i]:
                raise LedgerError(
                    "balance chain broken at chronological row %d: %d + %d != %d"
                    % (i, bals[i - 1], amounts[i], bals[i])
                )
        opening_cents = bals[0] - amounts[0]
        closing_cents = bals[-1]
    else:
        if opening_balance is None or closing_balance is None:
            raise LedgerError(
                "profile has no per-row balance_after; --opening-balance and --closing-balance are required"
            )
        opening_cents = parse_amount_arg(opening_balance)
        closing_cents = parse_amount_arg(closing_balance)
        amounts = [r["amount_cents"] for r in parsed_rows]
        if opening_cents + sum(amounts) != closing_cents:
            raise LedgerError("opening + sum(amounts) != closing")
    # build transactions with deterministic IDs
    occurrences: Dict[Tuple[Any, ...], int] = {}
    transactions = []
    for r in parsed_rows:
        key = (
            account_id,
            r["booked_on"],
            r["valued_on"],
            r["amount_cents"],
            r["booking_text"],
            r["purpose"],
            r["counterparty_iban"],
            r["balance_after_cents"],
        )
        occ = occurrences.get(key, 0)
        occurrences[key] = occ + 1
        tid = transaction_id_for(
            account_id,
            r["booked_on"],
            r["valued_on"],
            r["amount_cents"],
            r["booking_text"],
            r["purpose"],
            r["counterparty_iban"],
            r["balance_after_cents"],
            occ,
        )
        transactions.append(
            {
                "transaction_id": tid,
                "account_id": account_id,
                "booked_on": r["booked_on"],
                "valued_on": r["valued_on"],
                "amount_cents": r["amount_cents"],
                "currency": r["currency"],
                "booking_text": r["booking_text"],
                "purpose": r["purpose"],
                "counterparty_name": r["counterparty_name"],
                "counterparty_iban": r["counterparty_iban"],
                "creditor_id": r["creditor_id"],
                "mandate_ref": r["mandate_ref"],
                "bank_category": r["bank_category"],
                "balance_after_cents": r["balance_after_cents"],
            }
        )
    statement_id = next_statement_id(events)
    period_from = min(t["booked_on"] for t in transactions)
    period_to = max(t["booked_on"] for t in transactions)
    # Overlap guard: warn when an incoming row resembles an existing active
    # transaction (same date, amount, counterparty IBAN) but gets a new T-id,
    # which is what a cross-format re-import (CAMT vs CSV) produces.
    _accounts, _statements, existing_txs = _ledger_state(events)
    existing_ids = {et["transaction_id"] for et in existing_txs}

    def _norm_iban(value: Any) -> str:
        return re.sub(r"\s+", "", value or "").upper()

    existing_by_key: Dict[Tuple[Any, ...], List[str]] = {}
    for et in existing_txs:
        ekey = (et["account_id"], et["booked_on"], et["amount_cents"], _norm_iban(et.get("counterparty_iban")))
        existing_by_key.setdefault(ekey, []).append(et["transaction_id"])
    overlap_warnings = []
    for t in transactions:
        if t["transaction_id"] in existing_ids:
            continue
        key = (t["account_id"], t["booked_on"], t["amount_cents"], _norm_iban(t.get("counterparty_iban")))
        for old_tid in existing_by_key.get(key, []):
            if old_tid != t["transaction_id"]:
                overlap_warnings.append(
                    {
                        "incoming_transaction_id": t["transaction_id"],
                        "existing_transaction_id": old_tid,
                        "booked_on": t["booked_on"],
                        "amount_cents": t["amount_cents"],
                        "counterparty_iban": t.get("counterparty_iban") or "",
                    }
                )
    event = make_event(
        "statement.imported",
        {
            "statement_id": statement_id,
            "account_id": account_id,
            "period_from": period_from,
            "period_to": period_to,
            "opening_balance_cents": opening_cents,
            "closing_balance_cents": closing_cents,
            "currency": parsed_rows[0]["currency"],
            "original_path": original_path,
            "original_sha256": digest,
            "transactions": transactions,
        },
        actor,
    )
    report = {
        "profile": profile_name,
        "statement_id": statement_id,
        "account_id": account_id,
        "rows": len(transactions),
        "raw_sum_cents": sum(t["amount_cents"] for t in transactions),
        "opening_balance_cents": opening_cents,
        "closing_balance_cents": closing_cents,
        "sha256": digest,
        "unmapped_columns": unmapped,
        "extra_columns_ignored": extra_rows,
        "overlap_warnings": overlap_warnings,
    }
    return event, report
