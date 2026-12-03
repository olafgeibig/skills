---
description: "Epic {{Epic Title}} — {{one line on the product area}}"
type: dossier
status: active
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[+{{X}}]]"
---

# {{Epic Title}}

<!-- Long-lived product-area Epic hub (dossiers/ when dossiers: enabled). Filename = title = milestone title.
     1 Epic = 1 Backlog milestone with this exact title (`backlog milestone add "{{Epic Title}}" -d "Dossier: [[{{Epic Title}}]]"`).
     status: active | archived. Keep an archived Epic in dossiers/ while any Case links it; move it to archive/ only at 0 inbound links.
     No history, no Summary log, zero checkboxes. Canonical Case sections are English. -->

{{What product area this Epic covers, the aim it serves, and the boundary to neighbouring Epics — 2–4 sentences.}}

## Cases

### Active

<!-- Cases with status open | active | blocked. One wikilink per line; a Case may sit in several Epics. -->
- [[{{CASE-ID}} {{Case Title}}]] — `open`

### Draft

<!-- Parked Cases with status draft. -->

### Closed

<!-- Cases with status closed | rejected stay here and never move to archive/ while linked. -->

## Reference Knowledge

<!-- Curated links to knowledge/facts/ and knowledge/masterdata/ that apply across this Epic. -->

## Key Documents

<!-- CON and SPEC baselines (or other key sources) that define the accepted design of this Epic. -->
