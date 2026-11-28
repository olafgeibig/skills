# Search a Dossier Project

Use `scripts/search.py` from the skill directory. It reads Markdown locally, uses only the Python standard library, excludes `archive/` by default (`--include-archive` to opt in), and never modifies notes. Read `knowledge/kb/` and `knowledge/distilled/` before opening full `raw/` evidence unless the claim itself must be verified.

```bash
python3 scripts/search.py topic <project> --query 'Gebühren Frist' --type fact,case,analysis
python3 scripts/search.py similar <project> --note 'ED-001 Grundbuchberichtigung'
python3 scripts/search.py chain <project> --note 'cases/ED-001 Grundbuchberichtigung.md' --json
python3 scripts/search.py calibrate <project> --questions eval-questions.json --limit 5
```

- `topic` requires lexical overlap with title, description, body or the curated head (`## Kurzfassung` / `## Stand`); `similar` requires textual overlap and defaults to the reference note's type. Ranking signals are not evidence — verify claims in the cited note or original.
- `--note` accepts a unique basename or exact project-/vault-relative path. `chain` shows frontmatter (`sources:`, `dossier_id:`, `case_id:`, `attachment:`, `topics:`) and body edges separately, retaining URLs, anchors, and labels.
- `calibrate` compares predefined weight sets against a non-empty JSON list `[{"q":"...","expect":["<basename>"]}]` and reports hit rate and MRR at `--limit`.
- Use `--json` for machine-readable output. An empty hit list means no candidate matched, not that the vault lacks the evidence.
