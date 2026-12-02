---
description: "Entry hub for {{Project}} — Knowledge, opt-in Dossiers, and Cases"
type: moc
status: active
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[projects/INDEX]]"
---

# {{Project}}

<!-- German headings: ## Orientierung, ## Dossiers (opt-in: ### Aktiv / ### Archiviert), ## Knowledge (### Fakten / ### Stammdaten), ## Fälle (### Aktive Fälle / ### Entwürfe / ### Abgeschlossene Fälle).
     Quote every YAML scalar containing `: `. -->

## Orientation

- [[projects/{{x}}/AGENTS|Operating Manual]]
- [[Tasks {{Project}}]] *(read-only digest from `backlog/`)*
- [[Chronology {{Project}}]]
- [[Knowledge {{Project}}.base]]

<!-- Opt-in: include ## Dossiers only when `dossiers/` is enabled in AGENTS.md
## Dossiers

### Active
- [[{{Dossier}}]] — {{subject}}

### Archived
-->

## Knowledge

### Facts (`knowledge/facts/`)

<!-- Curated entry links to atomic `fact` notes and plain `type: fact` synthesis hubs -->

### Master Data (`knowledge/masterdata/`)

<!-- Curated entry links to user-owned `masterdata` notes -->

## Cases

### Active Cases

<!-- `status: open | active | blocked` -->

### Draft Cases

<!-- `status: draft` (parked backlog cases) -->

### Completed Cases

<!-- `status: closed | rejected` (stay in `cases/`, never archived) -->
