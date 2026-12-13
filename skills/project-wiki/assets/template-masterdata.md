---
description: "{{Concise one-sentence summary of the entity, role, and accepted channel or lookup scope}}"
type: masterdata
class: contact                # contact | asset | system | schedule | glossary
status: draft                 # draft | stable | deprecated (user-entered: stable; agent-proposed: draft)
review_state: unverified      # unverified | reviewed | stale (never grounded; user-entered: reviewed)
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""               # YYYY-MM-DD when review_state is reviewed; empty when unverified
# superseded_by: ""           # required when status: deprecated (if replaced)
# verified:                   # optional block YAML on human confirmation
#   - by: "human:<id>"
#     at: "{{YYYY-MM-DDTHH:MM:SSZ}}"
tags: []                      # project-defined semantic/domain tags per AGENTS.md (e.g. behoerden, finanzen, gesundheit, haus)
---

# {{Entity Name}}

<!-- File: knowledge/masterdata/<Entity>.md (atomic 1-entity-per-file default; stable file-level [[Wikilinks]], no #Heading coupling).
     Carve-out: a compact class: system or class: glossary overview table (up to ~15 rows) may stay a single lookup note when splitting would produce thin 2-line stubs.
     - class: contact | asset | system | schedule | glossary (structural facet; domain grouping belongs in tags: per AGENTS.md).
     - OKF lifecycle (zero evidence_quality:, zero grounded, zero sources:, zero case_id:, zero dossier_id:, zero checkboxes, no history):
         * User-entered values: status: stable, review_state: reviewed, reviewed_on: YYYY-MM-DD.
         * Agent-proposed values (e.g., extracted from correspondence): status: draft, review_state: unverified, reviewed_on: "" until human approval.
         * Active coupling (status != deprecated): unverified <-> draft; reviewed | stale <-> stable.
     - Lead every contact note with the accepted channel. Replace values in place and bump updated:. -->

- **Access / Channel:** {{for example: postal mail only; e-mail for enquiries only; portal; URL}}
- **Details:** {{address, contact person(s), phone, fax, e-mail, account or reference ID, or canonical lookup value}}
- **As of:** {{YYYY-MM-DD}} ({{source}})
