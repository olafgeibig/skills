# {{Projekt}} — Projekt-Kontext

<!-- Template. The five sections belong to hermes-projects and are not redefined here;
     this file only fills them for a dossier-project (v3.0.0). Language follows the project's area;
     YAML schema keys/values stay English. -->

## Zweck

{{Was für eine reale Angelegenheit wird hier betreut — für wen, in welcher Rolle, mit welchem Ziel.
Ein Absatz. Keine Notizliste, keine Zahlen.}}

## Setup

Projektform: vault
Containertyp: vault
Projektverzeichnis: dieses Verzeichnis — Einstieg `+{{Projekt}}.md`
Projekttyp: dossier-project
case_prefix: {{PREFIX}}

- **Notizen:** dieses Verzeichnis (Vault `{{Vaultname}}`)
- **Originalablage:** {{Ort je Maschine, falls vorhanden; sonst Zeile weglassen}}

Sprache: {{Sprache}} (Schemawerte Englisch; Titel, Überschriften und Prosa {{Sprache}}).

### Verbindliche Skills

Vor der Arbeit `hermes-projects`, `dossier-project`, `vault-ops` und `turbovault-use` laden.
Seine Trennung in **Sources** (`sources/raw/{documents, articles, papers, communication}`, `sources/derived/`), **Knowledge** (`knowledge/facts/`, `knowledge/masterdata/`), **Dossiers** (`dossiers/`) und **Cases** (`cases/`, `cases/activities/`, `cases/artifacts/`) sowie Review-Gates und TurboVault-Lint gelten; Abweichungen stehen nur hier.

## Wichtige Ressourcen

<!-- Drei bis sieben Zeiger, jeder mit Grund („vor ... öffnen“). Der Vollbestand steht im MoC. -->

- `+{{Projekt}}.md` — Einstiegspunkt (Dossiers, Knowledge, aktive Fälle)
- `Aufgaben {{Projekt}}.md` — Task-Hub, alle offenen Aufgaben aus `cases/` (EN: `Tasks {{Projekt}}.md`)
- `Chronologie {{Projekt}}.md` — projektweite Meilensteine (EN: `Chronology {{Projekt}}.md`)
- `Knowledge {{Projekt}}.base` — Live-Ansicht auf Review-Queue, Fakten und Stammdaten
- {{wichtigste Stammdatum-Notiz}} — {{wofür nachschlagen, statt ein Dokument zu lesen}}

## Regeln

Notizklassen, Ordnertabelle, Routing, kalibriertes Review-Gate, `## Quellen`/`## Citations` und Two-Tier-Verifikation: Skill `dossier-project`. Hier nur die projektspezifischen Abweichungen:

Veröffentlichung: {{Ziel oder „keine“}}. Der Bereich `wiki/` gehört nicht zu diesem Projekt.

- {{z. B. Personen-Achse über Tags und Dateinamen; Verwechslungssperren; Root-Ausnahmen mit Grund}}
- {{z. B. Fristen-Logik, Freigabe-Pflicht, Zahlendisziplin}}
<!-- Optional — Projektspezifische KB-Promotion-Kriterien (ergänzt Skill-Defaults):
- **KB-Promotion:** z. B. welche Themen immer in `knowledge/facts/` überführt oder bewusst ausgeschlossen werden. -->
<!-- Optional — Projektspezifische Verifikations-Gates (verschärft oder lockert Skill-Defaults):
- **Verifikation:** z. B. Tier-2-Check auch auf jeder `analysis` oder bei jedem Case-Abschluss erzwingen. -->
<!-- Optional — Audit-Log (`KB Log <X>.md`): nur anlegen/pflegen, wenn hier ausdrücklich aktiviert (Standard: `Knowledge <X>.base`). -->

## Regeln erweitern

Vault-Konvention → Vault-`AGENTS.md`; Methodik → `dossier-project`.
Projektregeln und Basisfakten kommen bei Bedarf in `conventions.md`; erst wenn sie existiert, hier einen Link darauf setzen.
