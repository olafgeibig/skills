# {{Project}} — Project Context

<!-- Template. The five sections belong to hermes-projects and are not redefined here;
     this file fills them for a knowledge-project (v1.0.0). Language follows the project's area;
     YAML schema keys/values stay English. -->

## Purpose

{{One paragraph describing the domain, objective, and scope of this knowledge project. No note lists or numbers.}}

## Setup

Projektform: vault
Containertyp: vault
Projektverzeichnis: `projects/{{x}}/` — entry `+{{Project}}.md`
Projekttyp: knowledge-project
case_prefix: {{PREFIX}}

- **Notes:** this directory (Vault `{{VaultName}}`)
- **Backlog:** `projects/{{x}}/backlog/` (`Backlog.md`, `--no-git`, task prefix `{{PREFIX}}T`)
- **Original storage:** {{Path per machine if applicable; otherwise omit}}
- **Opt-in modules:** `backlog: enabled`, `dossiers: disabled`, `correspondence: disabled`, `document-review: disabled`
- **Language:** {{Language}} (YAML schema keys/values English; titles, headings, and prose {{Language}})

### Mandatory Skills

Load `hermes-projects`, `knowledge-project`, `vault-ops`, and `turbovault-use` before working here.
The three-pillar layout (**Sources**, **Knowledge**, **Cases**), vault-hosted `backlog/`, two-gate KB promotion, two-tier verification, and TurboVault-native lint apply; project-specific deviations live only here.

## Important Resources

<!-- Three to seven pointers, each with a reason ("open before ..."). Full inventory lives in +{{Project}}.md. -->

- `[[+{{Project}}]]` — entry MoC (Knowledge, opt-in Dossiers, Cases)
- `[[Tasks {{Project}}]]` — read-only task overview rendered from `backlog/` (DE: `[[Aufgaben {{Project}}]]`)
- `[[Chronology {{Project}}]]` — project milestones (DE: `[[Chronologie {{Project}}]]`)
- `[[Knowledge {{Project}}.base]]` — live Obsidian Base view (Review Queue, Facts, Masterdata)

## Rules

Note classes, folder matrix, routing, two-gate promotion, `## Citations`/`## Quellen`, `backlog/` write-ownership, and verification: skill `knowledge-project`. Project-specific rules only:

- **Publication:** {{Target or "none"}}. `wiki/` belongs exclusively to `vault-wiki`.
- **TurboVault only:** All vault note reads/writes in this directory go through TurboVault (`vault="{{VaultName}}"`). Active edits inside `backlog/` run exclusively through the `backlog` CLI (`references/backlog.md`).
<!-- Optional — Project-specific KB promotion overrides:
- **KB Promotion:** topics always promoted to `knowledge/facts/` or explicitly excluded. -->
<!-- Optional — Verification gate overrides:
- **Verification:** tighten or relax Tier-2 triggers per project risk. -->
<!-- Optional — Legacy audit log (`KB Log <X>.md`): opt in explicitly only if needed (default: `Knowledge <X>.base`). -->

## Extending the Rules

Vault conventions → vault `AGENTS.md`; methodology → `knowledge-project`.
When project-specific rules outgrow a single page, create `conventions.md` as a full vault note and link it here in the same change.
