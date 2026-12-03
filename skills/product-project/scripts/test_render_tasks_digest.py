#!/usr/bin/env python3
"""Unit tests for scripts/render_tasks_digest.py (product-project)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from typing import Any
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import render_tasks_digest as rtd  # noqa: E402
from render_tasks_digest import render_digest  # noqa: E402

CHECKBOX = re.compile(r"-\s*\[[ xX]\]")

MILESTONES = {
    "m-1": "Task Management",
    "m-2": "EKB-008 Backlog Case Milestones",
    "m-3": "Knowledge Base Refresh",
}
DOSSIER_TITLES = {"Task Management", "Knowledge Base Refresh"}

SAMPLE_TASKS = [
    {
        "id": "EKBT-001",
        "title": "Build product-project skill",
        "type": "feature",
        "status": "In Progress",
        "priority": "High",
        "dueDate": "2026-12-05",
        "labels": ["step:spec", "epistemic"],
        "milestone": "m-1",
        "parentTaskId": None,
        "isReady": True,
        "ordinal": 1000,
        "archived": False,
    },
    {
        "id": "EKBT-001.01",
        "title": "Write render_tasks_digest.py",
        "type": "task",
        "status": "To Do",
        "priority": "Medium",
        "dueDate": None,
        "labels": ["step:implement"],
        "milestone": "m-1",
        "parentTaskId": "EKBT-001",
        "isReady": False,
        "ordinal": 2000,
        "archived": False,
    },
    {
        "id": "EKBT-007",
        "title": "Überarbeitung der Templates",
        "type": "enhancement",
        "status": "To Do",
        "priority": "Low",
        "dueDate": None,
        "labels": ["step:case"],
        "milestone": "m-2",
        "isReady": True,
        "ordinal": 3000,
        "archived": False,
    },
    {
        "id": "EKBT-010",
        "title": "Reviewed concept awaiting human gate",
        "type": "feature",
        "status": "Review",
        "priority": "High",
        "dueDate": None,
        "labels": ["step:concept"],
        "milestone": "m-3",
        "isReady": True,
        "ordinal": 4000,
        "archived": False,
    },
    {
        "id": "EKBT-011",
        "title": "Standalone idea without milestone",
        "status": "To Do",
        "priority": "Low",
        "dueDate": None,
        "labels": [],
        "isReady": True,
        "ordinal": 5000,
        "archived": False,
    },
    {
        "id": "EKBT-003",
        "title": "Approve EKB-006 CON",
        "type": "chore",
        "status": "Done",
        "priority": "High",
        "dueDate": None,
        "labels": ["step:spec"],
        "milestone": "m-1",
        "isReady": False,
        "ordinal": 500,
        "archived": False,
    },
]


def _render(tasks=SAMPLE_TASKS, **overrides: Any) -> str:
    kwargs: dict[str, Any] = dict(
        project_name="Epistemic KB Projects",
        project_slug="epistemic-kb-projects",
        moc="+epistemic-kb-projects",
        language="en",
        timestamp="2026-12-03 09:00",
        milestones=MILESTONES,
        dossier_titles=DOSSIER_TITLES,
    )
    kwargs.update(overrides)
    return render_digest(tasks, **kwargs)


class TestDossierGrouping(unittest.TestCase):
    def test_dossier_milestone_groups_under_wikilink_heading(self) -> None:
        out = _render()
        self.assertIn("## [[Task Management]]", out)
        self.assertIn("## [[Knowledge Base Refresh]]", out)
        section = out.split("## [[Task Management]]", 1)[1].split("\n## ", 1)[0]
        self.assertIn("EKBT-001", section)
        self.assertIn("EKBT-001.01", section)

    def test_groups_are_sorted_deterministically(self) -> None:
        reordered = list(reversed(SAMPLE_TASKS))
        self.assertEqual(_render(SAMPLE_TASKS), _render(reordered))
        out = _render(reordered)
        self.assertLess(out.index("## [[Knowledge Base Refresh]]"), out.index("## [[Task Management]]"))

    def test_case_prefix_is_accepted_but_not_used_for_grouping(self) -> None:
        self.assertEqual(_render(), _render(case_prefix="EKB"))

    def test_child_task_is_indented_below_parent(self) -> None:
        out = _render()
        self.assertIn("| `EKBT-001.01` | ↳ Write render_tasks_digest.py |", out)


class TestColumnsAndStatus(unittest.TestCase):
    def test_header_has_type_and_step_columns(self) -> None:
        out = _render()
        self.assertIn("| ID | Task | Type | Step | Status | Priority | Due | Ready |", out)
        self.assertIn("|---|---|---|---|---|---|---|---|", out)

    def test_type_and_step_are_extracted(self) -> None:
        out = _render()
        self.assertIn("| `EKBT-001` | Build product-project skill | feature | step:spec | In Progress | High | 2026-12-05 | Yes |", out)

    def test_missing_type_and_step_render_as_dash(self) -> None:
        out = _render()
        self.assertIn("| `EKBT-011` | Standalone idea without milestone | — | — | To Do | Low | — | Yes |", out)

    def test_review_status_is_displayed_and_counts_as_open(self) -> None:
        out = _render()
        self.assertIn("| `EKBT-010` | Reviewed concept awaiting human gate | feature | step:concept | Review | High | — | Yes |", out)

    def test_five_counter_summary_line(self) -> None:
        out = _render()
        # open=5 (EKBT-001, 001.01, 007, 010, 011); ready=4 (001, 007, 010, 011);
        # in progress=1 (001); blocked=1 (001.01 has isReady false); done=1 (EKBT-003)
        self.assertIn("**Summary:** 5 open · 4 ready · 1 in progress · 1 blocked · 1 done", out)

    def test_blocked_counter_and_ready_column_for_unready_task(self) -> None:
        tasks = [dict(SAMPLE_TASKS[1], isReady=False, status="To Do")]
        out = _render(tasks)
        self.assertIn("1 open · 0 ready · 0 in progress · 1 blocked · 0 done", out)
        self.assertIn("| `EKBT-001.01` | Write render_tasks_digest.py | task | step:implement | To Do | Medium | — | No |", out)

    def test_explicit_blocked_status_counts_as_blocked(self) -> None:
        tasks = [dict(SAMPLE_TASKS[2], status="Blocked", isReady=True)]
        out = _render(tasks)
        self.assertIn("1 open · 1 ready · 0 in progress · 1 blocked · 0 done", out)


class TestMaintenanceFallback(unittest.TestCase):
    def test_case_milestone_is_maintenance_when_not_a_dossier(self) -> None:
        out = _render()
        self.assertIn("## Maintenance / Unassigned", out)
        section = out.split("## Maintenance / Unassigned", 1)[1]
        self.assertIn("| `EKBT-007` |", section)
        self.assertNotIn("## [[EKB-008 Backlog Case Milestones]]", out)

    def test_unresolved_milestone_and_missing_milestone_fall_back(self) -> None:
        tasks = [
            dict(SAMPLE_TASKS[4]),  # no milestone
            dict(SAMPLE_TASKS[4], id="EKBT-012", milestone="m-404"),  # unresolved ID
        ]
        out = _render(tasks)
        section = out.split("## Maintenance / Unassigned", 1)[1]
        self.assertIn("EKBT-011", section)
        self.assertIn("EKBT-012", section)
        self.assertNotIn("## [[", out)

    def test_non_dossier_milestone_is_maintenance_when_dossier_list_present(self) -> None:
        tasks = [dict(SAMPLE_TASKS[2], milestone="m-3")]
        out = _render(tasks, dossier_titles={"Task Management"})
        self.assertIn("## Maintenance / Unassigned", out)
        self.assertNotIn("## [[Knowledge Base Refresh]]", out)

    def test_prefix_fallback_applies_only_without_dossier_list(self) -> None:
        tasks = [dict(SAMPLE_TASKS[2])]
        self.assertIn("## Maintenance / Unassigned", _render(tasks, dossier_titles=None))
        plain = {"m-9": "Chores and Maintenance"}
        out = _render(
            [dict(SAMPLE_TASKS[4], milestone="m-9")],
            milestones=plain,
            dossier_titles=None,
        )
        self.assertIn("## [[Chores and Maintenance]]", out)

    def test_german_maintenance_label(self) -> None:
        out = _render(language="de", timestamp="2026-12-03 09:00")
        self.assertIn("## Wartung / Sonstige", out)
        self.assertIn("| ID | Aufgabe | Typ | Phase | Status | Priorität | Fällig | Bereit |", out)


class TestDoneAndIncludeDone(unittest.TestCase):
    def test_done_tasks_are_excluded_by_default(self) -> None:
        out = _render()
        self.assertNotIn("Approve EKB-006 CON", out)
        self.assertNotIn("## Completed", out)

    def test_include_done_appends_completed_table(self) -> None:
        out = _render(include_done=True)
        self.assertIn("## Completed", out)
        completed = out.split("## Completed", 1)[1]
        self.assertIn("| `EKBT-003` | Approve EKB-006 CON | chore | step:spec | Done |", completed)

    def test_include_done_german_label(self) -> None:
        out = _render(include_done=True, language="de")
        self.assertIn("## Abgeschlossen", out)

    def test_archived_tasks_are_ignored(self) -> None:
        tasks = [dict(SAMPLE_TASKS[4], archived=True)]
        out = _render(tasks)
        self.assertIn(rtd.LABELS_EN["empty"], out)


class TestHardInvariants(unittest.TestCase):
    def test_zero_checkboxes_including_checkbox_text_in_titles(self) -> None:
        tasks = [
            {
                "id": "EKBT-099",
                "title": "- [ ] Bad | checkbox - [x] inside",
                "status": "To Do",
                "milestone": "m-1",
                "labels": ["step:case"],
                "isReady": True,
            }
        ]
        out = _render(tasks)
        self.assertIsNone(CHECKBOX.search(out))
        self.assertIn(r"Bad \| checkbox inside", out)

    def test_zero_checkboxes_for_full_render(self) -> None:
        out = _render(include_done=True)
        self.assertIsNone(CHECKBOX.search(out))


class TestBacklogDirMode(unittest.TestCase):
    """--backlog-dir loads milestones and dossiers from disk; the CLI call is mocked."""

    def test_backlog_dir_mode_resolves_dossiers_and_archived_milestones(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "backlog" / "milestones").mkdir(parents=True)
            (root / "backlog" / "archive" / "milestones").mkdir(parents=True)
            (root / "dossiers").mkdir()
            (root / "backlog" / "milestones" / "m-1 - Task Management.md").write_text(
                '---\nid: m-1\ntitle: "Task Management"\n---\n', encoding="utf-8"
            )
            (root / "backlog" / "archive" / "milestones" / "m-2 - EKB-008.md").write_text(
                '---\nid: m-2\ntitle: "EKB-008 Backlog Case Milestones"\n---\n', encoding="utf-8"
            )
            (root / "dossiers" / "Task Management.md").write_text("# Task Management\n", encoding="utf-8")
            tasks = [SAMPLE_TASKS[0], SAMPLE_TASKS[2]]
            argv = [
                "--backlog-dir", str(root),
                "--project-name", "Epistemic KB Projects",
                "--project-slug", "epistemic-kb-projects",
                "--moc", "+epistemic-kb-projects",
                "--timestamp", "2026-12-03 09:00",
            ]
            buf = StringIO()
            with mock.patch.object(rtd, "_load_tasks_from_backlog", return_value=tasks), \
                    mock.patch("sys.stdout", buf):
                self.assertEqual(rtd.main(argv), 0)
            out = buf.getvalue()
            self.assertIn("## [[Task Management]]", out)
            self.assertIn("## Maintenance / Unassigned", out)
            self.assertIn("| `EKBT-007` |", out)
            self.assertIsNone(CHECKBOX.search(out))

    def test_loaders_read_expected_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(rtd._load_dossier_titles(root), set())
            self.assertEqual(rtd._load_milestones(root), {})
            (root / "dossiers").mkdir()
            (root / "dossiers" / "Knowledge Base Refresh.md").write_text("# x\n", encoding="utf-8")
            self.assertEqual(rtd._load_dossier_titles(root), {"Knowledge Base Refresh"})


class TestCliInputJson(unittest.TestCase):
    def test_cli_stdin_renders_maintenance_and_no_checkboxes(self) -> None:
        payload = {
            "schemaVersion": 1,
            "tasks": [
                {
                    "id": "EKBT-009",
                    "title": "- [ ] Bad | checkbox",
                    "type": "bug",
                    "status": "To Do",
                    "labels": ["step:implement"],
                    "isReady": True,
                }
            ],
        }
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_DIR / "render_tasks_digest.py"),
                "--input-json", "-",
                "--project-name", "Demo",
                "--project-slug", "demo",
                "--moc", "+Demo",
                "--case-prefix", "EKB",
                "--timestamp", "2026-12-03 11:00",
            ],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn(r"Bad \| checkbox", proc.stdout)
        self.assertIn("| `EKBT-009` | Bad \\| checkbox | bug | step:implement | To Do |", proc.stdout)
        self.assertIn("## Maintenance / Unassigned", proc.stdout)
        self.assertIsNone(CHECKBOX.search(proc.stdout))


if __name__ == "__main__":
    unittest.main()
