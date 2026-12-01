---
description: "Case {{CASE-ID}} — {{ein Satz zum Thema und Ziel}}"
type: case
case_id: "{{CASE-ID}}"
status: open
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[{{Dossier}}]]"
---

# {{CASE-ID}} {{Titel}}

Dossier: [[{{Dossier}}]]

<!-- KEIN `dossier_id:` — N:M-Zuordnung zu ≥1 Dossier erfolgt über `topics:` (z. B. `["[[Dossier A]]", "[[Dossier B]]"]`)
     und wird oben als `Dossier:` / `Dossiers:` gespiegelt.
     Schlanker Aggregations-/MoC-Hub: knapper Ist-Stand, Kriterien und Verlinkungen; Detailarbeit liegt in `cases/activities/` bzw. `cases/artifacts/`.
     `status: draft | open | active | blocked | closed` (`draft` = geparktes Backlog mit 0 Deliverables und 0 Aufgaben-Checkboxes; `closed` bleibt in `cases/`, nie archivieren).
     **Strenges YAML:** jeden Skalar mit `: ` in Anführungszeichen setzen.
     Englisch: `## Status`, `## Context & Foundations`, `## Log`, `## Deliverables`, `## Goal & Acceptance Criteria`, `## Tasks`. -->

{{Ein bis zwei Sätze: Worum geht es in diesem Fall?}}

## Stand

<!-- 2–4 Sätze: Wo stehe ich JETZT? Bei `blocked`: woran hängt es und seit wann.
     KEINE Chronologie (→ `## Log`), KEIN Fach-/Detailwissen (→ `knowledge/facts/` oder `cases/activities/`). -->

{{Aktueller Stand in 2–4 Sätzen.}}

## Kontext & Grundlagen

<!-- Warum gibt es diesen Fall, was hängt daran, welches Problem löst er?
     Detailwissen lebt in `knowledge/facts/` und `knowledge/masterdata/` und wird hier verlinkt. -->

{{Warum dieser Fall geführt wird und woran er hängt.}}

## Log

<!-- Handgepflegte chronologische Liste, NEUESTES OBEN:
     - YYYY-MM-DD — **<Typ>** [[Link]] — Ergebnis / was sich geändert hat
     Typen: Document, Transcript, Extract, Research, Analysis, Note, Artifact.
     Auch 1-Zeilen-Vorgänge ohne eigene Datei (z. B. Routine-Mails) sind erlaubt. -->

- {{YYYY-MM-DD}} — **Note** — Fall eröffnet.

## Ergebnisse

<!-- Links zu `cases/artifacts/` sowie zu `knowledge/facts/`-/`sources/derived/`-Notizen, die aus diesem Fall entstanden sind. -->

## Ziel & Abschlusskriterien

<!-- Wann ist dieser Case abgeschlossen? Nummerierte Liste (`1.`, `2.`, …) verwenden —
     KEINE Markdown-Checkboxes (`- [ ]`), sonst erfasst das Obsidian Tasks Plugin sie als Aufgaben. -->

1. {{Konkretes, prüfbares Abschlusskriterium}}

<!-- Optional (on-demand / per AGENTS.md): ## Verification
| Kriterium | Urteil | Beleg |
|---|---|---|
| 1. ... | true / false / null | [[Quelle]] — "..." | -->

## Aufgaben

<!-- Neueste Aufgaben immer OBEN. Nur Aufgaben dieses Falls (einziger erlaubter Ort für Checkboxes im Projekt). -->

- [ ] 🆔 {{kurz-id}} {{Aufgabe}} #{{action}}
