#!/usr/bin/env python3
"""Stdlib unittest suite for the project-ledger companion skill."""

from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ledger_core as core  # noqa: E402
import ledger as cli  # noqa: E402

IBAN_A = "DE87201900030037085220"
IBAN_B = "DE65201900030537085211"

VOLKS_HEADER = [
    "Bezeichnung Auftragskonto",
    "IBAN Auftragskonto",
    "BIC Auftragskonto",
    "Bankname Auftragskonto",
    "Buchungstag",
    "Valutadatum",
    "Name Zahlungsbeteiligter",
    "IBAN Zahlungsbeteiligter",
    "BIC (SWIFT-Code) Zahlungsbeteiligter",
    "Buchungstext",
    "Verwendungszweck",
    "Betrag",
    "Waehrung",
    "Saldo nach Buchung",
    "Bemerkung",
    "Gekennzeichneter Umsatz",
    "Glaeubiger ID",
    "Mandatsreferenz",
]


def run_cli(root, *args, expect=None):
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = cli.main(["--root", root] + list(args))
    if expect is not None and rc != expect:
        raise AssertionError(
            "CLI expected rc=%s got %s for %s\nstdout=%s\nstderr=%s"
            % (expect, rc, args, out.getvalue(), err.getvalue())
        )
    return rc, out.getvalue(), err.getvalue()


def write_profiles(root):
    profiles = {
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
                    "balance_after": "Saldo nach Buchung",
                },
                "ignore": [
                    "Bezeichnung Auftragskonto",
                    "BIC Auftragskonto",
                    "Bankname Auftragskonto",
                    "BIC (SWIFT-Code) Zahlungsbeteiligter",
                    "Bemerkung",
                ],
            },
            "second-csv": {
                "format": "csv",
                "delimiter": ",",
                "encoding": ["utf-8"],
                "decimal_separator": ".",
                "thousands_separator": "",
                "row_order": "ascending",
                "source_date_formats": ["%Y-%m-%d"],
                "columns": {
                    "account_iban": "Iban",
                    "booked_on": "Date",
                    "amount": "Amount",
                    "purpose": "Text",
                },
                "ignore": [],
            },
        }
    }
    with open(os.path.join(root, "ledger", "import.json"), "w", encoding="utf-8") as fh:
        json.dump(profiles, fh, indent=2)
        fh.write("\n")


def volks_rows_csv(rows):
    """rows: chronological list of dicts/5-tuples: date_ddmmyyyy, amount_str, balance_str, purpose, name, (iban_optional)."""
    lines = []
    header_row = [""] * len(VOLKS_HEADER)
    # write descending by reversing chronological list
    for row in reversed(rows):
        booked, amount, balance, purpose, name = row[:5]
        iban = row[5] if len(row) > 5 else IBAN_A
        vals = {h: "" for h in VOLKS_HEADER}
        vals["IBAN Auftragskonto"] = iban
        vals["Buchungstag"] = booked
        vals["Valutadatum"] = booked
        vals["Name Zahlungsbeteiligter"] = name
        vals["Buchungstext"] = "Lastschrift"
        vals["Verwendungszweck"] = purpose
        vals["Betrag"] = amount
        vals["Waehrung"] = "EUR"
        vals["Saldo nach Buchung"] = balance
        lines.append([vals[h] for h in VOLKS_HEADER])
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    writer.writerow(VOLKS_HEADER)
    for line in lines:
        writer.writerow(line)
    return buf.getvalue().encode("utf-8-sig")


def write_source_note(root, rel="sources/documents/test-note.md", body=None):
    full = os.path.join(root, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if body is None:
        body = '---\ndescription: "Test note"\nsource: "proj/test.pdf"\nsha256: "abc"\n---\n\nTest body\n'
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(body)
    return rel, core.sha256_file(full)


class LedgerTestBase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ledger-test-")
        run_cli(self.root, "init", expect=0)
        write_profiles(self.root)
        run_cli(
            self.root,
            "account",
            "add",
            "--name",
            "Giro",
            "--kind",
            "checking",
            "--institution",
            "Volksbank",
            "--iban",
            IBAN_A,
            "--owner",
            "Test",
            expect=0,
        )
        self.src_rel, self.src_sha = write_source_note(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def import_volks(self, rows, expect=0, extra=None):
        csv_path = os.path.join(self.root, "export.csv")
        with open(csv_path, "wb") as fh:
            fh.write(volks_rows_csv(rows))
        args = [
            "statement",
            "import",
            csv_path,
            "--profile",
            "volksbank-csv",
            "--original-path",
            "proj/ledger/20260122-volksbank-5220-2024-01-01_2024-12-31.csv",
        ]
        if extra:
            args.extend(extra)
        rc, out, err = run_cli(self.root, *args)
        if expect is not None:
            self.assertEqual(rc, expect, out + err)
        return out, err

    def add_voucher(self, kind="invoice", amount="100,00", settlement="bank", lines=None, extra=None, expect=0):
        args = [
            "voucher",
            "add",
            "--kind",
            kind,
            "--issuer",
            "ACME",
            "--number",
            "INV-1",
            "--issued-on",
            "2025-01-10",
            "--amount=" + amount,
            "--settlement",
            settlement,
            "--source-path",
            self.src_rel,
        ]
        if lines is not None:
            lpath = os.path.join(self.root, "lines.json")
            with open(lpath, "w", encoding="utf-8") as fh:
                json.dump(lines, fh)
            args.extend(["--lines-from-json", lpath])
        if extra:
            args.extend(extra)
        rc, out, err = run_cli(self.root, *args)
        if expect is not None:
            self.assertEqual(rc, expect, out + err)
        return rc, out, err

    def journal_events(self):
        return core.read_journal(os.path.join(self.root, "ledger", "journal.jsonl"))


class TestInitAndSchema(LedgerTestBase):
    def test_init_creates_layout_and_gitignore(self):
        self.assertTrue(os.path.exists(os.path.join(self.root, "ledger", "journal.jsonl")))
        self.assertTrue(os.path.exists(os.path.join(self.root, "ledger", "import.json")))
        with open(os.path.join(self.root, ".gitignore"), "r", encoding="utf-8") as fh:
            ignore = fh.read()
        self.assertIn("ledger/ledger.db", ignore)
        self.assertIn("ledger/ledger.db-*", ignore)

    def test_rebuild_and_views(self):
        run_cli(self.root, "rebuild", expect=0)
        db = os.path.join(self.root, "ledger", "ledger.db")
        self.assertTrue(os.path.exists(db))
        import sqlite3

        conn = sqlite3.connect(db)
        row = conn.execute("SELECT account_id, name FROM v_account").fetchone()
        self.assertEqual(row, ("A-001", "Giro"))
        conn.close()
        # incremental after new event
        run_cli(self.root, "rebuild", expect=0)
        run_cli(self.root, "rebuild", "--full", expect=0)

    def test_invalid_amount_and_json(self):
        run_cli(self.root, "voucher", "add", "--kind", "invoice", "--issuer", "X", "--number", "1",
                "--issued-on", "2025-01-01", "--amount", "abc", "--source-path", self.src_rel, expect=1)
        self.assertEqual(len(self.journal_events()), 1)  # only account.created

    def test_hooks_install(self):
        os.makedirs(os.path.join(self.root, ".git"))
        rc, out, err = run_cli(self.root, "hooks", "install", expect=0)
        hook = os.path.join(self.root, ".git", "hooks", "pre-commit")
        self.assertTrue(os.path.exists(hook))
        self.assertTrue(os.stat(hook).st_mode & stat.S_IXUSR)
        with open(hook, "r", encoding="utf-8") as fh:
            self.assertIn("lint", fh.read())


class TestStatementImport(LedgerTestBase):
    def test_import_descending_balance_chain_and_views(self):
        rows = [
            ("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter"),
            ("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse"),
        ]
        out, err = self.import_volks(rows)
        report = json.loads(out)
        self.assertEqual(report["rows"], 2)
        self.assertEqual(report["opening_balance_cents"], 100000)
        self.assertEqual(report["closing_balance_cents"], 95000)
        self.assertEqual(report["raw_sum_cents"], -5000)
        events = self.journal_events()
        stmt = [ev for ev in events if ev["type"] == "statement.imported"][0]["data"]
        self.assertEqual(len(stmt["transactions"]), 2)
        # chronological order: Jan 2 first
        self.assertEqual(stmt["transactions"][0]["booked_on"], "2025-01-02")
        self.assertRegex(stmt["transactions"][0]["transaction_id"], r"^T-[0-9a-f]{8}$")
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_transaction").fetchone()[0], 2)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_unmatched_transaction").fetchone()[0], 2)
        conn.close()
        errors, warnings = core.lint_project(self.root)
        self.assertEqual(errors, [])

    def test_overlapping_export_dedupes_transactions(self):
        rows1 = [
            ("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter"),
            ("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse"),
        ]
        self.import_volks(rows1)
        # second export covers only Jan 3; opening derived 900, closing 950
        self.import_volks([("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse")])
        events = self.journal_events()
        stmts = [ev for ev in events if ev["type"] == "statement.imported"]
        self.assertEqual(len(stmts), 2)
        self.assertEqual(
            stmts[0]["data"]["transactions"][1]["transaction_id"],
            stmts[1]["data"]["transactions"][0]["transaction_id"],
        )
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_transaction").fetchone()[0], 2)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM statement_transactions").fetchone()[0], 3)
        conn.close()

    def test_balance_chain_failure_aborts(self):
        rows = [
            ("02.01.2025", "-100,00", "901,00", "Miete", "Vermieter"),
            ("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse"),
        ]
        out, err = self.import_volks(rows, expect=1)
        self.assertIn("balance chain", err)
        self.assertEqual(len([e for e in self.journal_events() if e["type"] == "statement.imported"]), 0)

    def test_header_only_export_skipped(self):
        csv_path = os.path.join(self.root, "empty.csv")
        buf = io.StringIO()
        writer = csv.writer(buf, delimiter=";", lineterminator="\r\n")
        writer.writerow(VOLKS_HEADER)
        with open(csv_path, "wb") as fh:
            fh.write(buf.getvalue().encode("utf-8-sig"))
        rc, out, err = run_cli(
            self.root,
            "statement",
            "import",
            csv_path,
            "--profile",
            "volksbank-csv",
            "--original-path",
            "proj/ledger/empty.csv",
            expect=0,
        )
        report = json.loads(out)
        self.assertEqual(report["rows"], 0)
        self.assertIn("warning", report)
        self.assertEqual(len([e for e in self.journal_events() if e["type"] == "statement.imported"]), 0)

    def test_allow_extra_columns_profile_trims_overflow(self):
        with open(os.path.join(self.root, "ledger", "import.json"), "r", encoding="utf-8") as fh:
            profiles = json.load(fh)
        profiles["profiles"]["volksbank-legacy"] = dict(profiles["profiles"]["volksbank-csv"])
        profiles["profiles"]["volksbank-legacy"]["allow_extra_columns"] = True
        with open(os.path.join(self.root, "ledger", "import.json"), "w", encoding="utf-8") as fh:
            json.dump(profiles, fh)
        rows = [("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter")]
        text = volks_rows_csv(rows).decode("utf-8-sig").split("\r\n")
        text[1] = text[1] + ";EXTRA"
        csv_path = os.path.join(self.root, "overflow.csv")
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write("\r\n".join(text))
        rc, out, err = run_cli(
            self.root, "statement", "import", csv_path, "--profile", "volksbank-legacy",
            "--original-path", "proj/ledger/overflow.csv",
        )
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(json.loads(out)["extra_columns_ignored"], 1)

    def test_row_with_extra_field_aborts(self):
        rows = [("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter")]
        text = volks_rows_csv(rows).decode("utf-8-sig").replace("\r\n", "\r\nEXTRA;\r\n", 1)
        # inject extra field into the data line specifically
        lines = text.split("\r\n")
        lines[1] = lines[1] + ";EXTRA"
        csv_path = os.path.join(self.root, "bad.csv")
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write("\r\n".join(lines))
        rc, out, err = run_cli(
            self.root,
            "statement",
            "import",
            csv_path,
            "--profile",
            "volksbank-csv",
            "--original-path",
            "proj/ledger/bad.csv",
            expect=1,
        )
        self.assertIn("fields", err)

    def test_unknown_iban_aborts(self):
        rows = [("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter", "DE00000000000000000000")]
        out, err = self.import_volks(rows, expect=1)
        self.assertIn("unknown account IBAN", err)

    def test_profile_without_balance_requires_explicit_balances(self):
        csv_path = os.path.join(self.root, "second.csv")
        with open(csv_path, "w", encoding="utf-8") as fh:
            fh.write("Iban,Date,Amount,Text\n%s,2025-02-01,-10.50,Test\n" % IBAN_A)
        args = [
            "statement",
            "import",
            csv_path,
            "--profile",
            "second-csv",
            "--original-path",
            "proj/ledger/second.csv",
        ]
        rc, out, err = run_cli(self.root, *args)
        self.assertEqual(rc, 1)
        self.assertIn("opening-balance", err)
        rc, out, err = run_cli(
            self.root,
            *(args + ["--opening-balance", "100.00", "--closing-balance", "89.50"]),
        )
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(json.loads(out)["rows"], 1)

    def test_dry_run_does_not_append(self):
        rows = [("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter")]
        csv_path = os.path.join(self.root, "export.csv")
        with open(csv_path, "wb") as fh:
            fh.write(volks_rows_csv(rows))
        before = len(self.journal_events())
        rc, out, err = run_cli(
            self.root,
            "statement",
            "import",
            csv_path,
            "--profile",
            "volksbank-csv",
            "--original-path",
            "proj/ledger/export.csv",
            "--dry-run",
            expect=0,
        )
        self.assertIn("dry_run", json.loads(out))
        self.assertEqual(len(self.journal_events()), before)


class TestVouchers(LedgerTestBase):
    def test_invoice_and_lines_valid(self):
        lines = [{"description": "Pflege", "amount_cents": 10000}]
        self.add_voucher(kind="invoice", amount="100,00", lines=lines)
        vouchers = [e for e in self.journal_events() if e["type"] == "voucher.created"]
        self.assertEqual(len(vouchers), 1)
        self.assertEqual(vouchers[0]["data"]["voucher_id"], "V-0001")

    def test_line_sum_mismatch_rejected(self):
        lines = [{"description": "Pflege", "amount_cents": 9000}]
        rc, out, err = self.add_voucher(kind="invoice", amount="100,00", lines=lines, expect=1)
        self.assertIn("line amounts", err)

    def test_benefit_statement_partial_and_self_deductible(self):
        lines = [
            {"description": "Position 1", "amount_cents": 56827, "covered_amount_cents": 0, "deductible_cents": 56827},
            {"description": "Position 2", "amount_cents": 48100, "covered_amount_cents": 48100, "deductible_cents": 0},
        ]
        self.add_voucher(kind="benefit_statement", amount="-481,00", lines=lines)
        # positive benefit statement rejected
        self.add_voucher(kind="benefit_statement", amount="481,00", lines=lines, expect=1)

    def test_third_party_and_none_settlement_zero_amount(self):
        lines = [{"description": "Klinik", "amount_cents": 544522, "covered_amount_cents": 544522}]
        self.add_voucher(kind="benefit_statement", amount="0,00", settlement="third_party", lines=lines)
        self.add_voucher(kind="invoice", amount="0,00", settlement="none", lines=lines)
        self.add_voucher(kind="invoice", amount="10,00", settlement="third_party", expect=1)
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_open_voucher").fetchone()[0], 0)
        conn.close()

    def test_credit_note_negative(self):
        self.add_voucher(kind="credit_note", amount="-50,00")
        self.add_voucher(kind="credit_note", amount="50,00", expect=1)

    def test_source_hash_mismatch_rejected_by_lint(self):
        self.add_voucher()
        src = os.path.join(self.root, self.src_rel)
        with open(src, "a", encoding="utf-8") as fh:
            fh.write("\nchanged\n")
        errors, warnings = core.lint_project(self.root)
        self.assertTrue(any("sha256 mismatch" in e for e in errors), errors)
        # a voided voucher is historical and exempt from provenance checks
        run_cli(self.root, "voucher", "void", "V-0001", "--reason", "superseded", expect=0)
        errors, warnings = core.lint_project(self.root)
        self.assertEqual(errors, [])


class TestMatches(LedgerTestBase):
    def setUp(self):
        super().setUp()
        self.add_voucher(kind="invoice", amount="100,00")  # V-0001
        self.import_volks([("02.01.2025", "-100,00", "900,00", "Rechnung", "ACME")])

    def tx_id(self):
        stmt = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]
        return stmt["transactions"][0]["transaction_id"]

    def test_payment_partial_confirm_and_actor_gate(self):
        tid = self.tx_id()
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, "--amount", "60,00", expect=0)
        # agent cannot confirm
        rc, out, err = run_cli(self.root, "match", "confirm", "M-0001", "--actor", "agent:bot")
        self.assertEqual(rc, 1)
        self.assertIn("human:", err)
        run_cli(self.root, "match", "confirm", "M-0001", "--actor", "human:olaf", expect=0)
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        row = conn.execute("SELECT remaining_cents FROM v_open_voucher WHERE voucher_id='V-0001'").fetchone()
        self.assertEqual(row[0], 4000)
        # second partial proposal defaults to remaining 40
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=1)
        conn.close()

    def test_overmatch_rejected(self):
        tid = self.tx_id()
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, "--amount", "120,00")
        self.assertEqual(rc, 1)
        self.assertIn("exceeds", err)

    def test_sign_mismatch_rejected(self):
        # voucher invoice positive; credit transaction positive
        self.import_volks([("04.01.2025", "-50,00", "900,00", "x", "y"), ("05.01.2025", "25,00", "925,00", "credit", "z")])
        events = self.journal_events()
        stmts = [e for e in events if e["type"] == "statement.imported"]
        credit_tid = stmts[-1]["data"]["transactions"][1]["transaction_id"]
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", credit_tid)
        self.assertEqual(rc, 1)
        self.assertIn("opposite", err)

    def test_unmatched_view_and_scan(self):
        run_cli(self.root, "rebuild", expect=0)
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0001", expect=0)
        candidates = json.loads(out)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["transaction_id"], self.tx_id())
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_unmatched_transaction").fetchone()[0], 1)
        conn.close()


class TestTransferAndReversal(LedgerTestBase):
    def setUp(self):
        super().setUp()
        run_cli(self.root, "account", "add", "--name", "Karte", "--kind", "credit_card",
                "--institution", "Volksbank", "--iban", IBAN_B, "--owner", "Test", expect=0)

    def test_internal_transfer(self):
        # account A debit -50; account B credit +50
        self.import_volks([("02.01.2025", "-50,00", "950,00", "Umbuchung", "eigen")])
        self.import_volks(
            [("02.01.2025", "50,00", "1050,00", "Umbuchung", "eigen", IBAN_B)],
            extra=["--opening-balance", "1000,00", "--closing-balance", "1050,00"],
        )
        # second import uses profile volksbank which has balance_after; provide explicit? no, row has balance so opening derived.
        stmts = [e for e in self.journal_events() if e["type"] == "statement.imported"]
        t_a = next(t for t in stmts[0]["data"]["transactions"] if t["amount_cents"] < 0)["transaction_id"]
        t_b = next(t for t in stmts[1]["data"]["transactions"] if t["amount_cents"] > 0)["transaction_id"]
        run_cli(self.root, "match", "propose", "--kind", "internal_transfer", "--transaction", t_a,
                "--counterpart", t_b, "--reason", "own accounts", expect=0)
        run_cli(self.root, "match", "confirm", "M-0001", "--actor", "human:olaf", expect=0)
        # duplicate canonical pair rejected
        rc, out, err = run_cli(self.root, "match", "propose", "--kind", "internal_transfer",
                               "--transaction", t_b, "--counterpart", t_a)
        self.assertEqual(rc, 1)
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_unmatched_transaction").fetchone()[0], 0)
        conn.close()

    def test_reversal_duplicate_payment_and_refund(self):
        rows = [
            ("02.01.2025", "-1190,25", "809,75", "LAP-05", "Linara"),
            ("03.01.2025", "-1190,25", "-380,50", "LAP-05", "Linara"),
            ("04.01.2025", "1190,25", "809,75", "Rueckzahlung Doppelzahlung", "Linara"),
        ]
        self.import_volks(rows)
        txs = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]["transactions"]
        debits = [t["transaction_id"] for t in txs if t["amount_cents"] == -119025]
        credit = [t["transaction_id"] for t in txs if t["amount_cents"] == 119025][0]
        run_cli(self.root, "match", "propose", "--kind", "reversal", "--transaction", debits[1],
                "--counterpart", credit, "--reason", "refund duplicate", expect=0)
        run_cli(self.root, "match", "confirm", "M-0001", "--actor", "human:olaf", expect=0)
        rc, out, err = run_cli(self.root, "match", "propose", "--kind", "reversal",
                               "--transaction", credit, "--counterpart", debits[1])
        self.assertEqual(rc, 1)

    def test_match_state_machine(self):
        self.import_volks([("02.01.2025", "-10,00", "990,00", "x", "y")])
        tid = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]["transactions"][0]["transaction_id"]
        self.add_voucher(kind="invoice", amount="10,00")
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=0)
        run_cli(self.root, "match", "reject", "M-0001", "--actor", "human:olaf", "--reason", "wrong", expect=0)
        rc, out, err = run_cli(self.root, "match", "confirm", "M-0001", "--actor", "human:olaf")
        self.assertEqual(rc, 1)
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=0)
        run_cli(self.root, "match", "confirm", "M-0002", "--actor", "human:olaf", expect=0)
        run_cli(self.root, "match", "revert", "M-0002", "--actor", "human:olaf", "--reason", "fix", expect=0)


class TestVoidingAndProvenance(LedgerTestBase):
    def test_voucher_void_blocked_by_proposed_match(self):
        self.add_voucher(kind="invoice", amount="10,00")
        self.import_volks([("02.01.2025", "-10,00", "990,00", "x", "y")])
        tid = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]["transactions"][0]["transaction_id"]
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=0)
        rc, out, err = run_cli(self.root, "voucher", "void", "V-0001", "--reason", "mistake")
        self.assertEqual(rc, 1)
        run_cli(self.root, "match", "reject", "M-0001", "--actor", "human:olaf", "--reason", "void", expect=0)
        run_cli(self.root, "voucher", "void", "V-0001", "--reason", "mistake", expect=0)

    def test_statement_void_shared_transaction_survives(self):
        rows = [
            ("02.01.2025", "-100,00", "900,00", "Miete", "Vermieter"),
            ("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse"),
        ]
        self.import_volks(rows)
        self.import_volks([("03.01.2025", "50,00", "950,00", "Erstattung", "Kasse")])
        run_cli(self.root, "rebuild", expect=0)
        run_cli(self.root, "statement", "void", "S-0002", "--reason", "overlap no longer needed", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        # rebuild after void manually
        conn.close()
        run_cli(self.root, "rebuild", expect=0)
        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_transaction").fetchone()[0], 2)
        conn.close()

    def test_statement_void_blocked_by_confirmed_match(self):
        self.add_voucher(kind="invoice", amount="10,00")
        self.import_volks([("02.01.2025", "-10,00", "990,00", "x", "y")])
        tid = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]["transactions"][0]["transaction_id"]
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=0)
        run_cli(self.root, "match", "confirm", "M-0001", "--actor", "human:olaf", expect=0)
        rc, out, err = run_cli(self.root, "statement", "void", "S-0001", "--reason", "x")
        self.assertEqual(rc, 1)
        self.assertIn("active match", err)

    def test_archive_root_provenance(self):
        archive = os.path.join(self.root, "archive")
        os.makedirs(os.path.join(archive, "proj", "ledger"))
        rows = [("02.01.2025", "-10,00", "990,00", "x", "y")]
        data = volks_rows_csv(rows)
        orig_rel = "proj/ledger/20260122-volksbank.csv"
        orig_full = os.path.join(archive, orig_rel)
        with open(orig_full, "wb") as fh:
            fh.write(data)
        csv_path = os.path.join(self.root, "export.csv")
        with open(csv_path, "wb") as fh:
            fh.write(data)
        run_cli(self.root, "statement", "import", csv_path, "--profile", "volksbank-csv",
                "--original-path", orig_rel, expect=0)
        errors, warnings = core.lint_project(self.root, archive_root=archive)
        self.assertEqual(errors, [])
        # tamper archive file
        with open(orig_full, "a", encoding="utf-8") as fh:
            fh.write("changed\n")
        errors, warnings = core.lint_project(self.root, archive_root=archive)
        self.assertTrue(any("original_sha256 mismatch" in e for e in errors), errors)
        errors, warnings = core.lint_project(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(any("archive root" in w for w in warnings))

    def test_mapping_unknown_target_lint_error(self):
        self.add_voucher()
        path = os.path.join(self.root, "ledger", "import.json")
        with open(path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        doc["profiles"]["volksbank-csv"]["columns"]["nope"] = "Whatever"
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(doc, fh)
        errors, warnings = core.lint_project(self.root)
        self.assertTrue(any("unknown target" in e for e in errors), errors)


class TestLintCli(LedgerTestBase):
    def test_lint_json_ok(self):
        self.add_voucher()
        rc, out, err = run_cli(self.root, "lint", "--json", expect=0)
        doc = json.loads(out)
        self.assertTrue(doc["ok"])
        self.assertEqual(doc["errors"], [])

class TestReviewRegression(LedgerTestBase):
    def test_strict_eur_parsing(self):
        self.assertEqual(core.parse_eur_to_cents("1.234,56", ",", "."), 123456)
        for bad in ("100.00", "1.2,34", "1..234,56"):
            with self.assertRaises(core.LedgerError):
                core.parse_eur_to_cents(bad, ",", ".")

    def test_negative_cli_amounts_without_equals(self):
        rc, out, err = run_cli(
            self.root,
            "voucher", "add", "--kind", "benefit_statement", "--issuer", "SI", "--number", "B1",
            "--issued-on", "2025-01-01", "--amount", "-481,00", "--source-path", self.src_rel,
        )
        self.assertEqual(rc, 0, out + err)
        # statement import with negative opening/closing on second profile
        csv_path = os.path.join(self.root, "second.csv")
        with open(csv_path, "w", encoding="utf-8") as fh:
            fh.write("Iban,Date,Amount,Text\n%s,2025-02-01,-10.50,Test\n" % IBAN_A)
        rc, out, err = run_cli(
            self.root, "statement", "import", csv_path, "--profile", "second-csv",
            "--original-path", "proj/ledger/second.csv",
            "--opening-balance", "-100.00", "--closing-balance", "-110.50",
        )
        self.assertEqual(rc, 0, out + err)

    def test_original_path_traversal_rejected(self):
        self.import_volks([("02.01.2025", "-100,00", "900,00", "x", "y")])
        csv_path = os.path.join(self.root, "export.csv")
        rc, out, err = run_cli(
            self.root, "statement", "import", csv_path, "--profile", "volksbank-csv",
            "--original-path", "../outside.csv", "--dry-run",
        )
        self.assertEqual(rc, 1)
        self.assertIn("original_path", err)

    def test_archive_root_env_is_used(self):
        archive = os.path.join(self.root, "archive")
        os.makedirs(os.path.join(archive, "proj", "ledger"))
        data = volks_rows_csv([("02.01.2025", "-10,00", "990,00", "x", "y")])
        rel = "proj/ledger/env.csv"
        with open(os.path.join(archive, rel), "wb") as fh:
            fh.write(data)
        csv_path = os.path.join(self.root, "export.csv")
        with open(csv_path, "wb") as fh:
            fh.write(data)
        run_cli(self.root, "statement", "import", csv_path, "--profile", "volksbank-csv",
                "--original-path", rel, expect=0)
        old = os.environ.get("LEDGER_ARCHIVE_ROOT")
        os.environ["LEDGER_ARCHIVE_ROOT"] = archive
        try:
            errors, warnings = core.lint_project(self.root)
            self.assertEqual(errors, [])
            with open(os.path.join(archive, rel), "a", encoding="utf-8") as fh:
                fh.write("tampered\n")
            errors, warnings = core.lint_project(self.root)
            self.assertTrue(any("original_sha256 mismatch" in e for e in errors), errors)
        finally:
            if old is None:
                os.environ.pop("LEDGER_ARCHIVE_ROOT", None)
            else:
                os.environ["LEDGER_ARCHIVE_ROOT"] = old

    def test_scan_excludes_rejected_and_confirmed_pairs(self):
        self.add_voucher(kind="invoice", amount="100,00")  # V-0001
        self.add_voucher(kind="invoice", amount="100,00")  # V-0002 (duplicate warning ok)
        self.import_volks([("02.01.2025", "-100,00", "900,00", "EREF:12345 IBAN:DE89370400440532013000 MREF:999", "ACME")])
        tid = [e for e in self.journal_events() if e["type"] == "statement.imported"][0]["data"]["transactions"][0]["transaction_id"]
        run_cli(self.root, "match", "propose", "--voucher", "V-0001", "--transaction", tid, expect=0)
        run_cli(self.root, "match", "reject", "M-0001", "--actor", "human:olaf", "--reason", "no", expect=0)
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0001", expect=0)
        self.assertEqual(json.loads(out), [])
        # reference extraction in scan mode before the transaction is matched
        self.add_voucher(kind="invoice", amount="100,00")  # V-0003
        run_cli(self.root, "rebuild", expect=0)
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0003", expect=0)
        cands = json.loads(out)
        self.assertEqual(len(cands), 1)
        self.assertIn("EREF:12345", cands[0]["reason"])
        self.assertIn("IBAN:DE89370400440532013000", cands[0]["reason"])
        run_cli(self.root, "match", "propose", "--voucher", "V-0002", "--transaction", tid, expect=0)
        run_cli(self.root, "match", "confirm", "M-0002", "--actor", "human:olaf", expect=0)
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0001", expect=0)
        self.assertEqual(json.loads(out), [])
        rc, out, err = run_cli(self.root, "match", "propose", "--voucher", "V-0003", expect=0)
        self.assertEqual(json.loads(out), [])

    def test_rebuild_runs_lint_and_clears_empty_journal(self):
        self.add_voucher()
        run_cli(self.root, "rebuild", expect=0)
        # tamper source note -> rebuild must fail
        src = os.path.join(self.root, self.src_rel)
        with open(src, "a", encoding="utf-8") as fh:
            fh.write("changed\n")
        rc, out, err = run_cli(self.root, "rebuild")
        self.assertEqual(rc, 1)
        self.assertIn("sha256 mismatch", err)
        # restore and test empty journal clears db
        write_source_note(self.root, self.src_rel)
        run_cli(self.root, "rebuild", expect=0)
        with open(os.path.join(self.root, "ledger", "journal.jsonl"), "w", encoding="utf-8") as fh:
            fh.write("")
        run_cli(self.root, "rebuild", expect=0)
        import sqlite3

        conn = sqlite3.connect(os.path.join(self.root, "ledger", "ledger.db"))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM v_account").fetchone()[0], 0)
        conn.close()

    def test_timestamp_monotonicity_and_duplicate_voucher_warning(self):
        events = self.journal_events()
        bad = dict(events[0])
        bad["id"] = core.ulid()
        bad["ts"] = "2000-01-01T00:00:00+00:00"
        errors = core.validate_event_sequence(events + [bad])
        self.assertTrue(any("timestamp precedes" in e for e in errors), errors)
        naive = dict(events[0])
        naive["id"] = core.ulid()
        naive["ts"] = "2026-12-16T10:00:00"
        errors = core.validate_event_sequence(events + [naive])
        self.assertTrue(any("timezone offset" in e for e in errors), errors)
        self.add_voucher(kind="invoice", amount="10,00")
        self.add_voucher(kind="invoice", amount="10,00")
        errors, warnings = core.lint_project(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(any("duplicate active voucher" in w for w in warnings), warnings)

    def test_statement_id_cannot_be_reused_after_void(self):
        self.import_volks([("02.01.2025", "-10,00", "990,00", "x", "y")])
        run_cli(self.root, "statement", "void", "S-0001", "--reason", "wrong", expect=0)
        events = self.journal_events()
        stmt = next(e for e in events if e["type"] == "statement.imported")
        duplicate = dict(stmt)
        duplicate["id"] = core.ulid()
        duplicate["ts"] = core.now_iso()
        errors = core.validate_event_sequence(events + [duplicate])
        self.assertTrue(any("duplicate statement_id" in e for e in errors), errors)

    def test_git_conflict_markers_block_append_and_strict_flag_accepted(self):
        run_cli(self.root, "account", "add", "--strict-git", "--name", "G2", "--kind", "checking",
                "--institution", "VB", "--iban", IBAN_B, "--owner", "Test", expect=0)
        with open(os.path.join(self.root, "ledger", "journal.jsonl"), "a", encoding="utf-8") as fh:
            fh.write("<<<<<<< HEAD\n")
        rc, out, err = run_cli(self.root, "account", "add", "--name", "G3", "--kind", "checking",
                               "--institution", "VB", "--iban", "DE3", "--owner", "Test")
        self.assertEqual(rc, 1)
        self.assertIn("conflict", err.lower())

    def test_hooks_install_refuses_overwrite_and_force_works(self):
        os.makedirs(os.path.join(self.root, ".git", "hooks"), exist_ok=True)
        hook = os.path.join(self.root, ".git", "hooks", "pre-commit")
        with open(hook, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\nexit 0\n")
        rc, out, err = run_cli(self.root, "hooks", "install")
        self.assertEqual(rc, 1)
        self.assertIn("already exists", err)
        run_cli(self.root, "hooks", "install", "--force", expect=0)

class TestBalancesAndOverlap(LedgerTestBase):
    def _read_balances(self):
        path = os.path.join(self.root, "ledger", "balances.csv")
        with open(path, "r", encoding="utf-8") as fh:
            return list(csv.DictReader(fh, delimiter=";"))

    def test_balance_derive_check_and_mismatch(self):
        self.import_volks(
            [
                ("02.01.2025", "-100,00", "900,00", "a", "b"),
                ("03.01.2025", "-50,00", "850,00", "c", "d"),
            ]
        )
        rc, out, err = run_cli(self.root, "balance", "derive", "--json", expect=0)
        self.assertTrue(os.path.exists(os.path.join(self.root, "ledger", "balances.csv")))
        rows = self._read_balances()
        self.assertEqual([r["kind"] for r in rows].count("opening"), 1)
        self.assertGreaterEqual([r["kind"] for r in rows].count("snapshot"), 1)
        opening = [r for r in rows if r["kind"] == "opening"][0]
        self.assertEqual(opening["balance_eur"], "1000.00")
        rc, out, err = run_cli(self.root, "balance", "check", "--json", expect=0)
        report = json.loads(out)
        self.assertTrue(report["ok"])
        # tamper the snapshot -> non-zero exit and mismatch error
        path = os.path.join(self.root, "ledger", "balances.csv")
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(";snapshot;850.00;", ";snapshot;800.00;"))
        rc, out, err = run_cli(self.root, "balance", "check", "--json")
        self.assertEqual(rc, 1)
        report = json.loads(out)
        self.assertFalse(report["ok"])
        self.assertTrue(any("snapshot" in e and "!=" in e for e in report["errors"]))
        # fix through balance add (upsert by account/kind/date)
        rc, out, err = run_cli(
            self.root,
            "balance",
            "add",
            "--account",
            "A-001",
            "--kind",
            "snapshot",
            "--as-of",
            "2025-01-03",
            "--amount",
            "850.00",
            "--source",
            "corrected test snapshot",
            expect=0,
        )
        self.assertIn("updated", out)
        run_cli(self.root, "balance", "check", "--json", expect=0)

    def test_derived_opening_from_snapshot_without_statement(self):
        run_cli(
            self.root,
            "account",
            "add",
            "--id",
            "A-002",
            "--name",
            "Spar",
            "--kind",
            "investment",
            "--institution",
            "Volksbank",
            "--iban",
            IBAN_B,
            "--owner",
            "Test",
            expect=0,
        )
        path = os.path.join(self.root, "ledger", "balances.csv")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh, delimiter=";", lineterminator="\n")
            writer.writerow(["as_of", "account_id", "kind", "balance_eur", "source"])
            writer.writerow(["2025-01-10", "A-002", "snapshot", "100.00", "manual snapshot"])
        run_cli(self.root, "balance", "derive", "--json", expect=0)
        rows = self._read_balances()
        opening = [r for r in rows if r["account_id"] == "A-002" and r["kind"] == "opening"][0]
        self.assertEqual(opening["balance_eur"], "100.00")
        self.assertTrue(opening["source"].startswith("derived:"))
        run_cli(self.root, "balance", "check", "--json", expect=0)

    def test_overlap_guard_warns_for_cross_format_near_duplicate(self):
        out, err = self.import_volks([("02.01.2025", "-100,00", "900,00", "Miete", "ACME")])
        self.assertIn('"overlap_warnings": []', out)
        self.assertNotIn("near-duplicate", err)
        # same exact file again: same T-id, no warning
        out, err = self.import_volks([("02.01.2025", "-100,00", "900,00", "Miete", "ACME")])
        self.assertIn('"overlap_warnings": []', out)
        self.assertNotIn("near-duplicate", err)
        # same date/amount/IBAN but different text -> new T-id; must warn
        out, err = self.import_volks([("02.01.2025", "-100,00", "900,00", "Miete geändert", "ACME")])
        self.assertIn("near-duplicate", err)
        report = json.loads(out)
        self.assertEqual(len(report["overlap_warnings"]), 1)
        self.assertEqual(report["overlap_warnings"][0]["booked_on"], "2025-01-02")

    def test_overlap_guard_skips_exact_existing_ids_with_shared_key(self):
        rows = [
            ("02.01.2025", "-5,00", "995,00", "Kaffee", "Cafe A"),
            ("02.01.2025", "-5,00", "990,00", "Kuchen", "Cafe B"),
        ]
        out, err = self.import_volks(rows)
        self.assertIn('"overlap_warnings": []', out)
        out, err = self.import_volks(rows)
        self.assertIn('"overlap_warnings": []', out)
        self.assertNotIn("near-duplicate", err)

    def test_balance_check_status_on_missing_rows(self):
        self.import_volks([("02.01.2025", "-100,00", "900,00", "a", "b")])
        rc, out, err = run_cli(self.root, "balance", "check", "--json")
        self.assertEqual(rc, 1)
        report = json.loads(out)
        self.assertFalse(report["ok"])
        self.assertEqual(report["accounts"][0]["status"], "missing_opening")

    def test_derive_replaces_derived_opening_after_statement_import(self):
        path = os.path.join(self.root, "ledger", "balances.csv")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh, delimiter=";", lineterminator="\n")
            writer.writerow(["as_of", "account_id", "kind", "balance_eur", "source"])
            writer.writerow(["2025-01-10", "A-001", "snapshot", "90.00", "manual snapshot"])
        run_cli(self.root, "balance", "derive", "--json", expect=0)
        rows = self._read_balances()
        self.assertTrue([r for r in rows if r["kind"] == "opening"][0]["source"].startswith("derived:"))
        self.import_volks([("02.01.2025", "-10,00", "90,00", "a", "b")])
        run_cli(self.root, "balance", "derive", "--json", expect=0)
        rows = self._read_balances()
        openings = [r for r in rows if r["kind"] == "opening"]
        self.assertEqual(len(openings), 1)
        self.assertEqual(openings[0]["balance_eur"], "100.00")
        self.assertIn("statement S-0001 opening", openings[0]["source"])
        run_cli(self.root, "balance", "check", "--json", expect=0)

    def test_balance_add_opening_upserts_single_anchor(self):
        run_cli(self.root, "balance", "add", "--account", "A-001", "--kind", "opening",
                "--as-of", "2025-01-01", "--amount", "1000.00", "--source", "manual", expect=0)
        run_cli(self.root, "balance", "add", "--account", "A-001", "--kind", "opening",
                "--as-of", "2025-01-02", "--amount", "1000.00", "--source", "manual 2", expect=0)
        rows = self._read_balances()
        openings = [r for r in rows if r["kind"] == "opening"]
        self.assertEqual(len(openings), 1)
        self.assertEqual(openings[0]["as_of"], "2025-01-02")

    def test_derive_replaces_statement_opening_when_older_statement_arrives(self):
        # newer statement first: opening 1100, closing 1000
        self.import_volks([("02.01.2026", "-100,00", "1000,00", "neu", "X")])
        run_cli(self.root, "balance", "derive", "--json", expect=0)
        rows = self._read_balances()
        opening = [r for r in rows if r["kind"] == "opening"][0]
        self.assertEqual((opening["as_of"], opening["balance_eur"]), ("2026-01-02", "1100.00"))
        # older statement arrives later: opening 1000, closing 1100
        self.import_volks([("02.01.2025", "100,00", "1100,00", "alt", "Y")])
        run_cli(self.root, "balance", "derive", "--json", expect=0)
        rows = self._read_balances()
        openings = [r for r in rows if r["kind"] == "opening"]
        self.assertEqual(len(openings), 1)
        self.assertEqual((openings[0]["as_of"], openings[0]["balance_eur"]), ("2025-01-02", "1000.00"))
        run_cli(self.root, "balance", "check", "--json", expect=0)


DEV_PROJECT = os.environ.get("LEDGER_DEV_PROJECT", "/Users/olaf/vaults/dev-project")


@unittest.skipUnless(os.path.isdir(os.path.join(DEV_PROJECT, "ledger")), "dev-project fixture not present")
class TestDevProjectFixture(unittest.TestCase):
    def test_dev_project_fixture_lints_clean(self):
        errors, warnings = core.lint_project(DEV_PROJECT)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
