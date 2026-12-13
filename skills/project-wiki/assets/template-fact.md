---
description: "{{Concise one-sentence synthesis of the topic, scope, and current state}}"
type: fact
status: draft
review_state: unverified
as_of: {{YYYY-MM-DD}}
# stale_after: "YYYY-MM-DD"
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
# generated:
#   by: agent
#   at: "{{YYYY-MM-DDTHH:MM:SSZ}}"
# verified: []
tags: []                      # project-defined semantic tags per AGENTS.md (legacy shared vaults add project/{{x}} and topics: ["[[{{entry_hub}}]]"])
---

# {{Fact Title}}

<!-- Header rules (Option 2a Synthesis Hub + OKF v0.3):
     - No scope:, no case_id:, no dossier_id:, no sources: array, zero checkboxes.
     - status: draft | stable | deprecated (OKF lifecycle).
     - review_state: unverified | grounded | reviewed | stale | disputed (epistemic state).
     - Active coupling (status != deprecated):
         * review_state: unverified <-> status: draft
         * review_state: grounded | reviewed | stale | disputed <-> status: stable
       Retired/replaced fact -> status: deprecated + superseded_by: (retaining historical review_state and reviewed_on:).
     - Optional stale_after: "YYYY-MM-DD" review horizon orthogonal to evidence_quality (OKF §5.5: set only when time-bound or volatile, omit or "" when stable — never invent a date); optional open_contradictions: (tracks synthesis disputes only — claim-level ### CTR-xx blocks live inside knowledge/claims/*.md).
     - Optional synthesis-level OKF provenance (block YAML): generated (by: agent), verified[] (by: "human:<id>" only on explicit human approval; never encode contradictions in verified[]).
     - Independent synthesis review (Option A): parent Fact review_state tracks ## Summary and comparison tables independently of child claims, re-flagging only when synthesis prose/tables change or a child claim becomes disputed or stale.
     - Zero claim prose duplication: atomic claims live in knowledge/claims/*.md and render live via the embedded ```base block under ## Claims. No render scripts and no ### CLM-xx blocks here. -->

## Summary

<!-- Topic-level synthesis in 1–3 sentences. Optionally add a compact cross-claim comparison table below when multiple claims compare tiers, limits, or rules. -->

{{Current topic-level synthesis.}}

## Claims

```base
filters:
  and:
    - file.inFolder("{{wiki_root_prefix}}knowledge/claims")
    - file.hasLink(this.file)
    - 'status != "deprecated"'
properties:
  claim_id:
    displayName: ID
  evidence_quality:
    displayName: Evidence Quality
  status:
    displayName: Status
  review_state:
    displayName: Review
  as_of:
    displayName: As Of
  stale_after:
    displayName: Stale After
  description:
    displayName: Claim
views:
  - type: table
    name: "Claims"
    order:
      - claim_id
      - file.name
      - evidence_quality
      - status
      - review_state
      - as_of
      - stale_after
      - description
    sort:
      - property: claim_id
        direction: ASC
```

## Related

<!-- Horizontal links to related fact and masterdata notes. -->

- [[{{Related fact or masterdata}}]] — {{short reason}}

## Citations

<!-- Key synthesis-level citations (granular claim citations live in knowledge/claims/*.md). -->

- **{{Primary Official / Primary Report / Empirical / Community / Project Context}}:** [[{{YYYYMMDD Raw source}}#{{Plain Section}}]] — "{{short verbatim quote}}"
