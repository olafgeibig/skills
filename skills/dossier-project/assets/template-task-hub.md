---
description: "Alle offenen Aufgaben für {{Projekt}} — ausschließlich aus cases/"
type: utility
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
tags:
  - project/{{x}}
topics:
  - "[[+{{Projekt}}]]"
---

# Aufgaben — {{Projekt}}

<!-- Englisch: `Tasks {{Projekt}}.md` (`# Tasks — {{Projekt}}`).
     Die EINE Tasks-Query des Projekts. Der Router (`+{{Projekt}}.md`) dupliziert sie nicht,
     sondern verlinkt hierher. Am Projekt-Root, nicht in einem Unterordner.
     Nur `cases/`-Root-Dateien dürfen Markdown-Checkboxes enthalten; {{Projektpfad-RegEx}} steht für den
     vault-relativen Projektpfad (Schrägstriche maskiert, z. B. `projects\/demo`). -->

```tasks
not done
path regex matches /^{{Projektpfad-RegEx}}\/cases\/[^\/]+$/
sort by priority
```
