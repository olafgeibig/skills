---
description: "{{Concise one-sentence summary of the deliverable's subject and purpose}}"
type: artifact
case_id: "{{CASE-ID}}"
status: draft
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
tags: []   # project-defined semantic tags per AGENTS.md
domains:
  - "[[{{Domain}}]]"
---

# {{Title without CASE-ID}}

Case: [[{{CASE-ID}} {{Case Title}}]]

<!-- File: cases/artifacts/<CASE-ID> <Title>.md for memos, assessments, responses, and other deliverables
     outside CON, EVA, and SPEC (see template-concept, template-evaluation, template-spec).
     No Draft, Entwurf, WIP, or Final in the filename: lifecycle lives in status:.
     status: draft | reviewed | final | superseded. reviewed_on is required for reviewed.
     Run the Tier-2 grounding check (project-wiki verify-and-lint reference) before draft -> reviewed and before external dispatch.
     domains: mirror parent Case's Domain(s) when domains: enabled; omit domains: otherwise.
     No CASE-ID in the H1. No sources: array. Zero checkboxes. -->

## Summary

{{Core message or recommendation in 2–3 sentences.}}

## Content

{{The deliverable itself.}}

## Citations

<!-- Wikilinks or [Title](URL). Large raw sources need a section, page, timestamp, or short verbatim quote. -->

- [[{{YYYYMMDD Raw source or <CASE-ID> <Type> <Title>}}]] — {{section or anchor}}
