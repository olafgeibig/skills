# Source-Document Review (Contracts, Notices, Invoices)

Use this reference when a case requires analyzing a counterparty document — contract, amendment, authority notice, invoice — for defects, contradictions, and open points, ending in a clarification list for the counterpart. Intake and filing of the original: `references/ingest-and-compile.md` (plus the project's `document-intake` flow); note mechanics: `references/case-and-dossier-workflow.md`.

## Procedure

1. **Map before judging.** Convert long-form sources first (`smart-document-converter`), read the converted text once, then work from a line-anchored map built with `execute_code` (slice on `§`/headings, checkbox glyphs `☒ ☐`, amounts, dates) instead of re-reading long passages per question. **Form state is image state:** when a finding depends on which box is ticked, which field is filled, or whether a signature exists, verify that state with `vision_analyze` on the rendered page image (150 dpi) before writing it down — the converted text layer flattens `☒`/`☐` marks and drops signature strokes, so it reports "unchecked" and "unsigned" with full confidence. What a handwritten entry *says* stays with the user (handwriting rule in `document-intake`).
2. **Rebuild every figure** in `execute_code` before writing down any monetary claim: components → stated totals, and stated totals minus third-party shares → own share, checked in both directions. State the reconciliation result even when it confirms the document — a confirmed figure closes the point instead of riding into the letter as an "error".
3. **Run the internal-consistency sweep** below; record each hit with its clause/section anchor.
4. **Split defects from questions and deadlines.** Defects = what the counterpart must correct; questions = what the user must decide or confirm; every period or deadline named in the document gets its own line with date and remaining time. A point that a later document in the same chain (amendment, addendum, corrected reissue) has already settled in substance **leaves the list**: record the settling logic in the analysis under its own settled/closed heading so later reviews do not re-raise it, and do not keep criticizing superseded legacy wording whose operative effect the counterpart has resolved — the user decides what a clean-up is still worth. The outgoing letter stays an `artifact` in `cases/artifacts/` at `status: draft` (filename `<CASE-ID> <Title>.md`, never `Draft`/`Entwurf`), accumulating only what is still open until send.
5. **Write the clarification list** as a `cases/activities/` `analysis` note (`<CASE-ID> YYYY-MM-DD <Title>.md`, linked in case `## Log`). Shared points first (`gemeinsam`/`shared`), then one block per subject whenever the review covers several persons or entities — merge points identical across subjects instead of repeating them per person. Per point: **what** (with §/page anchor) + **why it matters** + the concrete ask.

## Internal-Consistency Sweep

Cross-check in both directions (listed-but-missing AND present-but-unlisted/unmarked); each hit becomes a clarification point:

- **Clause contradictions:** operative checkboxes vs. narrative clauses (e.g. a ticked time-limited entry contradicted by an "unlimited duration" clause).
- **Annex completeness:** the contract's annex list vs. the annexes actually attached.
- **Party data:** names, dates of birth, addresses repeated in the main body and every annex must agree.
- **Execution:** every named party has a signature block, and the counterpart's own copy is signed — an unsigned counterpart copy leaves withdrawal/termination clocks unresolved.
- **Unfilled mandatory fields:** blank dates, amounts, bank data, or preprinted reference numbers (which may already be active in the counterpart's systems); flag each and ask which are intentional.
- **Identifier consistency:** same entity spelled with differing addresses, e-mail variants, or named controller/affiliate across annexes.
- **Overbroad standing clauses:** blanket assignments of income or rights, or consents exceeding the matter's need — name them and ask for narrowing or deletion.
