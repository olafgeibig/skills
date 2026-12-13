---
description: "{{Concise one-sentence statement of the matter, scope, and goal}}"
type: case
case_id: "{{CASE-ID}}"
status: open
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags: []   # project-defined semantic tags per AGENTS.md
dossiers:
  - "[[{{Dossier}}]]"
---

# {{CASE-ID}} {{Title}}

Dossier: [[{{Dossier}}]]

<!-- Dossier Case hub (slim aggregation/MoC hub; deep detail lives in cases/activities/ or cases/artifacts/).
     - dossiers: at least one dossier wikilink (N:M). Two or more dossiers: dossiers lists all of them and the
       header reads `Dossiers: [[A]], [[B]]`. Mirror each dossier's `## Cases` / `## Fälle` entry.
     - NO dossier_id, NO case_kind. Child files link back via `Case: [[{{CASE-ID}} {{Title}}]]`.
     - status: draft | open | active | blocked | closed | rejected. Closed and rejected cases stay in cases/.
     - ZERO `- [ ]` checkboxes in this file. Operative tasks live in backlog/ (milestone "{{CASE-ID}} {{Title}}").
     - Strict YAML: quote every scalar containing `: `.
     - German headings for DE projects: ## Stand, ## Kontext & Grundlagen, ## Log, ## Ergebnisse,
       ## Ziel & Abschlusskriterien, ## Aufgaben. -->

## Status

<!-- 2–4 sentences: where the case stands now. For `blocked`: name the blocker and since when.
     No chronology (that is ## Log), no detailed knowledge (that is knowledge/ or cases/activities/). -->

{{Current state in 2–4 sentences.}}

## Context & Foundations

<!-- Why this case exists and what it depends on. Link knowledge/ and sources/ notes instead of copying them. -->

{{Why this case is run and what it depends on.}}

## Log

<!-- Hand-maintained, NEWEST FIRST: `- YYYY-MM-DD HH:MM — **<Type>** [[Link]] — outcome`
     Types: Document, Transcript, Extract, Research, Analysis, Note, Artifact, Decision.
     One-line routine events without a separate note are allowed. -->

- {{YYYY-MM-DD HH:MM}} — **Note** — Case opened.

## Deliverables

<!-- Links to cases/artifacts/ and to knowledge/facts/ notes produced by this case.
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

## Goal & Acceptance Criteria

<!-- Numbered list (`1.`, `2.`, …) ONLY — never Markdown checkboxes `- [ ]`, or the Tasks plugin captures them. -->

1. {{Concrete, verifiable acceptance criterion}}

<!-- Optional (on demand, or per AGENTS.md): ## Verification
| Criterion | Verdict | Evidence |
|---|---|---|
| 1. ... | true / false / null | [[Source]] — "..." | -->

## Tasks

<!-- Link the case milestone or the Tasks Base, e.g. [[Tasks {{Project}}.base]] (DE: [[Aufgaben {{Projekt}}.base]]). No task copies, no checkboxes. -->
