---
description: "{{Was das für ein Dokument ist und von wem — eine Zeile}}"
type: document
status: raw
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
source: "{{Relativer Pfad, URL oder Fundstelle des Originals}}"
sha256: ""
case_id: ""
tags:
  - project/{{x}}
topics:
  - "[[{{+Projekt oder CASE-ID Fall-Titel}}]]"
---

# {{Titel}}

<!-- KOPF:
     - DMS-Dokument / Web-Artikel / Research-Paper → `sources/raw/documents/` | `articles/` | `papers/YYYY-MM-DD <Titel>.md`
       (`case_id:`-Zeile KOMPLETT entfernen, `topics: ["[[+{{Projekt}}]]"]`)
     - Substanzielle Fall-Kommunikation (E-Mail-Thread, Telefon-/Meeting-Transkript, Chat, Fax) → `sources/raw/communication/YYYY-MM-DD <Titel>.md`
       (`case_id: "<CASE-ID>"` PFLICHT, KEIN `<CASE-ID>`-Präfix im Dateinamen, `topics: ["[[<CASE-ID> <Fall-Titel>]]"]`)
     - `status: raw | incomplete` (bei unvollständigem Scan, Paywall oder fehlendem E-Mail-Anhang `incomplete` setzen und Warnung oben einfügen).
     - **Strenges YAML:** jeden Skalar mit `: ` (`description`, `source`, `attachment` usw.) in Anführungszeichen setzen.
     - Datum im Dateinamen = Datum AUF dem Dokument (nicht Scandatum); Zugangs-/Zustelldatum im Fall festhalten.
     - Body ist WÖRTLICH und unveränderlich (einzige Ausnahme: wachsender E-Mail-Thread via `scripts/eml_to_md.py`).
     - Keine Verarbeitungs-Flags ins Frontmatter (unverarbeitete Rohquellen in `documents/`/`articles/`/`papers/` per `get_links(path, direction="incoming")` finden).
     - E-Mail-Threads: zusätzlich `document_type: email`, `retrieved:`, `messages:` und ggf. `attachment:` (`references/correspondence.md`).
     - Transkripte: `type: transcript`, sonst identisch. -->

{{Konvertierter Volltext.}}
