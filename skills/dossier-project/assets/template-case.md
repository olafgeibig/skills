---
description: Case {{CASE-ID}} — {{ein Satz zum Thema und Ziel}}
type: case
case_id: "{{CASE-ID}}"
dossier_id: "{{DOSSIER-ID}}"
status: open
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
- project/{{x}}
topics:
- '[[{{Dossier}}]]'
---

# {{CASE-ID}} {{Titel}}

Dossier: [[{{Dossier}}]]

{{Ein bis zwei Sätze: Worum geht es in diesem Fall?}}

## Stand

<!-- 2–4 Sätze: Wo stehe ich JETZT? Bei `blocked`: woran hängt es und seit wann.
     KEINE Chronologie (→ ## Log), KEIN Fach-/Detailwissen (→ knowledge/kb/). -->

{{Aktueller Stand in zwei bis vier Sätzen.}}

## Kontext & Grundlagen

<!-- Warum gibt es diesen Fall, was hängt daran, welches Problem löst er?
     Detailwissen (Paragrafen, Fristen, Eckdaten) lebt in knowledge/kb/ und
     knowledge/masterdata/ und wird hier nur kurz eingeordnet und verlinkt. -->

{{Warum dieser Fall geführt wird und woran er hängt.}}

## Log

<!-- Handgepflegte chronologische Liste, NEUESTES OBEN:
     - YYYY-MM-DD — **<Typ>** [[Link]] — Ergebnis / was sich geändert hat
     Auch 1-Zeilen-Vorgänge ohne eigene Datei sind erlaubt.
     check.py / SQL prüfen, dass jede Datei mit dieser case_id hier oder unter Ergebnisse verlinkt ist. -->

- {{YYYY-MM-DD}} — **Note** — Fall eröffnet.

## Ergebnisse

<!-- Links zu artifacts/ sowie zu KB-/Distilled-Notizen, die aus diesem Fall entstanden sind. -->

## Ziel & Abschlusskriterien

<!-- Wann ist dieser Case abgeschlossen? Nummerierte Liste (1., 2., …) verwenden —
     KEINE Markdown-Checkboxes (- [ ]), sonst erfasst das Obsidian Tasks Plugin sie als Aufgaben. -->

1. {{Konkretes, prüfbares Abschlusskriterium}}

## Aufgaben

<!-- Neueste Aufgaben immer OBEN. Nur Aufgaben dieses Falls. -->

- [ ] 🆔 {{kurz-id}} {{Aufgabe}} #{{action}}
