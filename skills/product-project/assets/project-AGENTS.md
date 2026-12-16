# {{Project}} — Project Context

<!-- Template for a product-project (product-project v2.12.0). Fill it per project.
     Core sections follow hermes-projects v2.4.0 (## Important Resources is optional).
     YAML schema keys/values stay English; prose follows the project's language. -->

## Purpose

{{One paragraph: the product or solution, its scope, and what Cases and Domains cover. No note lists here.}}

## Setup

- `Projektform`: `{{vault | hybrid}}`
- `Containertyp`: `{{standalone | embedded}}`
- `Projekttyp`: `product-project`
- `case_prefix`: `{{PREFIX}}`
- `domains`: `{{disabled | enabled}}`
- `publication`: `{{none | target}}`

### Mandatory Skills

- `hermes-projects`: `v{{x.y.z}}`
- `product-project`: `v2.12.0`
- `project-wiki`: `v{{x.y.z}}`
- `backlog-use`: `v{{x.y.z}}`
- `vault-ops`: `v{{x.y.z}}`
- `turbovault-use`: `v{{x.y.z}}`
<!-- Only when ledger data exists: move `project-ledger` with its version here (see Optional Skills). -->

### Optional Skills

<!-- Remove unused entries per project. -->
- `document-intake` (paper/inbox capture)
- `smart-document-converter` (PDF/Office conversion)
- `project-ledger` (only when ledger data exists; when used, move the entry with its version to `Mandatory Skills`; ledger under `ledger/`, bindings below)

## Rules

- **Language:** {{Language}} (YAML keys/values English; titles, headings, and prose {{Language}}).
- **Tags:** {{Cross-cutting semantic topic tags for `knowledge/` and notes without Domain links, e.g. `skills`, `epistemic`, `turbovault`, `okf`.}}
- **Backlog-Labels (`backlog/config.yml`):** {{When `domains: enabled`, 1 label per Domain so Kanban filters across Cases (`1 Case = 1 Milestone`), plus optional workstream labels.}}
- **Custom Sinks:** {{Optional: extra directory/file sinks for `inbox/` drops (e.g. JSON lookup tables); originals stay immutable in `sources/`.}}
- **Ledger (`project-ledger`):** {{Optional: archive project key/path (e.g. `archive/<project>/`) and path deviations; generic ledger conventions live in the skill, not here.}}
- **{{Optional project-specific rules}}:** {{e.g. testbed isolation, confidentiality boundary, or verification overrides.}}

## Extending the Rules

Methodology belongs to `product-project`; KB rules belong to `project-wiki`.
When project-specific rules outgrow a single page, create `conventions.md` as a full vault note and link it here in the same change.
