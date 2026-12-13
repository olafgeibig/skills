---
description: "{{Prägnanter Einzelsatz zu Themenbereich, Ziel und Abgrenzung}}"
type: dossier
status: active
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags: []   # project-defined semantic tags per AGENTS.md
---

# {{Dossier-Titel}}

<!-- KEIN `dossier_id:`, KEIN `case_id:`. Identität ist der `[[Wikilink]]`.
     `status: active | archived` (`archived` bleibt in `dossiers/`, solange geschlossene Fälle darauf verweisen;
     erst bei 0 eingehenden Links nach `archive/` verschieben).
     KEIN `## Stand` / `## Status`, KEIN `## Aufgaben` / `## Tasks`, KEINE Checkboxes (`- [ ]`), KEINE Historie.
     Englisch: `## Cases` (`### Active` / `### Draft` / `### Closed`), `## Reference Knowledge`, `## Key Documents`. -->

{{Worum es in diesem Dossier geht und welches Ziel verfolgt wird — 2–4 Sätze.}}

## Fälle

### Aktiv

<!-- Ein Case darf in einem oder mehreren Dossiers erscheinen (N:M, gespiegelt in `cases/` `dossiers:`). -->
- [[{{CASE-ID}} {{Fall-Titel}}]] (`open`)

### Entwürfe

<!-- Englisch: ### Draft — geparkte Backlog-Fälle mit `status: draft` (0 Deliverables, 0 Aufgaben-Checkboxes). -->

### Abgeschlossen

<!-- Abgeschlossene Fälle (`closed`) bleiben in `cases/` und wandern hierher. -->

## Grundlagenwissen

<!-- Kuratierte N:M-Links zu `knowledge/facts/` und zugehörigen `knowledge/masterdata/`. -->

## Dokumente

<!-- Nur zentrale Schlüsseldokumente (z. B. Gutachten, Testament, Vertrag) mit kurzem Grund — keine laufende Korrespondenz. -->
