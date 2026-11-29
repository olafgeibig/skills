---
description: "Einstiegspunkt für {{Projekt}} — Dossiers, Project Knowledge und aktive Fälle"
type: moc
status: active
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[projects/INDEX]]"
---

# {{Projekt}}

<!-- Englisch: ## Orientation, ## Dossiers (### Active / ### Archived), ## Project Knowledge (### Facts / ### Master Data), ## Cases.
     Jeden YAML-Skalar mit `: ` in Anführungszeichen setzen. -->

## Orientierung

- [[projects/{{x}}/AGENTS|Projekt-Handbuch]]
- [[Aufgaben {{Projekt}}]]
- [[Chronologie {{Projekt}}]]
- [[KB Log {{Projekt}}]]

## Dossiers

### Aktiv

<!-- Eine Zeile pro aktivem Dossier: Name + kurzer Gegenstand -->
- [[{{Dossier}}]] — {{Gegenstand}}

### Archiviert

<!-- Dossiers mit `status: archived` bleiben in `dossiers/` und wandern hierher, solange geschlossene Fälle auf sie verweisen. -->

## Project Knowledge

### Fakten (`knowledge/kb/`)

<!-- Kuratierte Einstiege in atomare `fact`-Notizen (sobald vorhanden) -->

### Stammdaten (`knowledge/masterdata/`)

<!-- Kuratierte Einstiege in nutzereigene Nachschlagedaten (sobald vorhanden) -->

## Fälle

Alle Fälle liegen flach in `cases/` (`{{PREFIX}}-<NNN> <Titel>.md`) und verlinken über `topics:` auf ein oder mehrere Dossiers.

### Entwürfe

<!-- Englisch: ### Draft Cases — geparkte Backlog-Fälle mit status: draft (0 Deliverables, 0 Aufgaben-Checkboxes; verlinken weiterhin auf ≥1 Dossier) -->
