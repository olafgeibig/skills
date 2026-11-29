---
description: "Stammdaten zu {{Thema}}"
type: masterdata
class: contact
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[+{{Projekt}}]]"
---

# {{Thema}}

<!-- Datei: `knowledge/masterdata/<Thema>.md` (KEIN `status:`, KEIN `case_id:`, KEIN `dossier_id:`).
     Stammdaten sind Werte, die weiter gelten, auch wenn nichts passiert (`references/masterdata.md`).
     `class:` = `contact` (Gegenseiten & Erreichbarkeit) | `asset` (Objekte, Verträge, Konten, laufende Kosten) | `schedule` (nur bevorstehende feste Termine).
     Struktur: `##` gruppiert nach Rolle der Gegenseite oder Teil des Objekts, `###` ist der einzelne Eintrag.
     Bei Kontakten steht der Zugangsweg oben („nur per Brief“, „E-Mail nur für Anfragen“).
     Nutzereigen: der Agent liest, zitiert per `[[Wikilink]]` und ändert Werte nur auf ausdrückliche Anweisung.
     In place ersetzen: KEINE Vorgänge, KEIN Status, KEINE Historie, KEINE Aufgaben/Checkboxes (`- [ ]`). -->

## {{Rolle oder Objektteil, z. B. Behörden / Vertrag}}

### {{Stelle oder Eintrag}}

- **Zugangsweg:** {{z. B. nur per Brief / E-Mail nur für Anfragen / Portal}}
- **Anschrift:** {{Straße, PLZ Ort}}
- **Kontakt:** {{Ansprechpartner, Telefon, Fax, E-Mail}}
- **Kennung:** {{Aktenzeichen / Kundennummer / Vertragsnummer}}
- **Stand:** {{YYYY-MM-DD}} ({{Fundstelle}})
