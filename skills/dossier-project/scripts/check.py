#!/usr/bin/env python3
"""check.py — shape, cohesion and completeness checks for a dossier-project (v1.0).

    python3 check.py --report <project-dir>   # hard findings, exit 1 on any
    python3 check.py --audit  <project-dir>   # attention items for a human, exit 0

Strictly read-only, stdlib only. Frontmatter is read with a small parser that
accepts what vault notes actually use: block lists at any indentation
(including column 0), inline lists, quoted scalars, and YAML comments.
"""

import argparse
import json
import os
import re
import sys
import unicodedata

# --- the model, as code -----------------------------------------------------

FOLDER_TYPES = {
    "": {"utility", "moc"},
    "utility": {"utility"},
    "inbox": set(),                                       # no frontmatter allowed
    "knowledge/raw": {"document", "transcript"},
    "knowledge/distilled": {"extract", "research", "analysis"},
    "knowledge/kb": {"fact", "utility"},                  # fact + KB Log <X>.md
    "knowledge/masterdata": {"masterdata"},
    "dossiers": {"dossier"},
    "cases": {"case"},
    "activities/raw": {"document", "transcript"},
    "activities": {"extract", "research", "analysis", "note"},
    "artifacts": {"artifact"},
}

ROOT_TYPES = {"utility", "moc"}
NOT_NOTES = {"AGENTS.md", "conventions.md", "README.md", "INDEX.md"}

REQUIRED_HEADINGS = {
    "case": ["Stand", "Kontext & Grundlagen", "Log", "Ziel & Abschlusskriterien", "Aufgaben"],
    "dossier": ["Fälle", "Grundlagenwissen", "Dokumente"],
    "fact": ["Kurzfassung", "Fakten"],
    "extract": ["Kurzfassung", "Fakten"],
    "research": ["Kurzfassung", "Befunde"],
    "analysis": ["Kurzfassung", "Analyse", "Ergebnis"],
}

STATUS_VALUES = {
    "case": {"open", "active", "blocked", "closed"},
    "dossier": {"active", "archived"},
    "document": {"raw"},
    "transcript": {"raw"},
    "fact": {"draft", "reviewed", "disputed"},
    "artifact": {"draft", "final"},
}

MASTERDATA_CLASSES = {"contact", "asset", "schedule"}

ALL_TYPES = set().union(*FOLDER_TYPES.values())
FOCUS_TYPES = ALL_TYPES - ROOT_TYPES
CASE_BOUND_FOLDERS = {"cases", "activities/raw", "activities", "artifacts"}
KNOWLEDGE_FOLDERS = {"knowledge/raw", "knowledge/distilled", "knowledge/kb", "knowledge/masterdata"}

CASE_ID_RE = re.compile(r"^[A-Z][A-Z0-9]{1,7}-\d{3,}$")
DOSSIER_ID_RE = re.compile(r"^[A-Z][A-Z0-9]{1,7}-D\d{2,}$")
DATE_PREFIX = re.compile(r"^(\d{4})-?(\d{2})-?(\d{2})(?:[\s_-]|$)")
TASK_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[[^\]\r\n]\](?:\s|$)")
LINK_RE = re.compile(r"\[\[([^\]|#]+)")
H1_RE = re.compile(r"^#\s+(.+?)\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")


def name_key(text):
    return unicodedata.normalize("NFC", text.casefold())


def is_archived_rel(rel_dir):
    return rel_dir == "archive" or rel_dir.startswith("archive/")


# --- reading ----------------------------------------------------------------

class Note:
    __slots__ = ("path", "rel", "rel_dir", "folder", "name", "fm", "body", "raw", "stem")

    def __init__(self, path, rel, raw):
        self.path = path
        self.rel = rel.replace(os.sep, "/")
        self.raw = raw
        self.rel_dir = os.path.dirname(self.rel)
        self.folder = os.path.basename(self.rel_dir) if self.rel_dir else ""
        self.name = os.path.basename(path)[:-3]
        self.stem = self.name
        self.fm, self.body = parse_frontmatter(raw)

    @property
    def type(self):
        v = self.fm.get("type")
        return v if isinstance(v, str) else None

    @property
    def case_id(self):
        v = self.fm.get("case_id")
        return v.strip() if isinstance(v, str) and v.strip() else None

    @property
    def dossier_id(self):
        v = self.fm.get("dossier_id")
        return v.strip() if isinstance(v, str) and v.strip() else None

    @property
    def archived(self):
        return is_archived_rel(self.rel_dir)

    @property
    def date(self):
        return date_from_name(self.name)


def parse_frontmatter(raw):
    opening = re.match(r"\A---[ \t]*\r?\n", raw)
    if not opening:
        return {}, raw
    tail = raw[opening.end():]
    closing = re.search(r"^---[ \t]*\r?$", tail, re.M)
    if not closing:
        raise ValueError("frontmatter opening delimiter has no closing delimiter")
    block = tail[:closing.start()].splitlines()
    body = tail[closing.end():]
    fm, key = {}, None
    for line in block:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top = not line[:1].isspace()
        if top:
            m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
            if m:
                key, val = m.group(1), strip_comment(m.group(2))
                if val == "":
                    fm[key] = []
                elif val.startswith("["):
                    if not val.endswith("]"):
                        raise ValueError("unterminated inline list for %s" % key)
                    fm[key] = [clean(v) for v in split_inline(val) if v.strip()]
                else:
                    fm[key] = clean(val)
                continue
        m = re.match(r"^\s*-\s+(.*)$", line)
        if m and key is not None:
            if not isinstance(fm.get(key), list):
                fm[key] = [] if fm.get(key) in (None, "") else [fm[key]]
            fm[key].append(clean(strip_comment(m.group(1))))
    return fm, body


def strip_comment(val):
    """Remove YAML comments outside quoted scalars, including inline lists."""
    v = val.strip()
    quote, i = None, 0
    while i < len(v):
        ch = v[i]
        if quote:
            if quote == "'" and ch == "'" and i + 1 < len(v) and v[i + 1] == "'":
                i += 2
                continue
            if quote == '"' and ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in "\"'" and (i == 0 or v[:i].rstrip().endswith(("[", ","))):
            quote = ch
        elif ch == "#" and (i == 0 or v[i - 1].isspace()):
            return v[:i].rstrip()
        i += 1
    if quote:
        raise ValueError("unterminated quoted scalar")
    return v


def split_inline(val):
    out, buf, quote, i = [], "", None, 1
    while i < len(val) - 1:
        ch = val[i]
        if quote:
            buf += ch
            if quote == "'" and ch == "'" and i + 1 < len(val) - 1 and val[i + 1] == "'":
                buf += val[i + 1]
                i += 1
            elif quote == '"' and ch == "\\" and i + 1 < len(val) - 1:
                buf += val[i + 1]
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'" and not buf.strip():
            quote = ch
            buf += ch
        elif ch == ",":
            out.append(buf)
            buf = ""
        else:
            buf += ch
        i += 1
    if quote:
        raise ValueError("unterminated quoted scalar in inline list")
    out.append(buf)
    return out


def clean(v):
    """Decode supported YAML scalars, refusing malformed quoted values."""
    v = v.strip()
    if v.startswith("'"):
        if len(v) < 2 or not v.endswith("'") or "'" in v[1:-1].replace("''", ""):
            raise ValueError("invalid single-quoted scalar")
        return v[1:-1].replace("''", "'")
    if v.startswith('"'):
        try:
            return json.loads(v)
        except (ValueError, TypeError) as exc:
            raise ValueError("invalid or unsupported double-quoted scalar") from exc
    return v


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        return [x for x in v if x]
    return [v] if v else []


def is_url(value):
    return bool(re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", str(value).strip()))


def targets(values):
    """Identity: `[[a/b#c|label]]` -> `b` (the file stem). URLs are not notes."""
    out = []
    for v in as_list(values):
        if is_url(v):
            continue
        m = re.match(r"^\[\[([^\]|#]+)", str(v))
        ref = (m.group(1) if m else str(v)).strip()
        out.append(ref.split("/")[-1])
    return [t for t in out if t]


def render_source(value):
    v = str(value).strip()
    if is_url(v) or (v.startswith("[[") and v.endswith("]]")):
        return v
    return "[[%s]]" % v


def date_from_name(name):
    m = DATE_PREFIX.match(name)
    if not m:
        return None
    return "-".join(m.groups())


def scan(body):
    """[(line, visible)] — invisible inside fenced code and HTML comments."""
    out, in_fence, in_comment = [], False, False
    for ln in body.splitlines():
        st = ln.strip()
        vis = True
        if in_fence:
            vis = False
            if FENCE.match(ln):
                in_fence = False
        elif in_comment:
            vis = False
            if "-->" in st:
                in_comment = False
        elif FENCE.match(ln):
            vis = False
            in_fence = True
        elif st.startswith("<!--"):
            vis = False
            if "-->" not in st:
                in_comment = True
        out.append((ln, vis))
    return out


def visible_text(body):
    return "\n".join(line for line, vis in scan(body) if vis)


def headings(body):
    """`## ` headings outside fences and HTML comments."""
    out = []
    for line, vis in scan(body):
        if not vis:
            continue
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            out.append(m.group(1))
    return out


def first_h1(body):
    for line, vis in scan(body):
        if not vis:
            continue
        m = H1_RE.match(line)
        if m:
            return m.group(1)
    return None


def section(body, heading):
    """(start, end) of a `## heading` block outside fences and comments, or None."""
    raw = body.splitlines(keepends=True)
    offsets, pos = [], 0
    for ln in raw:
        offsets.append(pos)
        pos += len(ln)
    vis_flags = [v for _, v in scan(body)]
    start = None
    for i, ln in enumerate(raw):
        if not vis_flags[i]:
            continue
        m = re.match(r"^##\s+(.+?)\s*$", ln.rstrip("\n"))
        if m and m.group(1) == heading:
            start = offsets[i]
            continue
        if m and start is not None:
            return start, offsets[i]
    if start is None:
        return None
    return start, len(body)


def footer_block(body):
    lines = body.splitlines(keepends=True)
    visible = [v for _, v in scan(body)]
    idx = None
    for i, ln in enumerate(lines):
        if visible[i] and re.match(r"^Quellen:\s*$", ln.rstrip("\n")):
            idx = i
    if idx is None:
        return None
    for ln in lines[idx + 1:]:
        s = ln.strip()
        if not s or re.match(r"^-\s+", s):
            continue
        return None
    start = sum(len(x) for x in lines[:idx])
    return start, len(body)


def footer_lines(note):
    fb = footer_block(note.body)
    if fb is None:
        return None
    return [l.strip()[2:].strip()
            for l in note.body[fb[0]:fb[1]].splitlines()[1:] if l.strip().startswith("- ")]


# --- discovering ------------------------------------------------------------

def find_vault_root(project):
    cur = os.path.abspath(project)
    while cur != os.path.dirname(cur):
        if os.path.isfile(os.path.join(cur, "AGENTS.md")) and os.path.isdir(os.path.join(cur, "projects")):
            return cur
        cur = os.path.dirname(cur)
    sys.exit("error: no vault root found above %s (needs AGENTS.md and projects/)" % project)


def load_notes(project_dir):
    notes = []
    for dirpath, dirnames, filenames in os.walk(project_dir):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for f in sorted(filenames):
            if not f.endswith(".md") or f in NOT_NOTES:
                continue
            p = os.path.join(dirpath, f)
            try:
                with open(p, encoding="utf-8", newline="") as fh:
                    notes.append(Note(p, os.path.relpath(p, project_dir), fh.read()))
            except (UnicodeDecodeError, ValueError) as exc:
                sys.exit("error: cannot read %s: %s" % (os.path.relpath(p, project_dir), exc))
    return notes


def vault_basenames(root):
    seen = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != ".turbovault"]
        for f in filenames:
            if f.endswith(".md") and f not in NOT_NOTES:
                seen.setdefault(name_key(f[:-3]), []).append(
                    os.path.relpath(os.path.join(dirpath, f), root))
    return {k: v for k, v in seen.items() if len(v) > 1}


def text_targets(text):
    return [name_key(t.strip().split("/")[-1]) for t in LINK_RE.findall(text)]


def link_targets(note):
    """Every note this one points at — frontmatter and visible body links."""
    fm_links = []
    for v in note.fm.values():
        for item in as_list(v):
            if isinstance(item, str):
                fm_links.extend(text_targets(item))
    return fm_links + text_targets(visible_text(note.body))


def body_targets(note):
    return set(text_targets(visible_text(note.body)))


def section_targets(note, heading):
    span = section(note.body, heading)
    if span is None:
        return set()
    return set(text_targets(visible_text(note.body[span[0]:span[1]])))


def has_checkbox(text):
    return any(TASK_RE.match(line) for line, visible in scan(text) if visible)


def non_empty_str(val):
    return isinstance(val, str) and bool(val.strip())


# --- report -----------------------------------------------------------------

def report(notes, root, project_dir):
    bad = []

    archived_stems = {name_key(n.stem): n.rel for n in notes if n.archived}
    cases_by_id = {}
    dossiers_by_id = {}

    for n in notes:
        if n.archived:
            continue
        if n.rel_dir == "cases" and n.type == "case" and n.case_id:
            if n.case_id in cases_by_id:
                bad.append((n.rel, "duplicate case_id %r (also in %s)" % (
                    n.case_id, cases_by_id[n.case_id].rel)))
            else:
                cases_by_id[n.case_id] = n
        if n.rel_dir == "dossiers" and n.type == "dossier":
            did = n.dossier_id
            if not did or not DOSSIER_ID_RE.match(did):
                bad.append((n.rel, "dossier requires scalar dossier_id matching <PREFIX>-D<NN> (got %r)" % (
                    n.fm.get("dossier_id"))))
            elif did in dossiers_by_id:
                bad.append((n.rel, "duplicate dossier_id %r (also in %s)" % (
                    did, dossiers_by_id[did].rel)))
            else:
                dossiers_by_id[did] = n

    for n in notes:
        # 1. inbox/
        if n.rel_dir == "inbox" or n.rel_dir.startswith("inbox/"):
            if n.fm:
                bad.append((n.rel, "inbox/ must hold markdown without frontmatter"))
            continue

        # 2. archive/
        if n.archived:
            tags = [str(t).strip() for t in as_list(n.fm.get("tags"))]
            if "archived" not in tags:
                bad.append((n.rel, "archived note must carry tag `archived`"))
            if n.type is not None and n.type not in ALL_TYPES:
                bad.append((n.rel, "type: %r is not a dossier-project type" % n.type))
            continue

        # 3. type & folder matrix
        if n.type is None:
            bad.append((n.rel, "no type: — classify it (inbox/ is the place for unclassified notes)"))
            continue
        if n.type not in ALL_TYPES:
            bad.append((n.rel, "type: %r is not a dossier-project type" % n.type))
            continue
        allowed = FOLDER_TYPES.get(n.rel_dir)
        if allowed is None:
            bad.append((n.rel, "folder %r is not a dossier-project folder" % n.rel_dir))
            continue
        if n.type not in allowed:
            bad.append((n.rel, "type: %s not allowed in %s (allowed: %s)" % (
                n.type, n.rel_dir or "<root>", ", ".join(sorted(allowed)) or "none")))

        # 4. required headings
        note_headings = headings(n.body)
        for h in REQUIRED_HEADINGS.get(n.type, []):
            if h not in note_headings:
                bad.append((n.rel, "missing required heading: ## %s" % h))

        # 5. status & review gate
        if n.type in STATUS_VALUES:
            st = n.fm.get("status")
            if not isinstance(st, str) or st not in STATUS_VALUES[n.type]:
                bad.append((n.rel, "status: %r invalid for %s (expected %s)" % (
                    st, n.type, " | ".join(sorted(STATUS_VALUES[n.type])))))
            elif st == "reviewed" and not non_empty_str(n.fm.get("reviewed_on")):
                bad.append((n.rel, "status: reviewed requires reviewed_on: YYYY-MM-DD"))

        # 6. masterdata class & no tasks/history on masterdata/dossier
        if n.type == "masterdata":
            cls = n.fm.get("class")
            if not isinstance(cls, str) or cls not in MASTERDATA_CLASSES:
                bad.append((n.rel, "masterdata requires class: %s (got %r)" % (
                    " | ".join(sorted(MASTERDATA_CLASSES)), cls)))
            if has_checkbox(n.body) or "Aufgaben" in note_headings:
                bad.append((n.rel, "masterdata must not carry tasks — they belong to a case"))

        if n.type == "dossier":
            if has_checkbox(n.body) or "Aufgaben" in note_headings:
                bad.append((n.rel, "dossier must not carry tasks or ## Aufgaben — tasks belong to cases"))

        if n.type in ("masterdata", "dossier"):
            for h in note_headings:
                if h.lower().startswith(("erledigt", "verlauf")):
                    bad.append((n.rel, "no history section on a %s (## %s)" % (n.type, h)))

        # 7. no checkboxes in case ## Ziel & Abschlusskriterien
        if n.type == "case":
            span = section(n.body, "Ziel & Abschlusskriterien")
            if span is not None and has_checkbox(n.body[span[0]:span[1]]):
                bad.append((n.rel, "## Ziel & Abschlusskriterien must use a numbered list, not checkboxes"))

        # 8. knowledge/ rules (no case_id; knowledge/raw date prefix)
        if n.rel_dir in KNOWLEDGE_FOLDERS:
            if n.case_id is not None:
                bad.append((n.rel, "timeless knowledge note must not carry case_id:"))
            if n.rel_dir == "knowledge/raw" and not n.date:
                bad.append((n.rel, "knowledge/raw note requires YYYY-MM-DD filename date prefix"))

        # 9. case-bound rules (case_id, filename prefixes, export-ready artifacts)
        if n.rel_dir in CASE_BOUND_FOLDERS:
            cid = n.case_id
            if not cid or not CASE_ID_RE.match(cid):
                bad.append((n.rel, "%s note requires scalar case_id matching <PREFIX>-<NNN> (got %r)" % (
                    n.rel_dir, n.fm.get("case_id"))))
            else:
                if n.rel_dir == "cases":
                    if not n.name.startswith(cid + " "):
                        bad.append((n.rel, "case filename must start with '%s '" % cid))
                elif n.rel_dir == "activities/raw":
                    if n.name.startswith(cid + " ") or n.name.startswith(cid + "-"):
                        bad.append((n.rel, "activities/raw filename must not carry case_id prefix %r" % cid))
                    if not n.date:
                        bad.append((n.rel, "activities/raw filename requires YYYY-MM-DD date prefix"))
                elif n.rel_dir == "activities":
                    if not n.name.startswith(cid + " "):
                        bad.append((n.rel, "activities filename must start with '%s YYYY-MM-DD '" % cid))
                    else:
                        rest = n.name[len(cid) + 1:]
                        if not DATE_PREFIX.match(rest):
                            bad.append((n.rel, "activities filename must be '<CASE-ID> YYYY-MM-DD <Title>.md'"))
                elif n.rel_dir == "artifacts":
                    if not n.name.startswith(cid + " "):
                        bad.append((n.rel, "artifact filename must start with '%s '" % cid))
                    h1 = first_h1(n.body)
                    if h1 and cid in h1:
                        bad.append((n.rel, "export-ready artifact H1 must not contain case_id %r" % cid))
                    if LINK_RE.search(visible_text(n.body)):
                        bad.append((n.rel, "export-ready artifact body must not contain internal wikilinks"))

                # Child -> parent case link completeness
                if n.rel_dir in ("activities/raw", "activities", "artifacts"):
                    parent_case = cases_by_id.get(cid)
                    if parent_case is None:
                        bad.append((n.rel, "case_id %r matches no case note in cases/" % cid))
                    elif name_key(n.stem) not in body_targets(parent_case):
                        bad.append((n.rel, "not linked in parent case %s (add to ## Log or ## Ergebnisse)" % (
                            parent_case.rel)))

        # 10. case -> dossier scalar dossier_id relation & dossier ## Fälle completeness
        if n.type == "case":
            did = n.dossier_id
            if not did or not DOSSIER_ID_RE.match(did):
                bad.append((n.rel, "case requires scalar dossier_id matching <PREFIX>-D<NN> (got %r)" % (
                    n.fm.get("dossier_id"))))
            else:
                dos_note = dossiers_by_id.get(did)
                if dos_note is None:
                    bad.append((n.rel, "dossier_id %r matches no dossier in dossiers/" % did))
                elif name_key(n.stem) not in section_targets(dos_note, "Fälle"):
                    bad.append((n.rel, "not linked in dossier %s under ## Fälle" % dos_note.rel))

        # 11. Quellen: footer on fact / distilled (no sources: bloat in frontmatter)
        in_distilled_or_kb = n.rel_dir in ("knowledge/distilled", "knowledge/kb")
        if in_distilled_or_kb and n.type in ("fact", "extract", "research", "analysis"):
            if as_list(n.fm.get("sources")):
                bad.append((n.rel, "do not duplicate sources: in frontmatter — list sources in the `Quellen:` footer only"))
        needs_quellen = (n.type == "fact") or (
            n.rel_dir == "knowledge/distilled" and n.type in ("extract", "analysis"))
        if needs_quellen:
            have = footer_lines(n)
            if not have:
                bad.append((n.rel, "missing non-empty `Quellen:` footer for %s" % n.type))

        # 12. archive isolation — active note must never wikilink into archive/
        for t in set(link_targets(n)):
            if t in archived_stems:
                bad.append((n.rel, "links into archived note %s — remove or repoint to active successor" % (
                    archived_stems[t])))

    # 13. vault-wide case-insensitive unique basenames
    proj = os.path.abspath(project_dir)
    for name, paths in vault_basenames(root).items():
        if any(os.path.commonpath((proj, os.path.join(root, p))) == proj for p in paths):
            bad.append((name, "duplicate basename in the vault" +
                        (" — " + " | ".join(paths) if len(paths) < 5 else "")))

    if bad:
        print("REPORT — %d finding(s)\n  kind vocabulary: %s" % (
            len(bad), ", ".join(sorted(ALL_TYPES))))
        for rel, msg in bad:
            print("  %-62s %s" % (rel, msg))
        return 1
    print("REPORT — clean (%d notes)" % len(notes))
    return 0


# --- audit ------------------------------------------------------------------

def tasks_scope(project_path):
    path = re.sub(r"([/\\.^$*+?{}\[\]|()])", r"\\\1", project_path.replace(os.sep, "/"))
    return r"path regex matches /^" + path + r"\/cases\//"


def task_blocks(body):
    """Top-level Tasks fences, not examples inside other fences or comments."""
    fence, block, comment = None, None, False
    for line in body.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}[ \t]*" % len(fence), line):
                if block is not None:
                    yield block
                fence, block = None, None
            elif block is not None:
                block.append(line.strip())
        elif comment or line.lstrip().startswith("<!--"):
            comment = "-->" not in line
        else:
            m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if m:
                fence = m.group(1)
                block = [] if m.group(2).strip() == "tasks" else None


def audit(notes, project_dir, root):
    out = []
    active_notes = [n for n in notes if not n.archived]

    pointed_at = {}
    for n in active_notes:
        for t in link_targets(n):
            pointed_at.setdefault(t, set()).add(n.rel)

    for n in active_notes:
        if n.type not in ("document", "transcript", "utility", "moc") \
                and n.rel_dir != "inbox" \
                and not pointed_at.get(name_key(n.stem)):
            out.append((n.rel, "no incoming link inside project — link from case, dossier or router"))
        if n.type == "case" and n.fm.get("status") == "blocked":
            out.append((n.rel, "blocked — confirm that ## Stand names the blocker"))
        if n.type == "fact" and n.fm.get("status") in ("draft", "disputed"):
            out.append((n.rel, "KB fact status=%s — needs user review or resolution" % n.fm.get("status")))

    if not any(n.type in FOCUS_TYPES for n in active_notes):
        out.append(("<project>", "no note carries a dossier-project type yet"))

    hubs = [(n, block) for n in active_notes if not n.rel_dir and n.type in ROOT_TYPES
            for block in task_blocks(n.body)]
    if len(hubs) != 1 or hubs[0][0].type != "utility":
        out.append(("<root>", "expected exactly one task hub (utility) with one tasks block at the project root"))
    else:
        hub, block = hubs[0]
        scope = tasks_scope(os.path.relpath(project_dir, root))
        if scope not in block:
            out.append((hub.rel, "task hub must use the exact cases/ subtree: " + scope))

    manual = os.path.join(project_dir, "AGENTS.md")
    if os.path.isfile(manual):
        with open(manual, encoding="utf-8") as fh:
            if not re.search(r"^\s*case_prefix\s*:\s*[A-Z][A-Z0-9]{1,7}\b", fh.read(), re.M):
                out.append(("AGENTS.md", "missing `case_prefix: <PREFIX>` declaration"))
    else:
        out.append(("AGENTS.md", "missing project manual AGENTS.md"))

    if out:
        print("AUDIT — %d item(s) for a human" % len(out))
        for rel, msg in out:
            print("  %-62s %s" % (rel, msg))
    else:
        print("AUDIT — nothing missing")
    return 0


# --- main -------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Shape, cohesion and completeness checks for a dossier-project.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--report", action="store_true", help="hard findings, exit 1 on any")
    g.add_argument("--audit", action="store_true", help="attention items for a human, exit 0")
    ap.add_argument("project", help="project directory, e.g. projects/example")
    a = ap.parse_args()

    project_dir = a.project.rstrip("/")
    if not os.path.isdir(project_dir):
        sys.exit("error: %s is not a directory" % project_dir)
    root = find_vault_root(project_dir)
    notes = load_notes(project_dir)

    if a.report:
        return report(notes, root, project_dir)
    return audit(notes, project_dir, root)


if __name__ == "__main__":
    sys.exit(main())
