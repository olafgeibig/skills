---
description: {{Was das für ein Dokument ist und von wem — eine Zeile}}
type: document
status: raw
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
source: {{Relativer Pfad oder URL des Originals}}   # optional; das Original darf woanders liegen
sha256: {{Prüfsumme des Originals}}                 # optional, falls bekannt
case_id: ""                                         # Pflicht in activities/raw/; weglassen in knowledge/raw/
tags:
- project/{{x}}
topics:
- '[[{{+Projekt oder CASE-ID Fall-Titel}}]]'
---

# {{Titel}}

<!-- KOPF:
     - Grundlagendokument ohne Fall → knowledge/raw/YYYY-MM-DD <Titel>.md (KEIN case_id, topics: [[+<Projekt>]])
     - Fall-Dokument / Mail / Gutachten aus einem Fall → activities/raw/YYYY-MM-DD <Titel>.md
       (case_id: "<CASE-ID>", KEIN <CASE-ID>-Präfix im Dateinamen, topics: [[<CASE-ID> <Fall-Titel>]])
     Datum = Datum AUF dem Dokument, nicht Scandatum.
     Der Body ist die Konvertierung, WÖRTLICH. Keine Abschnitte, keine Korrekturen.
     Relevante Zugangs-/Zustelldaten samt Nachweis im Fall festhalten (Papierdatum ≠ Zugang).
     E-Mail-Threads: zusätzlich `document_type: email`, `retrieved:`, `messages:` und ggf. `attachment:`
     (Details: `references/correspondence.md`).
     Transkripte: `type: transcript`, sonst identisch — keine Audiodatei im Vault. -->

{{Konvertierter Volltext.}}
