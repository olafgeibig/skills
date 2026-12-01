---
description: "Abgeleitete Quelle / Aktivität — {{kurze Einordnung}}"
type: extract
status: current
as_of: {{YYYY-MM-DD}}
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
case_id: ""
superseded_by: ""
tags:
  - project/{{x}}
topics:
  - "[[+{{Projekt}}]]"
---

# {{Titel}}

<!-- Case: [[<CASE-ID> <Fall-Titel>]] -->
<!-- Verwendung:
     - `sources/derived/`: `type: extract | research | analysis`, `case_id:`-Zeile entfernen, `as_of:` setzen,
       `Case:`-Kommentar oben entfernen, `topics: ["[[+{{Projekt}}]]"]`. Nur anlegen, wenn eine große/mehrteilige
       Quelle oder Quellen-übergreifende Analyse einen Zwischenschritt braucht (Default: direkt `sources/raw → knowledge/facts`).
     - `cases/activities/`: `type: extract | research | analysis | note`, Dateiname `<CASE-ID> YYYY-MM-DD <Titel>.md`,
       `case_id: "<CASE-ID>"`, `topics: ["[[<CASE-ID> <Fall-Titel>]]"]`, `Case:`-Zeile oben aktiv einkommentieren,
       `as_of:` optional/weglassen.
     - `status: current | superseded` (`superseded_by: "[[...]]"` bei `superseded`).
     - KEIN `dossier_id:`, KEIN `sources:`-Array im Frontmatter, KEINE Checkboxes (`- [ ]`).
     - **Strenges YAML:** jeden Skalar mit `: ` in Anführungszeichen setzen.
     - Grounding-Regel: Jede substanzielle Aussage muss über `## Quellen` (EN: `## Citations`) belegt sein;
       bei großen Rohquellen sind Abschnitt, Seite, Zeitstempel oder kurzes wörtliches Zitat Pflicht. -->

## Kurzfassung

<!-- Englisch: ## Summary. Kernaussagen in 2–4 Sätzen (bei `research` inkl. Prüftiefe). -->

{{Kernaussagen.}}

## Inhalt

<!-- Englisch: ## Content / ## Facts / ## Analysis. Verifizierte Fakten sauber von Annahmen trennen; kein unbelegtes Weltwissen ergänzen. -->

- {{Belegte Aussage}}

<!-- *Verified YYYY-MM-DD (verifier subagent): X/X claims grounded against Citations.* -->

## Quellen

<!-- Englisch: ## Citations. Pflichtanker (Abschnitt, Seite, Zeitstempel oder kurzes Zitat) bei großen Rohquellen. -->
- [[{{YYYY-MM-DD Rohquelle}}]] — S. {{12}}, "{{kurzes wörtliches Zitat}}"
