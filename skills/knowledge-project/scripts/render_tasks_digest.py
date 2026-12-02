#!/usr/bin/env python3
"""Render a read-only Markdown task digest from Backlog.md JSON output.

Designed for `knowledge-project` (`Tasks <X>.md` / `Aufgaben <X>.md`).
Emits valid YAML frontmatter and Markdown tables with ZERO `- [ ]` checkboxes.
Write the output into the vault via TurboVault `write_note`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


LABELS_DE = {
    "title_prefix": "Aufgaben",
    "description": "Schreibgeschützte Aufgabenübersicht für {project} (generiert aus backlog/)",
    "banner": (
        "> Schreibgeschützte Übersicht aus `backlog/` — Stand: {ts}. "
        "Aufgaben nur über `backlog` CLI oder `backlog browser` bearbeiten."
    ),
    "summary": "**Stand:** {open} offen · {ready} bereit · {in_progress} in Arbeit · {blocked} blockiert · {done} erledigt",
    "empty": "_Keine offenen Aufgaben in `backlog/`._",
    "maintenance": "Wartung / Sonstige",
    "completed": "Abgeschlossen",
    "headers": ("ID", "Aufgabe", "Status", "Priorität", "Fällig", "Bereit"),
    "yes": "Ja",
    "no": "Nein",
}

LABELS_EN = {
    "title_prefix": "Tasks",
    "description": "Read-only task digest for {project} (generated from backlog/)",
    "banner": (
        "> Read-only digest generated from `backlog/` — Last rendered: {ts}. "
        "Edit tasks via `backlog` CLI or `backlog browser`."
    ),
    "summary": "**Summary:** {open} open · {ready} ready · {in_progress} in progress · {blocked} blocked · {done} done",
    "empty": "_No open tasks in `backlog/`._",
    "maintenance": "Maintenance / Unassigned",
    "completed": "Completed",
    "headers": ("ID", "Task", "Status", "Priority", "Due", "Ready"),
    "yes": "Yes",
    "no": "No",
}


def _clean_cell(text: Any) -> str:
    if text is None:
        return "—"
    value = str(text).replace("|", "\\|").replace("\n", " ").strip()
    value = re.sub(r"-\s*\[[ xX]\]\s*", "", value)
    return value or "—"


def _is_done(task: dict[str, Any]) -> bool:
    return str(task.get("status") or "").strip().lower() == "done"


def _is_in_progress(task: dict[str, Any]) -> bool:
    return str(task.get("status") or "").strip().lower() in {"in progress", "in-progress"}


def _is_blocked(task: dict[str, Any]) -> bool:
    status = str(task.get("status") or "").strip().lower()
    if status == "blocked":
        return True
    if not _is_done(task) and task.get("isReady") is False:
        return True
    return False


def _extract_case_id(task: dict[str, Any], case_prefix: str) -> str | None:
    pattern = re.compile(rf"^{re.escape(case_prefix)}-\d+$", re.IGNORECASE)
    for label in task.get("labels") or []:
        m = pattern.match(str(label).strip())
        if m:
            return m.group(0).upper()
    return None


def _extract_case_wikilink(tasks: list[dict[str, Any]], case_id: str) -> str:
    prefix_lower = f"{case_id.lower()} "
    for task in tasks:
        for field in ("documentation", "references"):
            for entry in task.get(field) or []:
                stem = Path(str(entry)).stem
                if stem.lower().startswith(prefix_lower):
                    return f"[[{stem}]]"
    return case_id


def _order_tasks(tasks: list[dict[str, Any]]) -> list[tuple[dict[str, Any], bool]]:
    """Order parent tasks first, with subtasks placed directly below their parent."""
    by_id = {str(t.get("id", "")): t for t in tasks}
    children: dict[str, list[dict[str, Any]]] = {}
    roots: list[dict[str, Any]] = []

    def sort_key(t: dict[str, Any]) -> tuple[int, str]:
        ordinal = t.get("ordinal")
        ord_val = int(ordinal) if isinstance(ordinal, (int, float)) else 10**9
        return (ord_val, str(t.get("id", "")))

    for task in sorted(tasks, key=sort_key):
        parent_id = task.get("parentTaskId")
        if parent_id and str(parent_id) in by_id:
            children.setdefault(str(parent_id), []).append(task)
        else:
            roots.append(task)

    ordered: list[tuple[dict[str, Any], bool]] = []
    visited: set[str] = set()

    def walk(node: dict[str, Any], is_child: bool) -> None:
        tid = str(node.get("id", ""))
        if tid in visited:
            return
        visited.add(tid)
        ordered.append((node, is_child))
        for child in sorted(children.get(tid, []), key=sort_key):
            walk(child, True)

    for root in roots:
        walk(root, False)
    for task in sorted(tasks, key=sort_key):
        walk(task, False)
    return ordered


def _render_table(tasks: list[dict[str, Any]], labels: dict[str, Any]) -> list[str]:
    h = labels["headers"]
    lines = [
        f"| {h[0]} | {h[1]} | {h[2]} | {h[3]} | {h[4]} | {h[5]} |",
        "|---|---|---|---|---|---|",
    ]
    for task, is_child in _order_tasks(tasks):
        tid = _clean_cell(task.get("id"))
        title = _clean_cell(task.get("title"))
        if is_child:
            title = f"↳ {title}"
        status = _clean_cell(task.get("status"))
        priority = _clean_cell(task.get("priority"))
        due = _clean_cell(task.get("dueDate"))
        ready_val = task.get("isReady")
        if _is_done(task):
            ready = "—"
        elif ready_val is True:
            ready = labels["yes"]
        elif ready_val is False:
            ready = labels["no"]
        else:
            ready = "—"
        lines.append(f"| `{tid}` | {title} | {status} | {priority} | {due} | {ready} |")
    return lines


def render_digest(
    tasks: list[dict[str, Any]],
    *,
    project_name: str,
    project_slug: str,
    moc: str,
    case_prefix: str,
    language: str = "en",
    include_done: bool = False,
    timestamp: str | None = None,
) -> str:
    labels = LABELS_DE if language == "de" else LABELS_EN
    ts = timestamp or dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    today = ts[:10]
    moc_clean = moc.strip()
    if moc_clean.startswith("[[") and moc_clean.endswith("]]"):
        moc_link = moc_clean
    else:
        moc_link = f"[[{moc_clean}]]"

    active_tasks = [t for t in tasks if not t.get("archived")]
    done_tasks = [t for t in active_tasks if _is_done(t)]
    open_tasks = [t for t in active_tasks if not _is_done(t)]

    ready_count = sum(1 for t in open_tasks if t.get("isReady") is True)
    in_progress_count = sum(1 for t in open_tasks if _is_in_progress(t))
    blocked_count = sum(1 for t in open_tasks if _is_blocked(t))

    description = labels["description"].format(project=project_name)
    title = f"{labels['title_prefix']} {project_name}"

    lines = [
        "---",
        f'description: "{description}"',
        "type: utility",
        f"updated: {today}",
        "tags:",
        f"  - project/{project_slug}",
        "topics:",
        f'  - "{moc_link}"',
        "---",
        "",
        f"# {title}",
        "",
        labels["banner"].format(ts=ts),
        "",
        labels["summary"].format(
            open=len(open_tasks),
            ready=ready_count,
            in_progress=in_progress_count,
            blocked=blocked_count,
            done=len(done_tasks),
        ),
        "",
    ]

    if not open_tasks:
        lines.append(labels["empty"])
        lines.append("")
    else:
        case_groups: dict[str, list[dict[str, Any]]] = {}
        maintenance: list[dict[str, Any]] = []
        for task in open_tasks:
            cid = _extract_case_id(task, case_prefix)
            if cid:
                case_groups.setdefault(cid, []).append(task)
            else:
                maintenance.append(task)

        for cid in sorted(case_groups):
            heading = _extract_case_wikilink(case_groups[cid], cid)
            lines.append(f"## {heading}")
            lines.append("")
            lines.extend(_render_table(case_groups[cid], labels))
            lines.append("")

        if maintenance:
            lines.append(f"## {labels['maintenance']}")
            lines.append("")
            lines.extend(_render_table(maintenance, labels))
            lines.append("")

    if include_done and done_tasks:
        lines.append(f"## {labels['completed']}")
        lines.append("")
        lines.extend(_render_table(done_tasks, labels))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _load_tasks_from_backlog(backlog_dir: Path) -> list[dict[str, Any]]:
    proc = subprocess.run(
        ["backlog", "task", "list", "--json"],
        cwd=str(backlog_dir),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"backlog task list --json failed (exit {proc.returncode}): {proc.stderr.strip()}"
        )
    return _parse_json_payload(proc.stdout)


def _parse_json_payload(raw: str) -> list[dict[str, Any]]:
    data = json.loads(raw)
    if isinstance(data, dict) and isinstance(data.get("tasks"), list):
        return data["tasks"]
    if isinstance(data, list):
        return data
    raise ValueError("Expected JSON list or object with 'tasks' list")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render a read-only Markdown task digest from Backlog.md JSON."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument(
        "--backlog-dir",
        type=Path,
        help="Project directory containing backlog/ (runs `backlog task list --json`).",
    )
    src.add_argument(
        "--input-json",
        help="Path to JSON file from `backlog task list --json`, or '-' for stdin.",
    )
    parser.add_argument("--project-name", required=True, help="Display project name (e.g. 'Epistemic KB Projects').")
    parser.add_argument("--project-slug", required=True, help="Project folder slug for tags (e.g. 'epistemic-kb-projects').")
    parser.add_argument("--moc", required=True, help="MoC note name for topics (e.g. '+epistemic-kb-projects').")
    parser.add_argument("--case-prefix", required=True, help="Case ID prefix (e.g. 'EKB').")
    parser.add_argument("--language", choices=("en", "de"), default="en", help="Output language.")
    parser.add_argument("--include-done", action="store_true", help="Append a Completed table for Done tasks.")
    parser.add_argument("--timestamp", help="Optional YYYY-MM-DD HH:MM override.")

    args = parser.parse_args(argv)
    if args.backlog_dir is not None:
        tasks = _load_tasks_from_backlog(args.backlog_dir)
    elif args.input_json == "-":
        tasks = _parse_json_payload(sys.stdin.read())
    else:
        tasks = _parse_json_payload(Path(args.input_json).read_text(encoding="utf-8"))

    output = render_digest(
        tasks,
        project_name=args.project_name,
        project_slug=args.project_slug,
        moc=args.moc,
        case_prefix=args.case_prefix,
        language=args.language,
        include_done=args.include_done,
        timestamp=args.timestamp,
    )
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
