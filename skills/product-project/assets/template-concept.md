---
description: "{{Concise one-sentence summary of the target model or proposed approach}}"
type: artifact
case_id: "{{CASE-ID}}"
status: draft
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
tags:
  - project/{{x}}
topics:
  - "[[{{CASE-ID}} {{Case Title}}]]"
  - "[[{{Epic Dossier}}]]"
---

# {{Concept Title}}

Case: [[{{CASE-ID}} {{Case Title}}]] · Dossier: [[{{Epic Dossier}}]]

<!-- File: cases/artifacts/<CASE-ID> CON <Title>.md. Multi-concept Cases use CON-a, CON-b (<CASE-ID> CON-a <Title>.md).
     The H1 carries no CASE-ID. The Dossier part of the line is mandatory only when dossiers: enabled; drop it otherwise.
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
