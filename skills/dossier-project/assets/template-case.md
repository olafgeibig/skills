---
description: "{{Concise one-sentence goal statement — what this Case achieves and why}}"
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

{{Goal statement — same concise sentence as description:, visible in the body.}}

<!-- Dossier Case hub: cases/{{CASE-ID}} {{Title}}.md. Keep it slim and solution-free.
     - dossiers: at least one dossier wikilink (N:M: `Dossiers: [[A]], [[B]]`). NO `dossier_id`, NO `case_kind`.
     - status: draft | open | active | blocked | closed | rejected. Closed and rejected stay in cases/.
     - Zero manual ## Status/## Stand and zero manual ## Log: operative status lives in ## Tasks, chronology in ## Timeline.
     - On status: closed | rejected, add a concise 2-line `## Outcome` / `## Ergebnis` section.
     - Zero `- [ ]` checkboxes anywhere in this file. Quote every YAML scalar containing `: `.
     - German headings for DE projects: ## Kontext, ## Grundlagen, ## Abschlusskriterien, ## Verlauf, ## Aufgaben. -->

## Context

{{Why this Case exists, its scope/boundary, and its role within the parent Dossier — 2–4 sentences.}}

## Foundations

{{Concise prose and links to foundational `knowledge/` notes and relevant `sources/` (including ongoing `sources/communication/` threads for link-on-ingest; substantive threads also get a `Digest` or `Extract` activity).}}

## Acceptance Criteria

1. {{Abstract, verifiable completion criterion}}
2. {{Abstract, verifiable completion criterion}}

## Timeline

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}cases")
    - 'type != "case"'
    - or:
        - file.hasLink(this.file)
        - case_id == this.case_id
properties:
  type:
    displayName: Type
  status:
    displayName: Status
  description:
    displayName: Description
  updated:
    displayName: Date
views:
  - type: table
    name: "Artifacts & Activities"
    order:
      - file.name
      - type
      - status
      - description
      - updated
    sort:
      - property: updated
        direction: DESC
```

## Blocked By

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}backlog/tasks")
    - or:
        - file.hasLink(this.file)
        - title.startsWith(this.case_id)
    - or:
        - status == "Blocked"
        - and:
            - status != "Done"
            - dependencies.length > 0
formulas:
  prio_rank: 'if(priority == "high", 1, if(priority == "medium", 2, if(priority == "low", 3, 4)))'
properties:
  id:
    displayName: ID
  title:
    displayName: Task
  status:
    displayName: Status
  dependencies:
    displayName: Blocked By
  file.links:
    displayName: Case / Links
  priority:
    displayName: Priority
  updated_date:
    displayName: Updated
views:
  - type: table
    name: "Blocked Tasks"
    order:
      - id
      - title
      - status
      - dependencies
      - file.links
      - priority
      - updated_date
    sort:
      - property: formula.prio_rank
        direction: ASC
      - property: updated_date
        direction: DESC
```

## Tasks

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}backlog/tasks")
    - or:
        - file.hasLink(this.file)
        - title.startsWith(this.case_id)
formulas:
  prio_rank: 'if(priority == "high", 1, if(priority == "medium", 2, if(priority == "low", 3, 4)))'
properties:
  id:
    displayName: ID
  title:
    displayName: Task
  status:
    displayName: Status
  priority:
    displayName: Priority
  updated_date:
    displayName: Updated
views:
  - type: table
    name: "In Progress"
    filters:
      or:
        - status == "In Progress"
        - status == "Review"
    order:
      - id
      - title
      - status
      - priority
      - updated_date
    sort:
      - property: updated_date
        direction: DESC
  - type: table
    name: "To Do"
    filters: status == "To Do"
    order:
      - id
      - title
      - priority
    sort:
      - property: formula.prio_rank
        direction: ASC
      - property: ordinal
        direction: ASC
```

## Completed Tasks

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}backlog/tasks")
    - status == "Done"
    - or:
        - file.hasLink(this.file)
        - title.startsWith(this.case_id)
properties:
  id:
    displayName: ID
  title:
    displayName: Task
  updated_date:
    displayName: Completed
views:
  - type: table
    name: "Done"
    order:
      - id
      - title
      - updated_date
    sort:
      - property: updated_date
        direction: DESC
```
