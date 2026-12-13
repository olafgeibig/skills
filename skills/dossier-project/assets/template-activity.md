---
description: "{{Concise one-sentence summary of what the extract, research, analysis, or note establishes}}"
type: extract
status: current
case_id: "{{CASE-ID}}"
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
superseded_by: ""
tags: []   # project-defined semantic tags per AGENTS.md
---

# {{Title}}

Case: [[{{CASE-ID}} {{Case Title}}]]

<!-- Scope: cases/activities/ ONLY. File name: `<CASE-ID> <Type> <Title>.md` (Title Case `<Type>`: Analysis | Research | Extract | Note; disambiguate repeated topics via a title suffix such as a sequence number or compact date `YYYYMMDD`).
     - type: analysis | research | extract | digest | note. Use `digest` for an ongoing summary of small activities or a growing communication thread (bump `updated:` to the latest activity date); use `note` for oral/working notes.
     - status: current | superseded. When superseded, set superseded_by: "[[<CASE-ID> <Type> <Title>]]".
     - case_id: required scalar. NO dossier_id, NO sources: array, NO `- [ ]` checkboxes.
     - Routine one-line happenings belong in the case ## Log, not in a separate activity note.
     - analysis and research feeding an artifact or a KB promotion need a Tier-2 grounding check
       (project-wiki's `verify-and-lint.md`, mode grounding).
     - Strict YAML: quote every scalar containing `: `.
     - German headings for DE projects: ## Kurzfassung, ## Inhalt, ## Quellen. -->

## Summary

<!-- 2–4 sentences: the main points; for research include how deeply it was checked. -->

{{Key statements.}}

## Content

<!-- Separate verified facts from assumptions. Do not add unsourced world knowledge. -->

- {{Cited statement}}

<!-- Optional, when verified: *Verified YYYY-MM-DD (verifier subagent): X/X claims grounded against Citations.* -->

## Citations

<!-- Every substantive statement needs a [[Wikilink]] or [Title](URL) here. For large raw sources give a
     section, page, timestamp, or short verbatim quote as anchor. -->

- [[{{YYYYMMDD Raw source}}]] — {{section / page}}, "{{short verbatim quote}}"
