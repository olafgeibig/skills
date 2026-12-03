---
description: "Curated project fact: {{topic}}"
type: fact
status: unverified
as_of: {{YYYY-MM-DD}}
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
reviewed_on: ""
superseded_by: ""
tags:
  - project/{{x}}
topics:
  - "[[{{entry_hub}}]]"
---

# {{Fact Title}}

<!-- Header rules:
     - No scope:, no case_id:, no dossier_id:, no sources: array, zero checkboxes.
     - status: unverified | grounded | reviewed | stale | disputed | superseded.
     - Optional integer open_contradictions: (omit, or 0, when there is no conflict; 1 or more while ### CTR-xx blocks are open under opt-in ### CLM-xx anchors).
     - New facts start as status: unverified. Isolated Tier-2 grounding (100% true against complete primary citations) sets status: grounded (reviewed_on: stays empty).
     - Only explicit user approval sets status: reviewed and reviewed_on: YYYY-MM-DD.
     - An agent edit that changes substance resets status: unverified and clears reviewed_on:.
     - Exception: a pure additive citation confirmation (## Citations entry plus as_of: bump), or a non-substantive see-also link under ## Related, keeps reviewed and reviewed_on:.
     - The body states the current state only. No inline history. The review queue is Knowledge <X>.base.
     - Conflict with a reviewed fact: do not overwrite it.
       - Whole-note conflict: set status: disputed (clearing reviewed_on:) and insert the callout below directly under H1.
       - Scoped conflict on ### CLM-xx anchors: keep reviewed and reviewed_on:, increment open_contradictions:, and add ### CTR-xx under ## Contradictions. After a human resolves it, delete the CTR block and never reuse its ID.
     - Optional host hint: a host workflow may link this fact from its own hubs (for example a reference section of a dossier). The wiki does not require it.

     > [!warning] Disputed — awaiting human resolution
     > - **Existing claim:** <claim A> ([[Source A]] — "<short verbatim quote>")
     > - **Conflicting claim:** <claim B> ([[Source B]] — "<short verbatim quote>")
     > - **Resolution needed:** Which claim reflects current truth?
-->

## Summary

<!-- Current state in 1–3 sentences. -->

{{Current state.}}

## Facts

<!-- Topic- or concept-centred, never a 1:1 summary of one source. Atomic, grounded statements. -->

- {{Atomic, grounded statement}}

## Related

<!-- Horizontal links to related fact and masterdata notes. -->

- [[{{Related fact or masterdata}}]] — {{short reason}}

## Citations

<!-- Mandatory anchors (section, page, timestamp, or a short quote) for large raw sources. -->

- [[{{YYYY-MM-DD Raw source}}]] — §/{{section}}, "{{short verbatim quote}}"
