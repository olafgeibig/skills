---
description: {{Welchen Bereich diese Stammdaten abdecken — eine Zeile}}
type: masterdata
class: contact   # contact | asset | schedule
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
- project/{{x}}
topics:
- '[[+{{Projekt}}]]'
---

# {{Thema}}

<!-- KOPF: Datei `knowledge/masterdata/<Thema>.md` (kein case_id-Präfix).
     Stammdaten sind Werte, die weiter gelten, auch wenn nichts passiert (siehe references/masterdata.md).
     `class:` trennt `contact` (Gegenseiten & Erreichbarkeit), `asset` (Objekte, Verträge, Konten, laufende Kosten)
     und `schedule` (nur noch bevorstehende feste Termine).
     Struktur: `##` gruppiert nach Rolle der Gegenseite oder Teil des Objekts, `###` ist der einzelne Eintrag.
     Bei Kontakten steht der Zugangsweg oben („nur per Brief“, „E-Mail nur für Anfragen“).
     Sie gehören dem User: der Agent liest, zitiert und legt auf Anweisung an — Werte ändert er nicht.
     In place ersetzen: KEINE Vorgänge, KEIN Status, KEINE Historie, KEINE Aufgaben. -->

## {{Rolle oder Objektteil, z. B. Behörden / Vertrag}}

### {{Stelle oder Eintrag}}

- **Zugangsweg:** {{z. B. nur per Brief / E-Mail nur für Anfragen / Portal}}
- **Anschrift:** {{Straße, PLZ Ort}}
- **Kontakt:** {{Ansprechpartner, Telefon, Fax, E-Mail}}
- **Kennung:** {{Aktenzeichen / Kundennummer / Vertragsnummer}}
- **Stand:** {{YYYY-MM-DD}} ({{Fundstelle}})
