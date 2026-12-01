---
description: "Case <CASE-ID> — <ein Satz zum Thema und Ziel>"
type: case
case_id: "<CASE-ID>"
case_kind: simple
status: open
updated: YYYY-MM-DD
tags:
  - project/<x>
topics:
  - "[[+<X>]]"
---

# <CASE-ID> <Titel>

<!-- case_kind: simple | medium | complex (medium = Case → Concept → Spec ohne REQ/EVA).
     Schlanker Aggregations-/MoC-Hub: knapper Ist-Stand, Kriterien und Verlinkungen; Detailarbeit liegt in `cases/activities/`, `cases/artifacts/` bzw. `cases/product/`.
     status: draft | open | active | done | rejected (draft = geparktes Backlog ohne Deliverables und mit 0 Checkboxes in ## Aufgaben; done bleibt in cases/, nie archivieren).
     Jede Datei, die zu diesem Case gehört (sources/raw/communication/, cases/activities/, cases/artifacts/, cases/product/), trägt case_id: "<CASE-ID>" im Frontmatter. -->

## Kurzfassung

<!-- Aktueller Stand in 2–4 Sätzen (wird in place aktualisiert). -->

## Ziel & Abnahmekriterien

<!-- Englisch: ## Goal & Acceptance Criteria.
     Nummerierte Liste (1., 2., ...) verwenden — keine Markdown-Checkboxes (- [ ]), sonst erfasst das Obsidian Tasks Plugin sie als Aufgaben. -->

- **Ziel:** <!-- Was soll erreicht werden? -->
- **Abnahmekriterien:**
  1. <!-- Konkretes, prüfbares Kriterium -->

<!-- Optional (on-demand / per AGENTS.md): ## Verification
| Kriterium | Urteil | Beleg |
|---|---|---|
| 1. ... | true / false / null | [[Quelle]] — "..." | -->

## Log

<!-- Handgepflegte Bulleted-Liste mit Datum und Typ (nicht automatisch generiert). Format: `- YYYY-MM-DD — **<Type>** [[Link]] — Kurzbeschreibung` (Typen: Document, Transcript, Extract, Research, Analysis, Note, Artifact, Requirement, Concept, Evaluation, Spec). Agent prüft per SQL, ob alle Dateien mit dieser case_id hier oder unter Ergebnisse verlinkt sind. -->
- YYYY-MM-DD — **Extract** [[<CASE-ID> YYYY-MM-DD Aktivität]] — Kurzbeschreibung

## Ergebnisse

<!-- Links zu `cases/artifacts/` sowie zu `cases/product/` (`simple`, `medium` oder `complex` Kette). -->

## Aufgaben

<!-- Offene Aufgaben, die konkret zu diesem Case gehören. -->
