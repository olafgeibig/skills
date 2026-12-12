---
description: "{{Prägnanter Einzelsatz zu Gegenstand, Zweck und Ergebnis des Dokuments}}"
type: artifact
case_id: "{{CASE-ID}}"
status: draft
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
tags:
  - project/{{x}}
topics:
  - "[[{{CASE-ID}} {{Fall-Titel}}]]"
---

# {{Titel ohne CASE-ID}}

<!-- Datei: `cases/artifacts/<CASE-ID> <Titel>.md` (KEIN `Draft`/`Entwurf`/`WIP`/`Final` im Dateinamen!).
     `status: draft | reviewed | final | superseded` (Tier-2 Grounding Check vor `draft → reviewed` und vor externem Versand).
     KEINE `<CASE-ID>` in der H1-Überschrift, KEIN `sources:`-Array im Frontmatter, KEINE Checkboxes (`- [ ]`).
     `## Quellen` (EN: `## Citations`) steht sauber ganz unten — beim Kopieren/Exportieren von Brief oder E-Mail
     einfach den abschließenden Quellenblock weglassen. -->

{{Inhalt}}

<!-- *Verified YYYY-MM-DD (verifier subagent): X/X claims grounded against Citations.* -->

## Quellen

<!-- Englisch: ## Citations. Einheitliche Quellenliste per `[[Wikilink]]` oder `[Titel](URL)`. -->
- [[{{YYYYMMDD Rohquelle oder <CASE-ID> <Type> <Title>}}]] — {{Abschnitt / Anker}}
