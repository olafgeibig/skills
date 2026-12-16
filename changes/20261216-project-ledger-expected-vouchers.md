---
change_id: 20261216-project-ledger-expected-vouchers
date: 2026-12-16
branch: edit/ekb-016-project-ledger
status: reviewed
ticket: EKBT-038
affected_skills:
  - project-ledger (1.0.0 -> 1.1.0)
---

# 2026-12-16 — Expected Vouchers and the Completeness Pair (EKBT-038)

## Goal Statement

Codify the expected-voucher practice in `project-ledger`: record a voucher from a definite document as soon as it fixes an amount, even before the bank transaction exists, and use `v_open_voucher` together with `v_unmatched_transaction` as the two-sided completeness view.

## Summary

- **`project-ledger` (`1.0.0 -> 1.1.0`):**
  - `SKILL.md` Procedure step 5 and Hard Rules define expected vouchers: a definite `invoice`, `benefit_statement`, or `credit_note` with `settlement: bank` and the signed amount is recorded when the document arrives; it stays in `v_open_voucher` until a confirmed match closes it; offers, quotes, and undetermined letters are never vouchers; no voucher is treated as settled without a transaction.
  - `references/cli-and-queries.md` describes `v_open_voucher` (document without money, including expected vouchers) and `v_unmatched_transaction` (money without document) as the completeness pair and requires running both after every statement import and voucher batch.

## Conceptual Deltas

- **Documents establish claims, transactions settle them:** a voucher may exist before its bank movement; `v_open_voucher` is the open-items list for expected inflows and outflows, while `v_unmatched_transaction` lists money lacking a document. Neither substitutes for the other, and both close only through a confirmed match.
- **No speculative vouchers:** only a definite document with a fixed amount creates a voucher; offers, quotes, and letters without a determined claim are tasks, not vouchers.

## Verification

- `python3 skills/skill-governance/scripts/audit-skill-library.py skills --json` reports no errors for `project-ledger`.
- `python3 -B skills/project-ledger/scripts/test_ledger.py` passes.
