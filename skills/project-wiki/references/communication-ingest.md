# Communication & Email Thread Ingest (`sources/communication/`)

Use this reference whenever an email thread (`.eml` export, pasted text, or mailbox pull) is ingested into `sources/communication/` or extended with new replies. This workflow belongs to `project-wiki` and applies uniformly across all host project types (`dossier-project`, `product-project`, etc.). Host-specific correspondence workflows — such as Case link-on-ingest, selective mail intake against a Case `## Log`, thread extracts in `cases/activities/`, letter drafting in `cases/artifacts/`, and authority channels — stay in the host skill.

Script path below is relative to the `project-wiki` skill directory (`scripts/eml_to_md.py`).

## 1. One Note per Thread & Filename

- **One note per thread** in `sources/communication/`, using `assets/template-raw.md` (`type: raw`, `raw_type: communication`, `source_kind: email`, zero `case_id:`, zero `dossier_id:`, zero `status:`, zero `sources:` array).
- **Filename:** `YYYYMMDD <Title>.md` (compact dashless date prefix = the **first** message of the thread, `source_date:`, never the newest; legacy `YYYY-MM-DD <Title>.md` filenames remain tolerated). The thread grows; the filename stays stable so inbound links never break. `updated:` carries how current the note is, and `retrieved:` records when the latest copy was pulled.
- **No duplication per exchange:** An `.eml` export usually quotes the full earlier thread inside its plain-text part. That is one thread note, not one note per message or per export.
- **Forwarded messages:** File the substance, not the forwarding envelope. Convert with `eml_to_md.py --no-header` so the body opens with the original sender and recipient, and record the forwarding envelope in one italic line above it (who forwarded whose message, to which mailbox, when, and the Message-ID).

| Question | Answer |
|---|---|
| One note per message? | No — the export already quotes earlier messages |
| One note per export? | No — that duplicates the thread history on every exchange |
| New note or regenerate in place? | Regenerate in place only when the newer export or mailbox pull preserves all previously recorded messages |

## 2. Hard Rule 5 Scoped Exception & `.turbovault.yaml`

`sources/communication` stays outside `immutable:` in `.turbovault.yaml` (`assets/template-turbovault.yaml`) across all host project types so growing communication threads can be regenerated in place under Hard Rule 5:

- Regenerating in place updates `source:`, `sha256:`, `retrieved:`, `updated:`, `messages:`, and `attachment:`, and replaces the body with fresh `scripts/eml_to_md.py` output.
- Earlier messages must **never** be dropped. If a newer export omits earlier messages or attachments, retain both originals and keep the existing note intact until the gap is resolved; set `conversion_status: incomplete` when a referenced enclosure needed as evidence is missing.

## 3. Generating the Body (`scripts/eml_to_md.py`)

Never splice new replies into a thread body by hand. Always regenerate the body from the newest complete `.eml` export:

```bash
python3 scripts/eml_to_md.py documents/20261118-Thread.eml > body.md
```

- `stdout` receives the normalized Markdown body (`mailto:`/`tel:`/link annotations, whitespace, header layout, and `---` separators between quoted messages; message text is never shortened, reordered, or merged).
- `stderr` receives statistics: file SHA-256 checksum, estimated message count, and named MIME attachments with type, byte size, and SHA-256 digest where payload bytes exist. Never infer attachment identity when a checksum is unavailable.
- Angle brackets around addresses and `Message-ID`s are stripped (`<person@example.org>` → `person@example.org`) so Obsidian does not treat them as broken links.
- Verify the conversion against the source, especially standalone links, quoted boundaries, and interleaved replies (note interleaving in `description:`).

## 4. Provenance & Thread Fields

- **Immutable original archive:** Every `.eml` export stays as its own dated file in the project's original archive folder — never overwrite an older export. `source:` (quoted relative path) and `sha256:` in the note point to the **newest** export.
- **Attachments:** Keep original attachments inside the `.eml` and convert substantive attachments (e.g. PDFs) separately into `sources/documents/`. Write `attachment:` wikilinks only once the target note exists in `sources/documents/` and its `sha256` matches `eml_to_md.py`'s stderr digest.
- **`messages:` (dedup anchor):** List one entry per message — `"YYYY-MM-DD · sender · Message-ID"` (quoted whenever `: ` appears). Recording every sent and received `Message-ID` lets later runs check whether a message is already filed without maintaining a separate ledger. Keep entries complete when regenerating the body.

## 5. Without an Export (Pasted Text or Mailbox Pull)

When a message arrives pasted or read directly from a mailbox without an `.eml` file yet:

1. Ingest into `sources/communication/` with `raw_type: communication`, `source_kind: email`, `retrieved: YYYY-MM-DD`, `source:` as quoted prose naming the mailbox or location, omitting `sha256:` until exported, and recording the `Message-ID` in `messages:` as soon as known.
2. Once a complete `.eml` export exists, verify it against the pasted text and upgrade provenance on the same thread note (`source:` as relative path, `sha256:` of that export, `updated:`).

## 6. Pitfalls

- Filing one note per export or renaming the thread note to the newest message date on every exchange.
- Hand-splicing new replies instead of regenerating via `scripts/eml_to_md.py`.
- Printing an email to PDF instead of exporting `.eml` (or filing agent-authored drafts in `sources/communication/` — drafts belong in host deliverables, not raw external evidence).
- Reading an interleaved reply by position instead of message headers (`From:`, `Date:`, quoted `Von:`/`From:` boundary).
- Assuming the latest `.eml` export carries every enclosure from earlier replies: compare `eml_to_md.py`'s stderr attachment list against what the thread text announces; mark `conversion_status: incomplete` when an earlier enclosure is missing.
