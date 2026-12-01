---
description: "Kuratierter Projektfakt zu <Thema>"
type: fact
scope: domain
status: draft
as_of: YYYY-MM-DD
updated: YYYY-MM-DD
reviewed_on: ""
superseded_by: ""
tags:
  - project/<x>
topics:
  - "[[+<X>]]"
---

# <Fakt-Titel>

<!-- scope: domain | solution.
     status: draft | reviewed | stale | disputed | superseded.
     Optionaler Integer-Skalar `open_contradictions:` (weglassen oder 0 wenn konfliktfrei; >= 1 für offene `### CTR-xx`-Blöcke bei opt-in `### CLM-xx`-Ankern).
     Kalibriertes Review-Gate: Substanzielle Agent-Edits setzen status: draft (und leeren reviewed_on);
     nur menschliche Freigabe setzt reviewed + reviewed_on.
     Ausnahme: Rein additive Quellenbestätigung (Ergänzung in ## Quellen + as_of-Bump) oder ein nicht-substanzieller See-also-Link unter ## Verwandte Fakten / ## Related ohne Body-Änderung erhält reviewed + reviewed_on.
     Nur Ist-Zustand im Body — keine Inline-Historie; Review-Queue über `Knowledge <X>.base` (optional `KB Log <X>.md` nur bei Opt-in in `AGENTS.md`).
     Bei Widerspruch gegen reviewed-Fakt nicht überschreiben:
     - Ohne CLM-Anker / Kernthese betroffen: status: disputed setzen und Callout direkt unter H1 einfügen.
     - Bei opt-in `### CLM-01 <Kurztitel>`-Ankern: status: reviewed + reviewed_on erhalten, `open_contradictions:` hochzählen und `### CTR-01 <Kurztitel>` unter `## Widersprüche` (EN: `## Contradictions`) mit Callout anlegen; nach menschlicher Klärung CTR-Block löschen (ID nie wiederverwenden), Klärung in `## Quellen` festhalten und `open_contradictions:` reduzieren/entfernen.
     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth? -->

## Kurzfassung

<!-- Aktueller Stand in 1–3 Sätzen. -->

## Fakten

<!-- Themen-/Konzept-zentriert (keine 1:1 Quellen-Zusammenfassung). Atomare, belegte Aussagen mit Quellenbezug in ## Quellen (Englisch: ## Citations). -->

## Verwandte Fakten

<!-- Englisch: ## Related (optional, aber empfohlen für horizontale Navigation im Wissensgraphen: Links zu verwandten fact- und masterdata/-Notizen). -->
- [[Verwandter Fakt oder Stammdaten]] — kurzer Bezug

## Quellen

<!-- Englisch: ## Citations. Pflichtanker (Abschnitt, Zeitstempel oder kurzes Zitat) bei großen/mehrteiligen Rohquellen. -->
- [[YYYY-MM-DD Destillierte Quelle oder Rohquelle]] — §/<Abschnitt>, "<kurzes wörtliches Zitat>"
