---
description: "{{Concise one-sentence statement of the problem and scope}}"
type: case
case_id: "{{CASE-ID}}"
status: open
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags: []   # project-defined semantic tags per AGENTS.md
domains:
  - "[[{{Domain}}]]"
---

# {{CASE-ID}} {{Title}}

<!-- Product Case hub: cases/{{CASE-ID}} {{Title}}.md. Keep it slim and solution-free.
     status: draft (parked idea) | open | active | blocked | closed | rejected. closed and rejected stay in cases/.
     Domain line: include it only when domains: enabled, directly under H1, and mirror the Domain(s) in domains:
     Domain: [[{{Domain}}]]   (N:M: Domains: [[A]], [[B]])
     Omit domains: when domains: disabled (or for a Case not yet assigned to a Domain).
     Solution options belong to CON and EVA artifacts, not to this hub.
     Log lines use local time: YYYY-MM-DD HH:MM. Replace every {{placeholder}}. -->

## Problem

{{What is wrong, missing, or costly today — 2–4 sentences describing the situation, not a solution.}}

## Motivation

{{Why this Case matters now: who is affected, what it costs or risks, and what triggered it.}}

## Acceptance Criteria

1. {{Concrete, verifiable criterion}}
2. {{Concrete, verifiable criterion}}

<!-- Numbered list only. Never Markdown checkboxes (- [ ]) — the Tasks plugin would capture them. -->

## Log

<!-- Hand-maintained, newest first. Format: `- YYYY-MM-DD HH:MM — **<Type>** [[Link]] — event/outcome`.
     Types: Document, Transcript, Analysis, Concept, Evaluation, Spec, Artifact, Decision, Note.
     Record events and outcomes; never restate a ticket's current status. -->

- {{YYYY-MM-DD HH:MM}} — **Note** — Case opened.

## Deliverables

<!-- Links to cases/artifacts/ (CON, EVA, SPEC, general artifacts) and to knowledge/facts/ promoted from this Case.
     The embedded Base block dynamically lists child artifacts and activities linked to this Case via `this.file`. -->

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}cases")
    - file.hasLink(this.file)
    - 'type != "case"'
properties:
  type:
    displayName: Type
  status:
    displayName: Status
  description:
    displayName: Description
  updated:
    displayName: Updated
views:
  - type: table
    name: "Case Files"
    order:
      - file.name
      - type
      - status
      - description
      - updated
    sort:
      - property: type
        direction: ASC
      - property: updated
        direction: DESC
```

## Tasks

<!-- Checkbox-free wikilinks to the Backlog tickets of this Case, one per line. Never `- [ ]`.
     Links only; never carry ticket status here. -->

- [[{{prefix}}t-001 - {{slug}}|{{PREFIX}}T-001]]
