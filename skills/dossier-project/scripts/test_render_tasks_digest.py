#!/usr/bin/env python3
"""Unit tests for scripts/render_tasks_digest.py (dossier-project Case-grouped digest).

    python3 scripts/test_render_tasks_digest.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from render_tasks_digest import render_digest  # noqa: E402


SAMPLE_TASKS = [
    {
        "id": "EKBT-001",
        "title": "Build dossier-project skill",
        "status": "In Progress",
        "priority": "High",
        "dueDate": "2026-12-05",
        "labels": ["EKB-006"],
        "parentTaskId": None,
        "isReady": True,
        "ordinal": 1000,
        "documentation": ["cases/EKB-006 External Task Management.md"],
        "archived": False,
    },
    {
        "id": "EKBT-001.01",
        "title": "Write render_tasks_digest.py",
        "status": "To Do",
        "priority": "Medium",
        "dueDate": None,
        "labels": ["EKB-006"],
        "parentTaskId": "EKBT-001",
        "isReady": False,
        "ordinal": 2000,
        "documentation": [],
        "archived": False,
    },
    {
        "id": "EKBT-002",
        "title": "Fix stray lint typo",
        "status": "To Do",
        "priority": "Low",
        "dueDate": None,
        "labels": ["maintenance"],
        "parentTaskId": None,
        "isReady": True,
        "ordinal": 3000,
        "documentation": [],
        "archived": False,
    },
    {
        "id": "EKBT-003",
        "title": "Approve EKB-006 CON",
        "status": "Done",
        "priority": "High",
        "dueDate": None,
        "labels": ["EKB-006"],
        "parentTaskId": None,
        "isReady": False,
        "ordinal": 500,
        "documentation": [],
        "archived": False,
    },
]


class TestRenderTasksDigest(unittest.TestCase):
    def test_default_en_excludes_done_and_groups_cases_and_maintenance(self) -> None:
        out = render_digest(
            SAMPLE_TASKS,
            project_name="Epistemic KB Projects",
            project_slug="epistemic-kb-projects",
            moc="+epistemic-kb-projects",
            case_prefix="EKB",
            language="en",
            timestamp="2026-12-02 10:30",
        )
        # Frontmatter accuracy
        self.assertIn("type: utility", out)
        self.assertIn("  - project/epistemic-kb-projects", out)
        self.assertIn('  - "[[+epistemic-kb-projects]]"', out)
        self.assertIn("Last rendered: 2026-12-02 10:30", out)
        # Summary counts: 3 open, 2 ready, 1 in progress, 1 blocked, 1 done
        self.assertIn("3 open · 2 ready · 1 in progress · 1 blocked · 1 done", out)
        # Case wikilink resolved from documentation
        self.assertIn("## [[EKB-006 External Task Management]]", out)
        # Subtask indented directly under parent
        self.assertIn("| `EKBT-001.01` | ↳ Write render_tasks_digest.py |", out)
        # Maintenance section present
        self.assertIn("## Maintenance / Unassigned", out)
        self.assertIn("| `EKBT-002` | Fix stray lint typo |", out)
        # Done task excluded from tables by default
        self.assertNotIn("Approve EKB-006 CON", out)
        # Hard invariant: zero markdown checkboxes
        self.assertIsNone(re.search(r"-\s*\[[ xX]\]", out))

    def test_include_done_and_german_labels(self) -> None:
        out = render_digest(
            SAMPLE_TASKS,
            project_name="Erbe Dieter",
            project_slug="erbe-dieter",
            moc="+Erbe Dieter",
            case_prefix="EKB",
            language="de",
            include_done=True,
            timestamp="2026-12-02 10:30",
        )
        self.assertIn("# Aufgaben Erbe Dieter", out)
        self.assertIn("## Wartung / Sonstige", out)
        self.assertIn("## Abgeschlossen", out)
        self.assertIn("Approve EKB-006 CON", out)
        self.assertIsNone(re.search(r"-\s*\[[ xX]\]", out))

    def test_checkbox_stripping_and_cli_stdin(self) -> None:
        payload = {"schemaVersion": 1, "tasks": [{"id": "EKBT-009", "title": "- [ ] Bad | checkbox", "status": "To Do", "labels": ["maintenance"], "isReady": True}]}
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_DIR / "render_tasks_digest.py"),
                "--input-json",
                "-",
                "--project-name",
                "Demo",
                "--project-slug",
                "demo",
                "--moc",
                "+Demo",
                "--case-prefix",
                "EKB",
                "--timestamp",
                "2026-12-02 11:00",
            ],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn(r"Bad \| checkbox", proc.stdout)
        self.assertIsNone(re.search(r"-\s*\[[ xX]\]", proc.stdout))

    def test_milestone_mapping_resolves_case_wikilink(self) -> None:
        tasks = [
            {
                "id": "ERBDIT-001",
                "title": "Follow up land registry",
                "status": "To Do",
                "priority": "Medium",
                "labels": ["erbschaft", "@waiting", "@check"],
                "milestone": "m-0",
                "isReady": True,
                "archived": False,
            }
        ]
        out = render_digest(
            tasks,
            project_name="Erbe Dieter",
            project_slug="erbe-dieter",
            moc="+Erbe Dieter",
            case_prefix="ERBDI",
            language="de",
            timestamp="2026-12-02 14:15",
            milestones={"m-0": "ERBDI-002 Grundbuchberichtigung HH"},
        )
        self.assertIn("## [[ERBDI-002 Grundbuchberichtigung HH]]", out)
        self.assertNotIn("## Wartung / Sonstige", out)
        self.assertIsNone(re.search(r"-\s*\[[ xX]\]", out))


if __name__ == "__main__":
    unittest.main()
