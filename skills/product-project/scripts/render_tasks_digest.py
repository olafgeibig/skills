#!/usr/bin/env python3
"""Render a read-only Markdown task digest from Backlog.md JSON output.

Designed for `product-project` (`Tasks <X>.md` / `Aufgaben <X>.md`).

Grouping (deterministic):
  - An open, non-archived task resolves its `milestone` ID through the
    `milestones` mapping (ID -> title). The resolved title is a Dossier group
    when it is a member of `dossier_titles`; the group heading is then
    `## [[<title>]]`.
  - When `dossier_titles` is None (caller supplies no dossier list), a title
    that does not start with a `<PREFIX>-<N>` case identifier is accepted as a
    Dossier group. Titles with such a prefix are legacy Case milestones.
  - Everything else (no milestone, unresolved ID, non-dossier milestone) lands
    in `## Maintenance / Unassigned` (DE: `## Wartung / Sonstige`).
  - `--input-json` carries no milestone map, so its tasks all land in the
    Maintenance section. Use `--backlog-dir` for Dossier grouping.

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
    "headers": ("ID", "Aufgabe", "Typ", "Phase", "Status", "Priorität", "Fällig", "Bereit"),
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
    "headers": ("ID", "Task", "Type", "Step", "Status", "Priority", "Due", "Ready"),
    "yes": "Yes",
    "no": "No",
}

# Generic case identifier (`EKB-008`, `ERBDI-002`) used only by the fallback
# rule when no dossier list is supplied. The CLI `--case-prefix` is not used.
_CASE_ID_RE = re.compile(r"^[A-Za-z]{2,5}-\d+\b")
_CHECKBOX_RE = re.compile(r"-\s*\[[ xX]\]\s*")


def _clean_cell(text: Any) -> str:
    if text is None:
        return "—"
    value = str(text).replace("|", "\\|").replace("\n", " ").strip()
    value = _CHECKBOX_RE.sub("", value)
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


def _step_label(task: dict[str, Any]) -> str:
    for label in task.get("labels") or []:
        text = str(label).strip()
        if text.lower().startswith("step:"):
            return _clean_cell(text)
    return "—"


def _type_value(task: dict[str, Any]) -> str:
    return _clean_cell(task.get("type"))


def _resolve_group(
    task: dict[str, Any],
    milestones: dict[str, str] | None,
    dossier_titles: set[str] | None,
) -> str | None:
    """Return the Dossier milestone title for a task, or None for Maintenance."""
    milestone_id = str(task.get("milestone") or "").strip()
    if not milestone_id or not milestones or milestone_id not in milestones:
        return None
    title = str(milestones[milestone_id] or "").strip()
    if not title:
        return None
    if dossier_titles is not None:
        return title if title in dossier_titles else None
    return None if _CASE_ID_RE.match(title) else title


def _load_milestones(project_dir: Path) -> dict[str, str]:
    """Map milestone ID -> title from backlog/archive/milestones and backlog/milestones."""
    milestone_dirs = [
        project_dir / "backlog" / "archive" / "milestones",
        project_dir / "backlog" / "milestones",
    ]
    mapping: dict[str, str] = {}
    for milestones_dir in milestone_dirs:
        if not milestones_dir.is_dir():
            continue
        for path in sorted(milestones_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            if not text.startswith("---"):
                continue
            parts = text.split("---", 2)
            if len(parts) < 3:
                continue
            mid: str | None = None
            title: str | None = None
            for line in parts[1].splitlines():
                if line.startswith("id:"):
                    mid = line.split(":", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("title:"):
                    title = line.split(":", 1)[1].strip().strip('"').strip("'")
            if mid and title:
                mapping[mid] = title
    return mapping


def _load_dossier_titles(project_dir: Path) -> set[str]:
    """Return the stems of dossiers/*.md (an empty set when dossiers/ is absent)."""
    dossiers_dir = project_dir / "dossiers"
    if not dossiers_dir.is_dir():
        return set()
    return {path.stem for path in dossiers_dir.glob("*.md")}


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
        f"| {h[0]} | {h[1]} | {h[2]} | {h[3]} | {h[4]} | {h[5]} | {h[6]} | {h[7]} |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for task, is_child in _order_tasks(tasks):
        tid = _clean_cell(task.get("id"))
        title = _clean_cell(task.get("title"))
        if is_child:
            title = f"↳ {title}"
        task_type = _type_value(task)
        step = _step_label(task)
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
        lines.append(
            f"| `{tid}` | {title} | {task_type} | {step} | {status} | {priority} | {due} | {ready} |"
        )
    return lines


def render_digest(
    tasks: list[dict[str, Any]],
    *,
    project_name: str,
    project_slug: str,
    moc: str,
    case_prefix: str | None = None,
    language: str = "en",
    include_done: bool = False,
    timestamp: str | None = None,
    milestones: dict[str, str] | None = None,
    dossier_titles: set[str] | None = None,
) -> str:
    """Render the digest. `case_prefix` is accepted for CLI parity and never used for grouping."""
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
        dossier_groups: dict[str, list[dict[str, Any]]] = {}
        maintenance: list[dict[str, Any]] = []
        for task in open_tasks:
            group = _resolve_group(task, milestones, dossier_titles)
            if group is not None:
                dossier_groups.setdefault(group, []).append(task)
            else:
                maintenance.append(task)

        for group_title in sorted(dossier_groups, key=lambda g: (g.casefold(), g)):
            lines.append(f"## [[{group_title}]]")
            lines.append("")
            lines.extend(_render_table(dossier_groups[group_title], labels))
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


def _load_tasks_from_backlog(project_dir: Path) -> list[dict[str, Any]]:
    proc = subprocess.run(
        ["backlog", "task", "list", "--json"],
        cwd=str(project_dir),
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
        help="Project directory containing backlog/ and dossiers/ (runs `backlog task list --json`).",
    )
    src.add_argument(
        "--input-json",
        help="Path to JSON file from `backlog task list --json`, or '-' for stdin.",
    )
    parser.add_argument("--project-name", required=True, help="Display project name (e.g. 'Epistemic KB Projects').")
    parser.add_argument("--project-slug", required=True, help="Project folder slug for tags (e.g. 'epistemic-kb-projects').")
    parser.add_argument("--moc", required=True, help="MoC note name for topics (e.g. '+epistemic-kb-projects').")
    parser.add_argument(
        "--case-prefix",
        default=None,
        help="Optional case ID prefix (e.g. 'EKB'). Accepted for CLI parity with dossier-project; not used for grouping.",
    )
    parser.add_argument("--language", choices=("en", "de"), default="en", help="Output language.")
    parser.add_argument("--include-done", action="store_true", help="Append a Completed table for Done tasks.")
    parser.add_argument("--timestamp", help="Optional YYYY-MM-DD HH:MM override.")

    args = parser.parse_args(argv)
    milestones: dict[str, str] | None = None
    dossier_titles: set[str] | None = None
    if args.backlog_dir is not None:
        tasks = _load_tasks_from_backlog(args.backlog_dir)
        milestones = _load_milestones(args.backlog_dir)
        dossier_titles = _load_dossier_titles(args.backlog_dir)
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
        milestones=milestones,
        dossier_titles=dossier_titles,
    )
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
