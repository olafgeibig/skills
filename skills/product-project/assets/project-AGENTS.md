# {{Project}} — Project Context

<!-- Template for a product-project (product-project v2.10.0). Fill it per project. The five sections
     follow hermes-projects. Language follows the project's area; YAML schema keys and values stay English. -->

## Purpose

{{One paragraph: the product or solution, its scope, and what Cases and Domains cover. No note lists here.}}

## Setup

Projektform: {{vault | hybrid}}
Containertyp: {{standalone | embedded}}
Projektverzeichnis: `.` — entry hub `+{{X}}.md`
Projekttyp: product-project
case_prefix: {{PREFIX}}
wiki_root: .
entry_hub: +{{X}}
exclude_subpaths: [backlog/, cases/]
<!-- Add domains/ to exclude_subpaths when domains: enabled.
     wiki_root_prefix is derived from wiki_root and is not declared separately. -->
domains: {{disabled | enabled}}

- **Notes & Git:** this directory (Git-versioned vault `{{VaultName}}`; Git is required for `standalone` and `embedded`)
- **Backlog:** `backlog/` (`Backlog.md`, `--no-git`, task prefix `{{PREFIX}}T`, statuses `To Do | In Progress | Review | Done`)
- **Domains:** {{enabled — `domains/` holds Domain hubs, `1 Domain = 1 Milestone` | disabled — milestones omitted}}
- **Language:** {{Language}} (YAML schema keys and values English; titles, headings, and prose {{Language}})

### Mandatory Skills

Load `hermes-projects`, `product-project`, `project-wiki`, `vault-ops`, and `turbovault-use` before working here.
`project-wiki` owns `sources/` and `knowledge/`; `product-project` owns Cases, Domains, the Backlog, and workflow Bases. Project-specific deviations live only in this file.

## Important Resources

<!-- Three to seven pointers, each with a reason ("open before ..."). -->

- `[[+{{X}}]]` — entry hub (Views, Knowledge, Domains when enabled, Cases)
- `[[Tasks {{X}}.base]]` — live task views over `backlog/tasks/`
- `[[Cases {{X}}.base]]` — live Case, artifact, and activity views
- `[[Chronology {{X}}]]` — project milestones (DE: `[[Chronologie {{X}}]]`)
- `[[Knowledge {{X}}.base]]` / `[[Sources {{X}}.base]]` — `project-wiki` knowledge, review, and source views

## Rules

Case anatomy, ticket flow, artifact contracts, and readiness rules belong to `product-project`. Source, fact, Triage → Sinks, and grounding rules belong to `project-wiki`. Project-specific rules only:

- **Publication:** {{Target or "none"}}. `wiki/` belongs exclusively to `vault-wiki`.
- **TurboVault & Git:** All vault note reads and writes go through TurboVault (`vault="{{VaultName}}"`). Active edits inside `backlog/` run exclusively through the `backlog` CLI; load `backlog-use` for commands and flags.
- **Tags:** {{Define project-specific semantic tags here — standalone/embedded vaults do not use `project/<x>` tags.}}
- **Standing collection Cases:** {{e.g. `[[{{PREFIX}}-009 Chores and Maintenance]]` and `[[{{PREFIX}}-010 Bugs and Fixes]]` — or none}}
- **Labels:** {{Project workstream or topic labels registered in `backlog/config.yml`, or none}}
<!-- Optional overrides (uncomment and specify only when needed):
- **Readiness rules:** project-specific compile exclusions.
- **Delta Sinks (Layer 3):** Input → Sink → Rule/Tool (originals stay immutable in `sources/`).
- **Verification:** tighten or relax Tier-2 triggers per project risk.
- **Legacy audit log:** opt in explicitly only if a `KB Log` is required. -->

## Extending the Rules

Methodology belongs to `product-project`; KB rules belong to `project-wiki`.
When project-specific rules outgrow a single page, create `conventions.md` as a full vault note and link it here in the same change.
