---
change_id: 20261216-project-ledger-host-integration
date: 2026-12-16
branch: edit/ekb-016-project-ledger
status: reviewed
ticket: EKBT-034
affected_skills:
  - dossier-project (4.9.0 -> 4.10.0)
  - product-project (2.11.0 -> 2.12.0)
---

# 2026-12-16 — Host Skill Integration for `project-ledger` (EKBT-034)

## Goal Statement

Reference `project-ledger` as an optional companion from `dossier-project` and `product-project`, extend their Layer-3 Custom Sink contracts with ledger records, and add the config-only ledger binding to both `project-AGENTS.md` templates.

## Summary

- **`dossier-project` (`4.9.0 -> 4.10.0`):**
  - Added `project-ledger` to `related_skills` and an `Optional Companion: project-ledger` section to `SKILL.md` describing the ledger boundary and config-only binding.
  - Extended the Layer-3 Custom Sink sentence with ledger records (voucher → `sources/documents/` note after Layer-1 triage; bank exports under `archive/<project>/ledger/`).
  - Updated `assets/project-AGENTS.md`: version references `4.10.0`, `project-ledger` entry (moved to `Verbindliche Skills` when active), and a config-only `Ledger (project-ledger)` rule line.
  - Updated `references/init-project.md` to the `v4.10.0` setup contract with the config-only `project-ledger` binding.
- **`product-project` (`2.11.0 -> 2.12.0`):**
  - Added `project-ledger` to `related_skills`, the Layer-3 Custom Sink extension, and an `Optional companion project-ledger` bullet in the composition section of `SKILL.md`.
  - Updated `assets/project-AGENTS.md`: version references `2.12.0`, `project-ledger` entry (moved to `Mandatory Skills` when active), and a config-only `Ledger (project-ledger)` rule line.
  - Updated `references/init-project.md` to the `v2.12.0` setup contract with the config-only `project-ledger` binding.

## Conceptual Deltas

- Ledger records are a Layer-3 Custom Sink in both project workflows: the wiki keeps the immutable source note, while the ledger stores structured monetary events and points one-way to the source note or archived export.
- Project `AGENTS.md` files carry only the ledger binding/config (archive key/path, path deviations; interpreter resolved by the skill launcher); generic ledger conventions stay in `project-ledger`.
