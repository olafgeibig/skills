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
  - "[[+{{Project}}]]"
---

# {{CASE-ID}} {{Title}}

<!-- Opt-in dossiers/ enabled? Replace topics: with ≥1 dossier (["[[Dossier A]]", ...]) and add `Dossier: [[Dossier A]]` directly under H1.
     NO `case_kind:`, NO `dossier_id:`, ZERO `- [ ]` checkboxes (operative tasks live in `backlog/` linked via `-l {{CASE-ID}}` and `--doc`).
     Slim aggregation/MoC hub: concise current status, numbered criteria, hand-maintained `## Log`, and `## Deliverables`; deep detail lives in `cases/activities/` or `cases/artifacts/`.
     `status: draft | open | active | blocked | closed | rejected` (`closed`/`rejected` stay in `cases/`, never archive).
     **Strict YAML:** quote every scalar containing `: `.
     German headings: `## Stand`, `## Kontext & Grundlagen`, `## Ziel & Abschlusskriterien`, `## Log`, `## Ergebnisse`. -->

## Summary

<!-- 2–4 sentences: current state right now. For `blocked`: what it waits on and since when. -->

{{Current state in 2–4 sentences.}}

## Goal & Acceptance Criteria

<!-- Numbered list (`1.`, `2.`, …) ONLY — never Markdown checkboxes `- [ ]`. -->

- **Goal:** {{What should be achieved?}}
- **Acceptance Criteria:**
  1. {{Concrete, verifiable criterion}}

<!-- Optional (on-demand / per AGENTS.md): ## Verification
| Criterion | Verdict | Evidence |
|---|---|---|
| 1. ... | true / false / null | [[Source]] — "..." | -->

## Log

<!-- Hand-maintained chronological list: `- YYYY-MM-DD — **<Type>** [[Link]] — short outcome`
     Types: Document, Transcript, Extract, Research, Analysis, Note, Artifact, Decision.
     One-line routine events without a separate note are allowed. -->

- {{YYYY-MM-DD}} — **Note** — Case opened.

## Deliverables

<!-- Links to `cases/artifacts/` and promoted `knowledge/facts/` notes resulting from this case. -->
