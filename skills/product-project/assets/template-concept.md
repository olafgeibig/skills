---
description: "{{Concise one-sentence summary of the target model or proposed approach}}"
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

# {{Concept Title}}

Case: [[{{CASE-ID}} {{Case Title}}]] · Domain: [[{{Domain}}]]

<!-- File: cases/artifacts/<CASE-ID> CON <Title>.md. Multi-concept Cases use CON-a, CON-b (<CASE-ID> CON-a <Title>.md).
     The H1 carries no CASE-ID. The Domain part of the line (and domains: frontmatter) is mandatory only when domains: enabled; drop it otherwise.
     status: draft | reviewed | final | superseded. reviewed_on is required for reviewed; run Tier-2 grounding before draft -> reviewed.
     A CON is sufficient without a SPEC when it is concrete enough. Create a SPEC only when the CON and the ticket ACs are not. -->

## Summary

{{The approach in 2–3 sentences.}}

## Concept

{{Design, target model, components, interfaces, trade-offs, and expected behaviour. Link facts and masterdata instead of copying them.}}

## Decisions Resolved

<!-- Only decisions the user has accepted. One line each: question, answer, basis. -->

- **Q:** {{question}} — **A:** {{answer}} — [[{{basis}}]]

## Citations

- [[{{Source or fact}}]] — {{anchor}}
