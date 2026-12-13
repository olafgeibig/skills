# {{Projekt}} — Projekt-Kontext

<!-- Template. The five sections belong to hermes-projects and are not redefined here;
     this file fills them for a dossier-project (v4.8.0). Language follows the project's area;
     YAML schema keys/values stay English. Replace every {{...}} and delete optional comments. -->

## Zweck

{{Was für eine reale Angelegenheit wird hier betreut — für wen, in welcher Rolle, mit welchem Ziel.
Ein Absatz. Keine Notizliste, keine Zahlen.}}

## Setup

Projektform: {{vault | hybrid}}
Containertyp: {{standalone | embedded}}
Projektverzeichnis: dieses Verzeichnis — Einstieg `+{{Projekt}}.md`
Projekttyp: dossier-project
case_prefix: {{PREFIX}}
wiki_root: .
entry_hub: +{{X}}
exclude_subpaths: [backlog/, cases/, dossiers/]
dossiers: enabled
backlog: enabled
correspondence: {{enabled | disabled}}
document-review: {{enabled | disabled}}

- **Notizen:** dieses Verzeichnis (Git-versionierter Vault `{{Vaultname}}`)
- **Backlog:** `backlog/` (`Backlog.md`, `--no-git`, Präfix `{{PREFIX}}T`)
- **Originalablage:** {{Ort je Maschine, falls vorhanden; sonst Zeile weglassen}}

Sprache: {{Sprache}} (Schemawerte Englisch; Titel, Überschriften und Prosa {{Sprache}}).

### Verbindliche Skills

Vor der Arbeit `hermes-projects`, `dossier-project`, `project-wiki`, `vault-ops` und `turbovault-use` laden.
`dossier-project` führt Dossiers, Cases, Korrespondenz und Backlog; `project-wiki` führt `inbox/`, `sources/` und `knowledge/`
(Triage / Readiness, Grounding, Core Wiki Lint). Abweichungen von beiden stehen nur hier.

## Wichtige Ressourcen

<!-- Drei bis sieben Zeiger, jeder mit Grund („vor ... öffnen“). Der Vollbestand steht im MoC. -->

- `+{{Projekt}}.md` — Einstiegspunkt (Views, Dossiers, Knowledge, aktive Fälle)
- `Aufgaben {{Projekt}}.base` — Live-Aufgabenansicht über `backlog/tasks/` (EN: `Tasks {{Projekt}}.base`)
- `Cases {{Projekt}}.base` — Fall-, Artefakt- und Aktivitäten-Ansichten
- `Chronologie {{Projekt}}.md` — projektweite Meilensteine (EN: `Chronology {{Projekt}}.md`)
- `Knowledge {{Projekt}}.base` / `Sources {{Projekt}}.base` — `project-wiki` Wissens-, Review- und Quellen-Ansichten
- {{wichtigste Stammdatum-Notiz}} — {{wofür nachschlagen, statt ein Dokument zu lesen}}

## Regeln

Notizklassen, Ordnertabelle, Workflow-Lint, Case- und Dossier-Regeln, Backlog-Schreibrechte: Skill `dossier-project`.
Quellen, Wissen, Triage / Readiness, Grounding und Core Wiki Lint: Skill `project-wiki`. Hier nur die projektspezifischen Abweichungen:

Veröffentlichung: {{Ziel oder „keine“}}. Der Bereich `wiki/` gehört nicht zu diesem Projekt.

- {{z. B. Personen-Achse über Tags und Dateinamen; Verwechslungssperren; Root-Ausnahmen mit Grund}}
- {{z. B. Fristen-Logik, Freigabe-Pflicht, Zahlendisziplin}}
<!-- Optional — Projektspezifische KB-Promotion-Kriterien (ergänzt Skill-Defaults):
- **KB-Promotion:** z. B. welche Themen immer in `knowledge/facts/` überführt oder bewusst ausgeschlossen werden. -->
<!-- Optional — Projektspezifische Verifikations-Gates (verschärft oder lockert Skill-Defaults):
- **Verifikation:** z. B. Constraint-Check auch bei jedem Case-Abschluss erzwingen. -->
<!-- Optional — Delta Sinks (Layer 3, Input → Zielablage → Regel/Skript):
- **Delta Sinks:** z. B. Rechnungen/Kontoauszüge → projektspezifisches Register (Originale bleiben unverändert in `sources/`). -->
<!-- Optional — Backlog-Labels: nur Labels registrieren, die echte Handlungsbeschränkungen oder dauerhafte Arbeitsströme abbilden. -->

## Regeln erweitern

Vault-Konvention → Vault-`AGENTS.md`; Methodik → `dossier-project`; Wiki-Kern → `project-wiki`.
Projektregeln und Basisfakten kommen bei Bedarf in `conventions.md`; erst wenn sie existiert, hier einen Link darauf setzen.
