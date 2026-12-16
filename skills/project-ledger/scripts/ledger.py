#!/usr/bin/env python3
"""CLI for the project-ledger companion skill (stdlib only, Python 3.9+)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sqlite3
import stat
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ledger_core as core  # noqa: E402


def _project_root(args: argparse.Namespace) -> str:
    root = getattr(args, "root", None) or os.environ.get("LEDGER_ROOT") or os.getcwd()
    return os.path.abspath(root)


def _paths(root: str):
    return (
        os.path.join(root, "ledger", "journal.jsonl"),
        os.path.join(root, "ledger", "import.json"),
        os.path.join(root, "ledger", "ledger.db"),
    )


_STRICT_GIT = False


def _git_precheck(root: str) -> None:
    journal = os.path.join(root, "ledger", "journal.jsonl")
    if os.path.isfile(journal):
        try:
            with open(journal, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if line.startswith("<<<<<<<") or line.startswith(">>>>>>>"):
                        raise core.LedgerError("journal.jsonl contains Git conflict markers")
        except OSError:
            pass
    git_dir = os.path.join(root, ".git")
    if not os.path.exists(git_dir):
        r = subprocess.run(["git", "-C", root, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
        if r.returncode != 0 or r.stdout.strip() != "true":
            return
    r = subprocess.run(["git", "-C", root, "ls-files", "-u", "--", "ledger/journal.jsonl"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        raise core.LedgerError("journal.jsonl has unresolved Git merge conflicts")
    r = subprocess.run(
        ["git", "-C", root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"],
        capture_output=True,
        text=True,
    )
    if r.returncode == 0 and r.stdout.strip():
        upstream = r.stdout.strip()
        r2 = subprocess.run(["git", "-C", root, "rev-list", "--count", "HEAD.." + upstream], capture_output=True, text=True)
        if r2.returncode == 0 and r2.stdout.strip().isdigit() and int(r2.stdout.strip()) > 0:
            msg = "ledger branch is behind upstream %s by %s commit(s)" % (upstream, r2.stdout.strip())
            if _STRICT_GIT:
                raise core.LedgerError(msg)
            print("warning: " + msg, file=sys.stderr)


def _append(root: str, event: dict) -> dict:
    _git_precheck(root)
    journal, _, _ = _paths(root)
    events = core.read_journal(journal)
    errors = core.validate_event_sequence(events + [event])
    if errors:
        raise core.LedgerError("; ".join(errors))
    prov_errors, prov_warnings = core.check_event_provenance(
        root, event, idx=0, archive_root=os.environ.get("LEDGER_ARCHIVE_ROOT")
    )
    if prov_errors:
        raise core.LedgerError("; ".join(prov_errors))
    for warning in prov_warnings:
        print("warning: " + warning, file=sys.stderr)
    core.append_journal_event(journal, event)
    return event


def _print_json(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_init(args: argparse.Namespace) -> int:
    root = _project_root(args)
    ledger_dir = os.path.join(root, "ledger")
    os.makedirs(ledger_dir, exist_ok=True)
    journal, mapping, _ = _paths(root)
    if not os.path.exists(journal):
        open(journal, "a", encoding="utf-8").close()
    if not os.path.exists(mapping):
        with open(mapping, "w", encoding="utf-8") as fh:
            json.dump({"profiles": {}}, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    gitignore = os.path.join(root, ".gitignore")
    existing = ""
    if os.path.exists(gitignore):
        with open(gitignore, "r", encoding="utf-8") as fh:
            existing = fh.read()
    additions = []
    for line in ("ledger/ledger.db", "ledger/ledger.db-*"):
        if line not in existing.splitlines():
            additions.append(line)
    if additions:
        with open(gitignore, "a", encoding="utf-8") as fh:
            if existing and not existing.endswith("\n"):
                fh.write("\n")
            fh.write("\n".join(additions) + "\n")
    print("initialized ledger at %s" % ledger_dir)
    return 0


def cmd_account_add(args: argparse.Namespace) -> int:
    root = _project_root(args)
    journal, _, _ = _paths(root)
    events = core.read_journal(journal)
    account_id = args.id or core.next_account_id(events)
    data = {
        "account_id": account_id,
        "name": args.name,
        "kind": args.kind,
        "institution": args.institution,
        "iban": args.iban,
        "owner": args.owner,
    }
    event = core.make_event("account.created", data, args.actor)
    _append(root, event)
    print("created %s" % account_id)
    return 0


def cmd_statement_import(args: argparse.Namespace) -> int:
    root = _project_root(args)
    journal, mapping, _ = _paths(root)
    events = core.read_journal(journal)
    profiles = core.load_mapping(mapping)
    event, report = core.prepare_statement_event(
        events,
        args.profile,
        profiles,
        args.file,
        args.original_path,
        opening_balance=args.opening_balance,
        closing_balance=args.closing_balance,
        actor=args.actor,
    )
    for w in report.get("overlap_warnings") or []:
        print(
            "warning: near-duplicate row %s on %s %s matches existing %s (check the overlap before committing)"
            % (
                w["incoming_transaction_id"],
                w["booked_on"],
                core.fmt_eur(w["amount_cents"]),
                w["existing_transaction_id"],
            ),
            file=sys.stderr,
        )
    if not event:
        _print_json(report)
        return 0
    if args.dry_run:
        errors = core.validate_event_sequence(events + [event])
        if errors:
            raise core.LedgerError("; ".join(errors))
        report["dry_run"] = True
        _print_json(report)
        return 0
    _append(root, event)
    report["appended"] = event["id"]
    _print_json(report)
    return 0


def cmd_statement_void(args: argparse.Namespace) -> int:
    root = _project_root(args)
    event = core.make_event(
        "statement.voided",
        {"statement_id": args.statement_id, "reason": args.reason},
        args.actor,
    )
    _append(root, event)
    print("voided %s" % args.statement_id)
    return 0


def _parse_lines(path: str):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise core.LedgerError("lines JSON must be a list")
    lines = []
    for idx, line in enumerate(data, 1):
        if not isinstance(line, dict):
            raise core.LedgerError("line %d is not an object" % idx)
        lines.append(
            {
                "line_no": line.get("line_no", idx),
                "description": line.get("description", ""),
                "service": line.get("service"),
                "amount_cents": line.get("amount_cents", 0),
                "covered_amount_cents": line.get("covered_amount_cents"),
                "deductible_cents": line.get("deductible_cents"),
            }
        )
    return lines


def cmd_voucher_add(args: argparse.Namespace) -> int:
    root = _project_root(args)
    journal, _, _ = _paths(root)
    events = core.read_journal(journal)
    voucher_id = args.id or core.next_voucher_id(events)
    amount_cents = core.parse_amount_arg(args.amount)
    source_path = args.source_path
    source_sha = args.source_sha256
    full = os.path.join(root, os.path.normpath(source_path))
    if os.path.isfile(full):
        actual = core.sha256_file(full)
        if source_sha and source_sha != actual:
            raise core.LedgerError("source_sha256 does not match source_path file")
        source_sha = actual
    if not source_sha:
        raise core.LedgerError("source note not found and --source-sha256 not provided")
    data = {
        "voucher_id": voucher_id,
        "kind": args.kind,
        "issuer": args.issuer,
        "number": args.number or "",
        "issued_on": args.issued_on,
        "due_on": args.due_on,
        "amount_cents": amount_cents,
        "currency": args.currency,
        "settlement": args.settlement,
        "category": args.category,
        "case_id": args.case_id,
        "source_path": source_path,
        "source_sha256": source_sha,
    }
    if args.lines_from_json:
        data["lines"] = _parse_lines(args.lines_from_json)
    event = core.make_event("voucher.created", data, args.actor)
    _append(root, event)
    print("created %s" % voucher_id)
    return 0


def cmd_voucher_void(args: argparse.Namespace) -> int:
    root = _project_root(args)
    event = core.make_event(
        "voucher.voided", {"voucher_id": args.voucher_id, "reason": args.reason}, args.actor
    )
    _append(root, event)
    print("voided %s" % args.voucher_id)
    return 0


def _memory_store(journal_path: str):
    events = core.read_journal(journal_path)
    conn = sqlite3.connect(":memory:")
    store, errors = core.replay_events(events, conn)
    if errors or store is None:
        raise core.LedgerError("; ".join(errors))
    return events, store


def cmd_match_propose(args: argparse.Namespace) -> int:
    root = _project_root(args)
    journal, _, _ = _paths(root)
    events, store = _memory_store(journal)
    match_id = core.next_match_id(events)
    kind = args.kind
    if kind == "payment":
        if not args.voucher or not args.transaction:
            if args.voucher and not args.transaction:
                # scan mode: print candidates, do not write
                v = store.conn.execute(
                    "SELECT amount_cents, settlement, voided, issued_on FROM vouchers WHERE voucher_id=?",
                    (args.voucher,),
                ).fetchone()
                if not v:
                    raise core.LedgerError("unknown voucher %s" % args.voucher)
                if v[2] or v[1] != "bank" or v[0] == 0:
                    raise core.LedgerError("voucher is not bank-matchable")
                open_row = store.conn.execute(
                    "SELECT remaining_cents FROM v_open_voucher WHERE voucher_id=?", (args.voucher,)
                ).fetchone()
                remaining = int(open_row[0]) if open_row else 0
                if remaining <= 0:
                    _print_json([])
                    return 0
                sign = 1 if v[0] < 0 else -1
                issued = None
                try:
                    issued = core.parse_iso_date(v[3], "issued_on")
                except core.LedgerError:
                    issued = None
                rows = store.conn.execute(
                    "SELECT transaction_id, booked_on, amount_cents, remaining_cents, purpose "
                    "FROM v_unmatched_transaction WHERE remaining_cents > 0 AND "
                    "((amount_cents > 0 AND ? > 0) OR (amount_cents < 0 AND ? < 0)) "
                    "ORDER BY booked_on, transaction_id",
                    (sign, sign),
                ).fetchall()
                candidates = []
                for tid, booked_on, amt, tx_rem, purpose in rows:
                    if issued is not None:
                        try:
                            bdate = core.parse_iso_date(booked_on, "booked_on")
                        except core.LedgerError:
                            continue
                        if abs((bdate - issued).days) > 30:
                            continue
                    already = store.conn.execute(
                        "SELECT 1 FROM matches WHERE voucher_id=? AND transaction_id=?", (args.voucher, tid)
                    ).fetchone()
                    if already:
                        continue
                    refs = []
                    text = purpose or ""
                    for label, pattern in (
                        ("EREF", r"EREF:\s*([A-Za-z0-9-]+)"),
                        ("MREF", r"MREF:\s*([A-Za-z0-9-]+)"),
                        ("IBAN", r"IBAN:\s*([A-Z]{2}\d{2}[A-Z0-9]{11,30})"),
                        ("REF", r"\b[A-Z]{2,5}-\d{2,}(?:-\d+)*\b"),
                    ):
                        for m in re.finditer(pattern, text):
                            raw = m.group(1) if label != "REF" and m.lastindex else m.group(0)
                            val = raw.strip()
                            if label == "REF":
                                token = val
                            else:
                                token = label + ":" + val
                            if val and token not in refs:
                                refs.append(token)
                    reason = "amount match"
                    if refs:
                        reason += " refs " + ", ".join(refs[:4])
                    candidates.append(
                        {
                            "transaction_id": tid,
                            "booked_on": booked_on,
                            "amount_cents": amt,
                            "remaining_cents": int(tx_rem),
                            "suggested_amount_cents": min(remaining, int(tx_rem)),
                            "reason": reason,
                        }
                    )
                _print_json(candidates)
                return 0
            raise core.LedgerError("payment match requires --voucher and --transaction")
        if not args.voucher or not args.transaction:
            raise core.LedgerError("payment match requires --voucher and --transaction")
        data = {
            "match_id": match_id,
            "kind": "payment",
            "voucher_id": args.voucher,
            "transaction_id": args.transaction,
            "amount_cents": 0,
            "reason": args.reason or "proposed by CLI",
        }
        if args.amount is not None:
            data["amount_cents"] = core.parse_amount_arg(args.amount)
        else:
            row = store.conn.execute(
                "SELECT amount_cents, settlement FROM vouchers WHERE voucher_id=?", (args.voucher,)
            ).fetchone()
            tx = store.conn.execute(
                "SELECT amount_cents FROM transactions WHERE transaction_id=?", (args.transaction,)
            ).fetchone()
            if not row or not tx:
                raise core.LedgerError("unknown voucher or transaction")
            v_matched = store.conn.execute(
                "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE voucher_id=? AND kind='payment' AND status='confirmed'",
                (args.voucher,),
            ).fetchone()[0]
            t_matched = store.conn.execute(
                "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE status='confirmed' "
                "AND (transaction_id=? OR counterpart_transaction_id=?)",
                (args.transaction, args.transaction),
            ).fetchone()[0]
            data["amount_cents"] = min(abs(row[0]) - int(v_matched), abs(tx[0]) - int(t_matched))
    else:
        if not args.transaction or not args.counterpart:
            raise core.LedgerError("%s match requires --transaction and --counterpart" % kind)
        data = {
            "match_id": match_id,
            "kind": kind,
            "transaction_id": args.transaction,
            "counterpart_transaction_id": args.counterpart,
            "amount_cents": 0,
            "reason": args.reason or "proposed by CLI",
        }
        if args.amount is not None:
            data["amount_cents"] = core.parse_amount_arg(args.amount)
        else:
            t1 = store.conn.execute(
                "SELECT amount_cents FROM transactions WHERE transaction_id=?", (args.transaction,)
            ).fetchone()
            t2 = store.conn.execute(
                "SELECT amount_cents FROM transactions WHERE transaction_id=?", (args.counterpart,)
            ).fetchone()
            if not t1 or not t2:
                raise core.LedgerError("unknown transaction or counterpart")
            m1 = store.conn.execute(
                "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE status='confirmed' "
                "AND (transaction_id=? OR counterpart_transaction_id=?)",
                (args.transaction, args.transaction),
            ).fetchone()[0]
            m2 = store.conn.execute(
                "SELECT COALESCE(SUM(amount_cents),0) FROM matches WHERE status='confirmed' "
                "AND (transaction_id=? OR counterpart_transaction_id=?)",
                (args.counterpart, args.counterpart),
            ).fetchone()[0]
            data["amount_cents"] = min(abs(t1[0]) - int(m1), abs(t2[0]) - int(m2))
    event = core.make_event("match.proposed", data, args.actor)
    _append(root, event)
    print("proposed %s" % match_id)
    return 0


def cmd_match_transition(args: argparse.Namespace) -> int:
    root = _project_root(args)
    etype = {"confirm": "match.confirmed", "reject": "match.rejected", "revert": "match.reverted"}[args.action]
    data = {"match_id": args.match_id}
    if args.action in ("reject", "revert"):
        if not args.reason:
            raise core.LedgerError("--reason is required for %s" % args.action)
        data["reason"] = args.reason
    event = core.make_event(etype, data, args.actor)
    if not args.actor.startswith("human:"):
        raise core.LedgerError("%s requires a human:<name> actor" % etype)
    _append(root, event)
    print("%s %s" % (args.action + "ed", args.match_id))
    return 0


def cmd_balance_derive(args: argparse.Namespace) -> int:
    root = _project_root(args)
    result = core.derive_balances(root)
    if args.json:
        payload = {
            "ok": True,
            "written": result["written"],
            "rows": result["rows"],
            "added": [
                {
                    "as_of": r["as_of"],
                    "account_id": r["account_id"],
                    "kind": r["kind"],
                    "balance_eur": core.fmt_eur(r["balance_cents"]),
                    "source": r["source"],
                }
                for r in result["added"]
            ],
        }
        _print_json(payload)
    else:
        print("balances.csv: %d row(s), %d added" % (result["rows"], len(result["added"])))
    return 0


def cmd_balance_add(args: argparse.Namespace) -> int:
    root = _project_root(args)
    result = core.add_balance_row(root, args.account, args.kind, args.as_of, args.amount, args.source)
    row = result["row"]
    print(
        "%s %s %s %s = %s"
        % (
            result["action"],
            row["account_id"],
            row["kind"],
            row["as_of"],
            core.fmt_eur(row["balance_cents"]),
        )
    )
    return 0


def cmd_balance_check(args: argparse.Namespace) -> int:
    root = _project_root(args)
    report = core.compute_balance_report(root)
    if args.json:
        _print_json(report)
    else:
        for acct in report["accounts"]:
            snap = acct.get("latest_snapshot")
            if snap:
                print(
                    "%s: opening %s + transactions = %s; snapshot %s %s; diff %s"
                    % (
                        acct["account_id"],
                        acct["opening_eur"],
                        snap["computed_eur"],
                        snap["as_of"],
                        snap["balance_eur"],
                        snap["diff_eur"],
                    )
                )
            else:
                print("%s: %s" % (acct["account_id"], acct["status"]))
        for warning in report["warnings"]:
            print("warning: " + warning, file=sys.stderr)
        for err in report["errors"]:
            print("error: " + err, file=sys.stderr)
        if report["ok"]:
            print("balance check ok")
    return 0 if report["ok"] else 1


def cmd_rebuild(args: argparse.Namespace) -> int:
    root = _project_root(args)
    warnings = core.rebuild_db(root, full=args.full, archive_root=args.archive_root)
    for warning in warnings or []:
        print("warning: " + warning, file=sys.stderr)
    print("rebuilt ledger database")
    return 0


def cmd_lint(args: argparse.Namespace) -> int:
    root = _project_root(args)
    errors, warnings = core.lint_project(root, archive_root=args.archive_root)
    if args.json:
        _print_json({"ok": not errors, "errors": errors, "warnings": warnings})
    else:
        if errors:
            print("ledger lint failed:", file=sys.stderr)
            for err in errors:
                print("  error: " + err, file=sys.stderr)
        for warn in warnings:
            print("  warning: " + warn, file=sys.stderr)
        if not errors:
            print("ledger lint ok (%d warnings)" % len(warnings))
    return 1 if errors else 0


def cmd_hooks_install(args: argparse.Namespace) -> int:
    root = _project_root(args)
    r = subprocess.run(
        ["git", "-C", root, "rev-parse", "--git-path", "hooks"], capture_output=True, text=True
    )
    if r.returncode == 0 and r.stdout.strip():
        hooks = r.stdout.strip()
        if not os.path.isabs(hooks):
            hooks = os.path.join(root, hooks)
    else:
        git_dir = os.path.join(root, ".git")
        if not os.path.isdir(git_dir):
            raise core.LedgerError("no Git repository under %s" % root)
        hooks = os.path.join(git_dir, "hooks")
    os.makedirs(hooks, exist_ok=True)
    hook = os.path.join(hooks, "pre-commit")
    if os.path.exists(hook) and not args.force:
        raise core.LedgerError("pre-commit hook already exists: %s (use --force to overwrite)" % hook)
    script = (
        "#!/bin/sh\n"
        "exec %s %s lint --root %s\n"
        % (
            shlex.quote(sys.executable),
            shlex.quote(os.path.abspath(__file__)),
            shlex.quote(root),
        )
    )
    with open(hook, "w", encoding="utf-8") as fh:
        fh.write(script)
    st = os.stat(hook)
    os.chmod(hook, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print("installed %s" % hook)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger", description="project-ledger companion CLI")
    parser.add_argument("--root", help="project root (default: cwd or LEDGER_ROOT)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init")
    p.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("account")
    asub = p.add_subparsers(dest="account_cmd", required=True)
    a = asub.add_parser("add")
    a.add_argument("--id", help="explicit account ID (default: next A-NNN)")
    a.add_argument("--name", required=True)
    a.add_argument("--kind", required=True, choices=core.ACCOUNT_KINDS)
    a.add_argument("--institution", required=True)
    a.add_argument("--iban", required=True)
    a.add_argument("--owner", required=True)
    a.add_argument("--actor", default=core.default_actor("cli"))
    a.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    a.set_defaults(func=cmd_account_add)

    p = sub.add_parser("statement")
    ssub = p.add_subparsers(dest="statement_cmd", required=True)
    si = ssub.add_parser("import")
    si.add_argument("file")
    si.add_argument("--profile", required=True)
    si.add_argument("--original-path", required=True)
    si.add_argument("--dry-run", action="store_true")
    si.add_argument("--opening-balance")
    si.add_argument("--closing-balance")
    si.add_argument("--actor", default=core.default_actor("import"))
    si.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    si.set_defaults(func=cmd_statement_import)
    sv = ssub.add_parser("void")
    sv.add_argument("statement_id")
    sv.add_argument("--reason", required=True)
    sv.add_argument("--actor", default=core.default_actor("cli"))
    sv.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sv.set_defaults(func=cmd_statement_void)

    p = sub.add_parser("voucher")
    vsub = p.add_subparsers(dest="voucher_cmd", required=True)
    va = vsub.add_parser("add")
    va.add_argument("--id", help="explicit voucher ID (default: next V-NNNN)")
    va.add_argument("--kind", required=True, choices=core.VOUCHER_KINDS)
    va.add_argument("--issuer", required=True)
    va.add_argument("--number", default="")
    va.add_argument("--issued-on", required=True)
    va.add_argument("--due-on")
    va.add_argument("--amount", required=True, help="amount in EUR, e.g. 812,40 or -1276.31")
    va.add_argument("--currency", default="EUR")
    va.add_argument("--settlement", default="bank", choices=core.SETTLEMENTS)
    va.add_argument("--category")
    va.add_argument("--case-id")
    va.add_argument("--source-path", required=True)
    va.add_argument("--source-sha256")
    va.add_argument("--lines-from-json")
    va.add_argument("--actor", default=core.default_actor("cli"))
    va.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    va.set_defaults(func=cmd_voucher_add)
    vv = vsub.add_parser("void")
    vv.add_argument("voucher_id")
    vv.add_argument("--reason", required=True)
    vv.add_argument("--actor", default=core.default_actor("cli"))
    vv.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    vv.set_defaults(func=cmd_voucher_void)

    p = sub.add_parser("match")
    msub = p.add_subparsers(dest="match_cmd", required=True)
    mp = msub.add_parser("propose")
    mp.add_argument("--kind", default="payment", choices=core.MATCH_KINDS)
    mp.add_argument("--voucher")
    mp.add_argument("--transaction")
    mp.add_argument("--counterpart")
    mp.add_argument("--amount", help="amount in EUR (optional; defaults to remaining)")
    mp.add_argument("--reason")
    mp.add_argument("--actor", default=core.default_actor("cli"))
    mp.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    mp.set_defaults(func=cmd_match_propose)
    for action in ("confirm", "reject", "revert"):
        mt = msub.add_parser(action)
        mt.add_argument("match_id")
        mt.add_argument("--reason")
        mt.add_argument("--actor", default=core.default_actor("human"))
        mt.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
        mt.set_defaults(func=cmd_match_transition, action=action)

    p = sub.add_parser("balance")
    bsub = p.add_subparsers(dest="balance_cmd", required=True)
    bd = bsub.add_parser("derive")
    bd.add_argument("--json", action="store_true")
    bd.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    bd.set_defaults(func=cmd_balance_derive)
    ba = bsub.add_parser("add")
    ba.add_argument("--account", required=True)
    ba.add_argument("--kind", required=True, choices=core.BALANCE_KINDS)
    ba.add_argument("--as-of", required=True)
    ba.add_argument("--amount", required=True, help="balance in EUR, e.g. 8266.07")
    ba.add_argument("--source", required=True)
    ba.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    ba.set_defaults(func=cmd_balance_add)
    bc = bsub.add_parser("check")
    bc.add_argument("--json", action="store_true")
    bc.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    bc.set_defaults(func=cmd_balance_check)

    p = sub.add_parser("rebuild")
    p.add_argument("--full", action="store_true")
    p.add_argument("--archive-root")
    p.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_rebuild)

    p = sub.add_parser("lint")
    p.add_argument("--json", action="store_true")
    p.add_argument("--archive-root")
    p.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_lint)

    p = sub.add_parser("hooks")
    hsub = p.add_subparsers(dest="hooks_cmd", required=True)
    hi = hsub.add_parser("install")
    hi.add_argument("--force", action="store_true")
    hi.add_argument("--root", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    hi.set_defaults(func=cmd_hooks_install)

    return parser


def _normalize_argv(argv):
    out = []
    strict = False
    i = 0
    values = ("--amount", "--opening-balance", "--closing-balance")
    while i < len(argv):
        a = argv[i]
        if a == "--strict-git":
            strict = True
            i += 1
            continue
        if a in values and i + 1 < len(argv) and re.match(r"^-\d", argv[i + 1]):
            out.append(a + "=" + argv[i + 1])
            i += 2
            continue
        out.append(a)
        i += 1
    return out, strict


def main(argv=None) -> int:
    global _STRICT_GIT
    if argv is None:
        argv = sys.argv[1:]
    argv, _STRICT_GIT = _normalize_argv(list(argv))
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except core.LedgerError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    except FileNotFoundError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
