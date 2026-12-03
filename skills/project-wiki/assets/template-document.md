---
description: "Document note: {{one line on what the document is and who issued it}}"
type: document
status: raw
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
source: "{{relative path, URL, or location of the original}}"
sha256: ""
tags:
  - project/{{x}}
topics:
  - "[[{{entry_hub}}]]"
---

# {{Title}}

<!-- Header rules:
     - Destination: sources/raw/documents/ (record-storage items), articles/ (web articles, online docs), papers/ (research papers, studies, e-books).
       File name: YYYY-MM-DD <Title>.md, using the date on the document, not the scan date.
     - type: document, or transcript for a recorded meeting or call.
     - status: raw, or incomplete for partial scans, paywalled captures, or truncated extracts. For incomplete, add a warning directly under H1.
     - No case_id, no dossier_id, no sources: array, no processing flags in the frontmatter.
     - Quote every YAML scalar that contains ": " (description, source, attachment).
     - The body is verbatim and immutable after ingest.
     - Find unprocessed sources through incoming links, not through frontmatter. -->

{{Converted full text.}}
