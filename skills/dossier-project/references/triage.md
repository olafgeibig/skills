# Triage & Knowledge Compilation

Route arriving items between **timeless project knowledge** (`knowledge/`) and **case-bound operational work** (`cases/`, `activities/`, `artifacts/`), and compile durable facts under the human review gate.

## When to Load

- Something landed in `inbox/` or arrived in a chat: a scanned letter, an email, a transcript, a quick fact
- A case produced a lasting insight, legal rule, or appraisal that belongs in `knowledge/`
- A note turns out to be in the wrong layer or class

## Part 1 — Routing an Arriving Object

First decide **timeless vs. case-bound**, then pick the folder and `type:`:

```text
1) Did it arrive without an active case (baseline document, standing knowledge)?
   - baseline document (will, deed, old extract, contract) → knowledge/raw/YYYY-MM-DD <Title>.md (type: document, status: raw)
   - baseline recording transcript                         → knowledge/raw/YYYY-MM-DD <Title>.md (type: transcript, status: raw)
   - distillation of one raw source                        → knowledge/distilled/<Title>.md (type: extract)
   - external legal/factual research (URLs, no raw note)   → knowledge/distilled/<Title>.md (type: research)
   - multi-source timeless reasoning                       → knowledge/distilled/<Title>.md (type: analysis)
   - atomic curated project fact                           → knowledge/kb/<Title>.md (type: fact, status: draft)
   - lookup value (contact, asset, upcoming schedule)      → knowledge/masterdata/<Title>.md (type: masterdata, class: ...)

2) Did it arrive inside or serve a bounded case (<CASE-ID>)?
   - arrived document, mail, appraisal, transcript         → activities/raw/YYYY-MM-DD <Title>.md (type: document|transcript, status: raw, case_id:)
     (NO <CASE-ID> filename prefix — read and assign first; original stays here permanently)
   - substantive oral note, extract, research, analysis    → activities/<CASE-ID> YYYY-MM-DD <Title>.md (type: note|extract|research|analysis, case_id:)
     (brake: a routine 2-line mail or 1-line happening needs NO file — log it in the case's ## Log)
   - export-ready work product (letter draft, memo)        → artifacts/<CASE-ID> <Title>.md (type: artifact, case_id:)
     (no <CASE-ID> in H1, no internal wikilinks in body)

3) Is it a matter or subject itself?
   - bounded matter that can close                         → cases/<CASE-ID> <Title>.md (type: case, case_id:, dossier_id:, status: open)
   - never-ending subject area                             → dossiers/<Title>.md (type: dossier, dossier_id:, status: active)
```

**Unsure? Leave it in `inbox/`.** Unclassified markdown without frontmatter belongs there until triaged.

## Originals Stay Where They Arrived

- Baseline documents without a case go straight to `knowledge/raw/` (no `case_id`).
- Documents, emails, or appraisals arriving through a case stay in `activities/raw/` with `case_id:` — **never move them to `knowledge/raw/` on close**.
- When an `activities/raw/` file holds lasting value (an appraisal, a binding ruling, a key number in an email), distill it into `knowledge/distilled/` (`type: extract`) or `knowledge/kb/` (`type: fact`, `status: draft`) and cite the original in the trailing `Quellen:` footer. Because closed cases remain in `cases/` and `activities/`, those `Quellen:` links stay valid permanently.

## Capturing a Raw Document

1. **File held?** Copy into the project's original store (`documents/`), `cp -n`, then `shasum -a 256`. Record `source:` relative to that storage root (never absolute) and `sha256:`. If the user points at "the newest file in Downloads", verify content before converting.
2. **`.eml` export:** follow `references/correspondence.md` (`eml_to_md.py`, attachment hash checks, thread extension).
3. **Pasted text:** no file, no checksum; record `source:` as prose naming where the original lives and note interim provenance.
4. **Normalise surface only:** keep verbatim content, substantive links, and quoted thread history; report omissions explicitly. Verify every substantive source line is present.
5. **Link attachments only on matching SHA-256.** Check evidentiary marks (seal, signature, certification) from the image, not just the text layer, and record receipt/delivery separately from the document date.

## Compiling into `knowledge/kb/` (Delta-Compile & Review Gate)

Before creating a new `fact` note, search `knowledge/kb/` (`exclude_paths: ["archive/"]`, `type: fact`):

1. **Confirmation (no substantive change):** append the new source to the `Quellen:` footer, bump `as_of:`, keep `status: reviewed` and `reviewed_on:` untouched.
2. **Update (facts changed or expanded):** update affected claims **in place** (current state only), update `Quellen:` and `as_of:`, reset `status: draft` (clear `reviewed_on:`), and append one dated line to `knowledge/kb/KB Log <X>.md`.
3. **Contradiction (conflicts with a `reviewed` fact):** never overwrite silently; set `status: disputed`, record the conflicting claim and source, and surface to the user.
4. **New atomic fact:** create from `assets/template-fact.md` (`status: draft`), link from the relevant dossier's `## Grundlagenwissen` (or `+<X>.md`), and log in `KB Log <X>.md`.

When a source in `knowledge/distilled/` or `raw/` changes substantially, inspect its incoming links (`get_links(path, direction="incoming")`) and reset affected `fact` notes to `status: draft` (logged in `KB Log <X>.md`). Only explicit user approval sets `status: reviewed` and `reviewed_on: YYYY-MM-DD`.

## Part 2 — Quick Fact from the User

| Shape | Target |
|---|---|
| lookup value others cite (address, number, channel, upcoming date) | `knowledge/masterdata/` (`references/masterdata.md`) |
| lasting rule, legal finding or verified property fact | `knowledge/kb/` (`type: fact`, `status: draft`) + `KB Log` |
| current status or blocker of a case | `## Stand` of that case (2–4 sentences) |
| short happening with no document | one line in that case's `## Log` (or `activities/` `type: note` only if substantive) |
| task | `## Aufgaben` of the case it serves (newest on top), never a dossier |

## Reclassifying a Note

1. Update `type:`, `status:`, headings, and parent fields (`case_id:` / `dossier:` / `topics:`) in the same visit.
2. Move with TurboVault `move_note` (rename if the target folder's prefix rule differs).
3. Update the parent case's `## Log` / `## Ergebnisse` or dossier's `## Fälle`, repair any path-qualified or renamed links (raw-text sweep on old path and basename), and run `check.py --report` + `graph_report(kind="broken_links")`.
