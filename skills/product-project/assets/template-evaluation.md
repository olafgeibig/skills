---
description: "{{Concise one-sentence summary of the options compared and verdict}}"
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

# {{Evaluation Title}}

Case: [[{{CASE-ID}} {{Case Title}}]] · Dossier: [[{{Epic Dossier}}]]

<!-- File: cases/artifacts/<CASE-ID> EVA <Title>.md. Optional in feature tickets; use it when several concepts compete.
     Compares the concepts side by side and gives a chosen/rejected verdict. It never rewrites a concept.
     A revision is a new EVA (EVA-r2) and the older one carries superseded_by.
     status: draft | reviewed | final | superseded. Drop the Dossier part of the line when dossiers: is disabled. -->

## Summary

{{Verdict in 1–2 sentences.}}

## Comparison

| Criterion | {{CON-a}} | {{CON-b}} | Basis |
|---|---|---|---|
| {{criterion}} | {{assessment}} | {{assessment}} | [[{{source}}]] |

## Verdict

- **Chosen:** [[{{CASE-ID}} CON-a {{Title}}]] — {{reason}}
- **Rejected:** [[{{CASE-ID}} CON-b {{Title}}]] — {{reason}}

<!-- If every option is rejected, say so and name the follow-up. -->

## Citations

- [[{{CON or source}}]] — {{anchor}}
