---
description: "{{What arrived and from whom, in one line}}"
type: document
status: raw
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
retrieved: {{YYYY-MM-DD}}
source: "{{Relative path of the exported .eml, or mailbox / Message-ID for a pasted text}}"
sha256: ""
case_id: "{{CASE-ID}}"
tags:
  - project/{{x}}
topics:
  - "[[{{CASE-ID}} {{Case Title}}]]"
---

# {{Title}}

<!-- Scope: sources/raw/communication/ ONLY — case-bound mail threads, meeting or phone transcripts, chats, faxes.
     Contracts, appraisals, notices, and other DMS documents go to sources/raw/documents/ (no case_id) instead.
     - File name: `YYYY-MM-DD <Title>.md`, date of the FIRST message or of the recording. NO <CASE-ID> prefix.
     - case_id: required scalar. topics: exactly the case hub ([[<CASE-ID> <Case Title>]]).
     - type: document (mail export, pasted text) | transcript (meeting, phone, chat transcript).
     - status: raw | incomplete. Use incomplete for truncated threads or missing enclosures and add a warning at the top.
     - Body is immutable. Only exception: a growing mail thread regenerated from a complete newer .eml export
       via scripts/eml_to_md.py (dossier-project/references/correspondence.md).
     - Optional mail fields (quote every scalar containing `: `):
         document_type: email
         messages:            # one entry per message: "date · sender · Message-ID"
         attachment:          # wikilinks to raw notes of carried documents, only once sha256 matches
     - Never move this file on case close. Routine two-line mails stay in the mailbox and earn one
       bullet in the case ## Log.
     - Strict YAML: quote every scalar containing `: `. -->

{{Converted full text, or the verbatim transcript.}}
