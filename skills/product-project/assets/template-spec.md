---
description: "{{Concise one-sentence summary of the specified interfaces, rules, and scope}}"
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

# {{Spec Title}}

Case: [[{{CASE-ID}} {{Case Title}}]] · Dossier: [[{{Epic Dossier}}]]

<!-- File: cases/artifacts/<CASE-ID> SPEC <Title>.md. Optional: create it only when the CON and the ticket ACs are not concrete enough.
     status: draft | reviewed | final | superseded. Drop the Dossier part of the line when dossiers: is disabled.
     Implementation status is tracked on the Backlog ticket, not in this note's frontmatter. -->

## Summary

{{What is implemented, in 2–3 sentences.}}

## File Manifest

| Path | Action | Purpose |
|---|---|---|
| `{{vault-relative or repository path}}` | create / modify / delete | {{purpose}} |

## Schema Diffs

```diff
- {{old field or structure}}
+ {{new field or structure}}
```

## Behaviour and Rules

{{Interfaces, flows, business rules, and edge cases.}}

## Verification Commands

```bash
{{command}}   # expected: {{result}}
```

## Acceptance Criteria

1. {{Measurable criterion}}

## Citations

- [[{{CON or source}}]] — {{anchor}}
