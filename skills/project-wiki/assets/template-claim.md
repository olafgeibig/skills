---
description: "{{Concise one-sentence proposition without an 'Atomic claim — ' prefix}}"
type: claim
fact: "[[{{Parent Fact Title}}]]"
claim_id: "{{CLM-ID}}"
evidence_quality: medium
status: draft
review_state: unverified
as_of: {{YYYY-MM-DD}}
# stale_after: "YYYY-MM-DD"
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
open_contradictions: 0
generated:
  by: agent
  at: "{{YYYY-MM-DDTHH:MM:SSZ}}"
verified: []
tags: []                      # project-defined semantic tags per AGENTS.md (legacy shared vaults add project/{{x}} and topics: ["[[{{entry_hub}}]]"])
---

# {{Short Claim Title}}

Fact: [[{{Parent Fact Title}}]] · ID: `{{CLM-ID}}` · Evidence Quality: `{{high | medium | low}}`

<!-- Header rules:
     - File: knowledge/claims/<CLM-ID> <Short Claim Title>.md (project-wide unique sequential CLM-001, CLM-002, ...; comma-free; no '<Short Fact Stem> - ' prefix; no Draft/Entwurf/WIP/Final).
     - description: direct one-sentence proposition without any 'Atomic claim — ' prefix. Quote any YAML scalar containing ': '.
     - evidence_quality: high | medium | low (orthogonal to review_state and status), derived from ## Citations:
         * high: >= 2 independent primary, official, or empirical sources (never circular copies).
         * medium: 1 authoritative primary/official source OR an uncorroborated empirical measurement alone (incl. composite claims whose parts each rest on 1 primary/empirical source).
         * low: 1 informal/community/secondary report or circular copies of one origin.
       Derived/composite claims inherit the weakest component level unless split.
     - Zero sources: array and zero source_count: in frontmatter (provenance lives exclusively in body ## Citations).
     - status: draft | stable | deprecated. review_state: unverified | grounded | reviewed | stale | disputed.
     - Coupling (active claims, status != deprecated):
         * review_state: unverified <-> status: draft
         * review_state: grounded | reviewed | stale | disputed <-> status: stable
       Retired/replaced claim -> status: deprecated + superseded_by: (retaining historical review_state and reviewed_on:).
     - stale_after: optional YYYY-MM-DD review horizon orthogonal to evidence_quality ("check again" != "weak/false"; OKF §5.5). Set only when the subject itself is time-bound or volatile (e.g., dynamic pricing/quotas/capacity, fast-moving CLI/tool defaults, contractual or statutory expiry dates); omit or leave "" for stable/timeless rules — never invent an artificial expiry date.
     - generated / verified[] (block YAML, never {} flow syntax): on Tier-2 grounding append by: agent + at: "..."; ONLY on explicit human approval append by: "human:<id>" + at: "..." and set reviewed_on:. Never encode contradictions in verified[].
     - Contradictions: on conflict, set review_state: disputed (keeping status: stable), increment open_contradictions:, and add ### CTR-xx under ## Contradictions here (never duplicate CTR-xx in the parent Fact).
     - Citations: prefix each bullet with its evidence type (**Empirical:** / **Primary Official:** / **Primary Report:** / **Community:** / **Project Context:**); keep #Section anchors plain without inline backticks (`read_note(heading_equals=...)` parity); short single-section raw sources lacking '##' may cite [[Source]] — "quote" directly; use L<start>–L<end> only with sha256-pinned immutable local files. -->

## Statement

{{1–3 atomic, verifiable sentences stating the claim and its scope.}}

## Citations

- **{{Primary Official / Primary Report / Empirical / Community / Project Context}}:** [[{{YYYYMMDD Raw source}}#{{Plain Section}}]] — "{{1–2 line verbatim quote}}"
