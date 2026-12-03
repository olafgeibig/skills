# {{Project}} — Project Context

<!-- Template for a product-project (product-project v2.0.0). Fill it per project. The five sections
     follow hermes-projects. Language follows the project's area; YAML schema keys and values stay English. -->

## Purpose

{{One paragraph: the product or solution, its scope, and what Cases and Epics cover. No note lists here.}}

## Setup

Projektform: vault
Containertyp: vault
Projekttyp: product-project
case_prefix: {{PREFIX}}
wiki_root: projects/{{x}}/
entry_hub: +{{X}}
exclude_subpaths: [backlog/, cases/]
<!-- Add dossiers/ to exclude_subpaths when dossiers: enabled.
     Add sources/raw/communication/ when communication intake is enabled.
     wiki_root_prefix is derived from wiki_root and is not declared separately. -->
dossiers: {{disabled | enabled}}

- **Notes:** this directory (vault `{{VaultName}}`)
- **Backlog:** `backlog/` (`Backlog.md`, `--no-git`, task prefix `{{PREFIX}}T`, statuses To Do | In Progress | Review | Done)
- **Epics:** {{enabled — `dossiers/` holds Epic hubs, 1 Dossier = 1 Milestone | disabled — milestones omitted}}
- **Communication intake:** {{enabled — `sources/raw/communication/` (scalar `case_id`) | disabled}}
- **Language:** {{Language}} (YAML schema keys and values English; titles, headings, and prose {{Language}})

### Mandatory Skills

Load `hermes-projects`, `product-project`, `project-wiki`, `vault-ops`, and `turbovault-use` before working here.
`project-wiki` owns `sources/` and `knowledge/`; `product-project` owns Cases, Epics, the Backlog, and the digest. Project-specific deviations live only in this file.

## Important Resources

<!-- Three to seven pointers, each with a reason ("open before ..."). -->

- `[[+{{X}}]]` — entry hub (Knowledge, Epics when enabled, Cases)
- `[[Tasks {{X}}]]` — read-only task digest rendered from `backlog/` (DE: `[[Aufgaben {{X}}]]`)
- `[[Chronology {{X}}]]` — project milestones (DE: `[[Chronologie {{X}}]]`)
- `[[Knowledge {{X}}.base]]` — live view of the Review Queue, Facts, and Masterdata

## Rules

Case anatomy, ticket flow, artifact contracts, and the Gate-A triggers belong to `product-project`. Source, fact, and grounding rules belong to `project-wiki`. Project-specific rules only:

- **Publication:** {{Target or "none"}}. `wiki/` belongs exclusively to `vault-wiki`.
- **TurboVault only:** All vault note reads and writes in this directory go through TurboVault (`vault="{{VaultName}}"`). Active edits inside `backlog/` run exclusively through the `backlog` CLI.
- **Standing collection Cases:** {{e.g. `[[{{PREFIX}}-009 Chores and Maintenance]]` and `[[{{PREFIX}}-010 Bugs and Fixes]]` — or none}}
- **Labels:** {{Project workstream or topic labels registered in `backlog/config.yml`, or none}}
<!-- Optional overrides (uncomment and specify only when needed):
- **Gate-A triggers:** project-specific promotion exclusions.
- **Verification:** tighten or relax Tier-2 triggers per project risk.
- **Legacy audit log:** opt in explicitly only if a `KB Log` is required. -->

## Extending the Rules

Vault conventions belong to the vault `AGENTS.md`; methodology belongs to `product-project`; KB rules belong to `project-wiki`.
When project-specific rules outgrow a single page, create `conventions.md` as a full vault note and link it here in the same change.
