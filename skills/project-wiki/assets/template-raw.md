---
description: "{{Concise one-sentence summary of the source, issuer, and key subject}}"
type: raw
raw_type: document   # document | communication | online | braindump (1:1 with sources/<subfolder>/)
conversion_status: complete   # complete | incomplete
source_date: {{YYYY-MM-DD}}   # date of the original; required on document/communication/braindump, optional on online
retrieved: {{YYYY-MM-DD}}     # required on online & mailbox pulls without .eml; omit if unused
updated: {{YYYY-MM-DD}}
source: "{{relative original path, URL, or mailbox/recorder ref}}"
sha256: ""                    # required for file/.eml-backed captures; omit for pasted text, live URLs, or oral braindumps
# source_kind: ""             # optional lowercase hint (contract, invoice, email, transcript, article, docs, repo, paper, api, monologue, grill-me)
# messages:                   # optional (communication only): thread identity/dedup list
#   - "YYYY-MM-DD · sender · <Message-ID>"
# attachment:                 # optional (communication only): wikilinks to sources/documents/ notes once sha256 matches
#   - "[[YYYYMMDD Attachment Title]]"
tags:
  - project/{{x}}
topics:
  - "[[{{entry_hub}}]]"
---

# {{Title}}

<!-- Header rules:
     - Destination: sources/documents/ (raw_type: document), sources/communication/ (raw_type: communication),
       sources/online/ (raw_type: online), or sources/braindumps/ (raw_type: braindump).
       File name: YYYYMMDD <Title>.md for documents/communication/braindumps (using source_date), or <Title> YYYYMMDD.md for online (compact dashless date suffix using retrieved or source_date; never a <CASE-ID> prefix; legacy YYYY-MM-DD filenames tolerated).
     - conversion_status: complete, or incomplete for partial scans, paywalled captures, or truncated extracts.
       For incomplete, add a warning directly under H1 and do not compile facts from it.
     - Zero status:, zero created:, zero published:, zero case_id:, zero dossier_id:, zero sources: array, zero processing flags.
     - Quote every YAML scalar that contains ": " (description, source, attachment, messages).
     - The body is verbatim and immutable after ingest (sole exception: growing email thread regeneration under sources/communication/ via eml_to_md.py).
     - Render form checkboxes as ☐/☑/☒ glyphs, never as Markdown - [ ] task syntax.
     - Find unprocessed sources through incoming links, not through frontmatter. -->

{{Converted or verbatim full text.}}
