# {{Projekt}} — Projekt-Kontext

<!-- Template for a dossier-project (dossier-project v4.10.0).
     Core sections follow hermes-projects v2.4.0 (## Wichtige Ressourcen is optional).
     YAML schema keys/values stay English; prose follows the project's language. -->

## Zweck

{{Was für eine reale Angelegenheit wird hier betreut — für wen, in welcher Rolle, mit welchem Ziel. Ein Absatz.}}

## Setup

- `Projektform`: `{{vault | hybrid}}`
- `Containertyp`: `{{standalone | embedded}}`
- `Projekttyp`: `dossier-project`
- `case_prefix`: `{{PREFIX}}`
- `correspondence`: `{{enabled | disabled}}`
- `document-review`: `{{enabled | disabled}}`
- `publication`: `{{none | Ziel}}`

### Verbindliche Skills

- `hermes-projects`: `v{{x.y.z}}`
- `dossier-project`: `v4.10.0`
- `project-wiki`: `v{{x.y.z}}`
- `backlog-use`: `v{{x.y.z}}`
- `vault-ops`: `v{{x.y.z}}`
- `turbovault-use`: `v{{x.y.z}}`
<!-- Nur wenn Ledger-Daten vorhanden sind: `project-ledger` mit Version hierher verschieben (siehe Optionale Skills). -->

### Optionale Skills

<!-- Ungenutzte Einträge pro Projekt entfernen. -->
- `document-intake` (Papierpost / Inbox-Erfassung)
- `smart-document-converter` (PDF-/Office-Konvertierung)
- `project-ledger` (nur wenn Ledger-Daten vorhanden sind; bei Nutzung mit Version unter `Verbindliche Skills` führen; Ledger unter `ledger/`, Bindings siehe unten)

## Regeln

- **Sprache:** {{Sprache}} (YAML-Schemawerte Englisch; Titel, Überschriften und Prosa {{Sprache}}).
- **Tags:** {{Querschnitts-Themen für `knowledge/` (keine 1:1-Kopie der Dossiers), z. B. `steuer`, `bank`, `immobilie`, `behoerde`.}}
- **Backlog-Labels (`backlog/config.yml`):** {{1 Label pro Dossier (damit das Kanbanboard über Cases hinweg filtert, da `1 Milestone = 1 Case`) + projektspezifische Orte/Querschnitt.}}
- **Originalablage / Kanäle:** {{Optional: PDF-Archivpfad, E-Mail-Label, Portale.}}
- **Custom Sinks:** {{Optional: zusätzliche Ziel-Ordner/-Dateien für `inbox/`-Drops (z. B. JSON-Register); Originale bleiben unverändert in `sources/`.}}
- **Ledger (`project-ledger`):** {{Optional: Archiv-Projektkey/-Pfad (z. B. `archive/<projekt>/`) und Pfadabweichungen; generische Ledger-Konventionen stehen im Skill, nicht hier.}}

## Regeln erweitern

Methodik → `dossier-project`; Wiki-Kern → `project-wiki`.
Wenn Projektregeln oder Basisfakten eine Seite sprengen, `conventions.md` als Vault-Notiz anlegen und hier verlinken.
