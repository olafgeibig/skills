---
description: "Case {{CASE-ID}} — {{one sentence on topic and goal}}"
type: case
case_id: "{{CASE-ID}}"
status: open
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[{{Dossier}}]]"
---

# {{CASE-ID}} {{Title}}

Dossier: [[{{Dossier}}]]

<!-- Dossier Case hub (slim aggregation/MoC hub; deep detail lives in cases/activities/ or cases/artifacts/).
     - topics: at least one dossier wikilink (N:M). Two or more dossiers: topics lists all of them and the
       header reads `Dossiers: [[A]], [[B]]`. Mirror each dossier's `## Cases` / `## Fälle` entry.
     - NO dossier_id, NO case_kind. Child files link back via topics: [[{{CASE-ID}} {{Title}}]].
     - status: draft | open | active | blocked | closed | rejected. Closed and rejected cases stay in cases/.
     - ZERO `- [ ]` checkboxes in this file. Operative tasks live in backlog/ (milestone "{{CASE-ID}} {{Title}}").
     - Strict YAML: quote every scalar containing `: `.
     - German headings for DE projects: ## Stand, ## Kontext & Grundlagen, ## Log, ## Ergebnisse,
       ## Ziel & Abschlusskriterien, ## Aufgaben. -->

## Status

<!-- 2–4 sentences: where the case stands now. For `blocked`: name the blocker and since when.
     No chronology (that is ## Log), no detailed knowledge (that is knowledge/ or cases/activities/). -->

{{Current state in 2–4 sentences.}}

## Context & Foundations

<!-- Why this case exists and what it depends on. Link knowledge/ and sources/ notes instead of copying them. -->

{{Why this case is run and what it depends on.}}

## Log

<!-- Hand-maintained, NEWEST FIRST: `- YYYY-MM-DD HH:MM — **<Type>** [[Link]] — outcome`
     Types: Document, Transcript, Extract, Research, Analysis, Note, Artifact, Decision.
     One-line routine events without a separate note are allowed. -->

- {{YYYY-MM-DD HH:MM}} — **Note** — Case opened.

## Deliverables

<!-- Links to cases/artifacts/ and to knowledge/facts/ or sources/derived/ notes produced by this case. -->

## Goal & Acceptance Criteria

<!-- Numbered list (`1.`, `2.`, …) ONLY — never Markdown checkboxes `- [ ]`, or the Tasks plugin captures them. -->

1. {{Concrete, verifiable acceptance criterion}}

<!-- Optional (on demand, or per AGENTS.md): ## Verification
| Criterion | Verdict | Evidence |
|---|---|---|
| 1. ... | true / false / null | [[Source]] — "..." | -->

## Tasks

<!-- Link the case milestone or the rendered digest, e.g. [[Aufgaben {{Projekt}}]]. No task copies, no checkboxes. -->
