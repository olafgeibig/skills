#!/usr/bin/env python3
"""selftest.py — regression suite for dossier-project v1.0. No dependencies, no network.

    python3 selftest.py            # all scenarios
    python3 selftest.py -k archive # only scenarios whose name contains "archive"

Builds a throwaway vault in a temp directory, exercises all templates in `assets/`,
`check.py --report` / `--audit`, `search.py`, and `eml_to_md.py`. Exit 0 = all green.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ASSETS = os.path.join(SKILL, "assets")
CHECK = os.path.join(HERE, "check.py")

VALUES = {
    "{{Projekt}}": "Demo",
    "{{PREFIX}}": "ERBDI",
    "{{CASE-ID}}": "ERBDI-001",
    "{{DOSSIER-ID}}": "ERBDI-D01",
    "{{Dossier}}": "Nachlass",
    "{{Dossier-Titel}}": "Nachlass",
    "{{Fall-Titel}}": "Grundbuch",
    "{{x}}": "demo",
    "{{Projektpfad-RegEx}}": r"projects\/demo",
    "{{action}}": "@computer",
    "{{kurz-id}}": "a1",
    "{{YYYY-MM-DD}}": "2026-11-14",
    "{{12}}": "12",
    "{{34}}": "34",
    "{{Fakt}}": "Fakt",
    "{{Fakt-Titel}}": "Gebührenfrist",
    "{{Quelle}}": "2026-11-03 Bescheid",
    "{{raw-Notiz}}": "2026-11-03 Bescheid",
    "{{Relativer Pfad oder URL des Originals}}": "https://example.org/bescheid",
    "{{Prüfsumme des Originals}}": "deadbeef",
    "{{Titel}}": "Grundbuch",
    "{{Titel ohne CASE-ID}}": "Antrag an das Grundbuchamt",
    "{{Thema}}": "Behörden",
    "{{+Projekt oder CASE-ID Fall-Titel}}": "+Demo",
    "{{https://…}}": "https://example.org/gesetz",
}

PLACEMENT = [
    ("template-moc.md", "+Demo.md"),
    ("template-task-hub.md", "Aufgaben Demo.md"),
    ("template-dossier.md", "dossiers/Nachlass.md"),
    ("template-case.md", "cases/ERBDI-001 Grundbuch.md"),
    ("template-document.md", "knowledge/raw/2026-11-03 Bescheid.md"),
    ("template-extract.md", "knowledge/distilled/Bescheid Auszug.md"),
    ("template-research.md", "knowledge/distilled/Recherche Gebühren.md"),
    ("template-analysis.md", "knowledge/distilled/Analyse Frist.md"),
    ("template-fact.md", "knowledge/kb/Gebührenfrist.md"),
    ("template-masterdata.md", "knowledge/masterdata/Behörden.md"),
    ("template-activity.md", "activities/ERBDI-001 2026-11-14 Telefonat.md"),
    ("template-artifact.md", "artifacts/ERBDI-001 Antrag.md"),
]


class Vault:
    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="dossier-selftest-")
        self.write("AGENTS.md", "# vault\n")
        self.write("projects/demo/AGENTS.md",
                   "Projektform: vault\nProjekttyp: dossier-project\nContainertyp: vault\ncase_prefix: ERBDI\n")

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return p

    def path(self, rel=""):
        return os.path.join(self.root, "projects/demo", rel) if rel else os.path.join(self.root, "projects/demo")

    def read(self, rel):
        with open(self.path(rel), encoding="utf-8") as fh:
            return fh.read()

    def patch(self, rel, old, new):
        cur = self.read(rel)
        assert old in cur, "fixture text not found in %s: %r" % (rel, old[:60])
        self.write_note(rel, cur.replace(old, new, 1))

    def write_note(self, rel, text):
        target = self.path(rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run(self, *args):
        r = subprocess.run([sys.executable, "-B", CHECK] + list(args) + ["projects/demo"],
                           cwd=self.root, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def build_templates(self):
        for name, rel in PLACEMENT:
            with open(os.path.join(ASSETS, name), encoding="utf-8") as fh:
                text = fh.read()
            for k, v in VALUES.items():
                text = text.replace(k, v)
            text = re.sub(r"\{\{[^}]*\}\}", "Platzhalter", text)
            left = re.findall(r"\{\{[^}]*\}\}", text)
            assert not left, "%s still holds placeholders: %s" % (name, left[:3])
            self.write_note(rel, text)
        # knowledge/raw doc has no case_id; link activity & artifact in case log/results
        self.patch("knowledge/raw/2026-11-03 Bescheid.md",
                   'case_id: ""                                         # Pflicht in activities/raw/; weglassen in knowledge/raw/\n',
                   "")
        self.patch("cases/ERBDI-001 Grundbuch.md",
                   "- 2026-11-14 — **Note** — Fall eröffnet.",
                   "- 2026-11-14 — **Note** [[ERBDI-001 2026-11-14 Telefonat]] — Telefonat.")
        self.patch("cases/ERBDI-001 Grundbuch.md",
                   "## Ergebnisse\n",
                   "## Ergebnisse\n\n- [[ERBDI-001 Antrag]]\n")
        # Also add a case-bound raw file in activities/raw/ linked from case log
        self.write_note(
            "activities/raw/2026-11-10 E-Mail Amt.md",
            "---\ndescription: E-Mail vom Amt\ntype: document\nstatus: raw\n"
            "created: 2026-11-10\nupdated: 2026-11-10\ncase_id: \"ERBDI-001\"\n"
            "tags:\n- project/demo\ntopics:\n- '[[ERBDI-001 Grundbuch]]'\n---\n\n# E-Mail Amt\n\nText.\n"
        )
        self.patch("cases/ERBDI-001 Grundbuch.md",
                   "- 2026-11-14 — **Note** [[ERBDI-001 2026-11-14 Telefonat]] — Telefonat.",
                   "- 2026-11-14 — **Note** [[ERBDI-001 2026-11-14 Telefonat]] — Telefonat.\n"
                   "- 2026-11-10 — **Document** [[2026-11-10 E-Mail Amt]] — Eingangsbestätigung.")

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)


RESULTS = []


def expect(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print("  %s  %s%s" % ("PASS" if cond else "FAIL", name,
                          "" if cond else "\n        " + str(detail)[:600]))


# --- scenarios ---------------------------------------------------------------

def t_templates_clean(v):
    v.build_templates()
    code, out = v.run("--report")
    expect("all v1.0 templates pass --report cleanly", code == 0 and "clean" in out, out)
    code, out = v.run("--audit")
    expect("audit passes with exit 0 and flags draft KB fact",
           code == 0 and "KB fact status=draft" in out and "task hub" not in out
           and "case_prefix" not in out, out)


def t_readonly(v):
    v.build_templates()
    before = {rel: v.read(rel) for _, rel in PLACEMENT}
    v.run("--report")
    v.run("--audit")
    after = {rel: v.read(rel) for _, rel in PLACEMENT}
    expect("--report and --audit write nothing", before == after)


def t_case_id_and_prefixes(v):
    v.build_templates()
    # Wrong prefix on activities/raw (must NOT have case_id prefix)
    v.write_note(
        "activities/raw/ERBDI-001 2026-11-11 Mail.md",
        "---\ndescription: x\ntype: document\nstatus: raw\ncase_id: \"ERBDI-001\"\n---\n# Mail\n"
    )
    # Missing date prefix on activities/
    v.write_note(
        "activities/ERBDI-001 Notiz.md",
        "---\ndescription: x\ntype: note\ncase_id: \"ERBDI-001\"\n---\n# Notiz\n"
    )
    # Timeless knowledge note carrying case_id
    v.patch("knowledge/kb/Gebührenfrist.md", "status: draft", "status: draft\ncase_id: \"ERBDI-001\"")
    # Unlinked activity not in case log
    v.write_note(
        "activities/ERBDI-001 2026-11-15 Vergessen.md",
        "---\ndescription: x\ntype: extract\ncase_id: \"ERBDI-001\"\n---\n# Vergessen\n\n## Kurzfassung\nx\n\n## Fakten\n- y\n"
    )
    code, out = v.run("--report")
    expect("activities/raw rejects case_id prefix", "must not carry case_id prefix" in out, out)
    expect("activities requires <CASE-ID> YYYY-MM-DD prefix", "<CASE-ID> YYYY-MM-DD" in out, out)
    expect("knowledge rejects case_id", "must not carry case_id" in out, out)
    expect("unlinked case child reported", "not linked in parent case" in out, out)


def t_dossier_and_case_rules(v):
    v.build_templates()
    # Checkbox in Ziel & Abschlusskriterien
    v.patch("cases/ERBDI-001 Grundbuch.md",
            "1. Platzhalter",
            "- [ ] Falsche Checkbox")
    # Checkbox & Aufgaben heading in dossier
    v.patch("dossiers/Nachlass.md",
            "## Dokumente",
            "## Aufgaben\n\n- [ ] Falsch\n\n## Dokumente")
    # Case missing from dossier ## Fälle + invalid status 'rejected'
    v.write_note(
        "cases/ERBDI-002 Hausverkauf.md",
        "---\ndescription: Verkauf\ntype: case\ncase_id: \"ERBDI-002\"\ndossier_id: \"ERBDI-D01\"\n"
        "status: rejected\n---\n# ERBDI-002 Hausverkauf\n\n## Stand\nx\n\n## Kontext & Grundlagen\nx\n\n"
        "## Log\n- x\n\n## Ziel & Abschlusskriterien\n1. x\n\n## Aufgaben\n"
    )
    code, out = v.run("--report")
    expect("checkbox in Ziel & Abschlusskriterien rejected", "must use a numbered list" in out, out)
    expect("dossier tasks/Aufgaben rejected", "dossier must not carry tasks" in out, out)
    expect("case missing from dossier ## Fälle reported", "not linked in dossier" in out, out)
    expect("rejected status is invalid on case", "status: 'rejected' invalid for case" in out, out)


def t_gates_and_masterdata(v):
    v.build_templates()
    # reviewed without reviewed_on
    v.patch("knowledge/kb/Gebührenfrist.md", "status: draft", "status: reviewed")
    # sources: duplicated in frontmatter of distilled/fact
    v.patch("knowledge/distilled/Bescheid Auszug.md", "as_of: 2026-11-14",
            "as_of: 2026-11-14\nsources:\n- '[[2026-11-03 Bescheid]]'")
    # masterdata without valid class + with checkbox
    v.patch("knowledge/masterdata/Behörden.md", "class: contact   # contact | asset | schedule", "class: wrong")
    v.patch("knowledge/masterdata/Behörden.md", "# Behörden", "# Behörden\n\n- [/] Aufgabe")
    # artifact with H1 case_id and body wikilink
    v.patch("artifacts/ERBDI-001 Antrag.md", "# Antrag an das Grundbuchamt", "# ERBDI-001 Antrag")
    v.patch("artifacts/ERBDI-001 Antrag.md", "-->\n\nPlatzhalter", "-->\n\nSiehe [[Nachlass]].")
    code, out = v.run("--report")
    expect("reviewed without reviewed_on rejected", "requires reviewed_on" in out, out)
    expect("frontmatter sources: rejected on distilled/fact", "do not duplicate sources: in frontmatter" in out, out)
    expect("invalid masterdata class rejected", "masterdata requires class" in out, out)
    expect("masterdata checkbox rejected", "masterdata must not carry tasks" in out, out)
    expect("artifact H1 case_id rejected", "H1 must not contain case_id" in out, out)
    expect("artifact body wikilink rejected", "must not contain internal wikilinks" in out, out)


def t_archive_isolation(v):
    v.build_templates()
    v.write_note(
        "archive/Alt-Fakt.md",
        "---\ndescription: Alt\ntype: fact\ntags:\n- project/demo\n---\n# Alt\n"
    )
    v.patch("dossiers/Nachlass.md", "## Dokumente", "## Dokumente\n\n- [[Alt-Fakt]]")
    code, out = v.run("--report")
    expect("archived note requires archived tag", "must carry tag `archived`" in out, out)
    expect("active link into archive rejected", "links into archived note" in out, out)

    v.patch("archive/Alt-Fakt.md", "- project/demo", "- project/demo\n- archived")
    v.patch("dossiers/Nachlass.md", "\n- [[Alt-Fakt]]", "")
    code, out = v.run("--report")
    expect("clean archive isolation passes", code == 0 and "clean" in out, out)


def t_headings_and_duplicates(v):
    v.build_templates()
    v.patch("cases/ERBDI-001 Grundbuch.md", "## Aufgaben", "```\n## Aufgaben\n```")
    v.write("wiki/NACHLASS.md", "# Other\n")
    v.write_note("Aufgaben Demo.md", "---\ntype: utility\n---\n```tasks\npath includes projects/demo\n```\n")
    code, out = v.run("--report")
    expect("fenced heading is ignored", "missing required heading: ## Aufgaben" in out, out)
    expect("case-insensitive vault duplicate detected", "duplicate basename" in out, out)
    _, aout = v.run("--audit")
    expect("mis-scoped task hub reported in audit", "cases/" in aout, aout)


def t_sources_and_yaml(v):
    v.build_templates()
    v.write_note(
        "knowledge/distilled/Alpha.md",
        "---\ndescription: Alpha\ntype: extract\nas_of: 2026-11-14\n---\n# Alpha\n\n"
        "## Kurzfassung\nx\n\n## Fakten\n- y\n"
    )
    code, out = v.run("--report")
    expect("missing Quellen footer on extract reported", "missing non-empty `Quellen:` footer" in out, out)
    v.write_note("inbox/notiz.md", "---\ntype: note\n---\n# Bad\n")
    code, out = v.run("--report")
    expect("inbox frontmatter rejected", "inbox/ must hold markdown without frontmatter" in out, out)


def t_search(v):
    v.build_templates()
    project = v.path()
    v.write_note(
        "archive/Alt-Gebühren.md",
        "---\ndescription: Alt\ntype: fact\ntags:\n- project/demo\n- archived\n---\n"
        "# Alt\n\n## Kurzfassung\n\nGebühren archiviert.\n"
    )

    def run_search(mode, *args):
        return subprocess.run([sys.executable, "-B", os.path.join(HERE, "search.py"), mode,
                               project, *args], capture_output=True, text=True)

    r = run_search("topic", "--query", "Gebühren", "--json")
    paths = [row["path"] for row in json.loads(r.stdout)] if r.returncode == 0 else []
    expect("search excludes archive/ by default",
           r.returncode == 0 and "knowledge/distilled/Recherche Gebühren.md" in paths
           and "archive/Alt-Gebühren.md" not in paths, r.stdout + r.stderr)
    r = run_search("topic", "--query", "Gebühren", "--include-archive", "--json")
    paths_all = [row["path"] for row in json.loads(r.stdout)] if r.returncode == 0 else []
    expect("search --include-archive includes archive/",
           r.returncode == 0 and "archive/Alt-Gebühren.md" in paths_all, r.stdout + r.stderr)
    r = run_search("chain", "--note", "cases/ERBDI-001 Grundbuch.md", "--json")
    expect("chain reads topics and body edges",
           r.returncode == 0 and "Nachlass" in r.stdout and "ERBDI-001 Antrag" in r.stdout, r.stdout + r.stderr)


def t_eml(v):
    from email.message import EmailMessage
    import hashlib

    m = EmailMessage()
    m["Subject"] = "Test"
    m.set_content("Nachricht\n<https://example.org/beleg>\nperson@example.org <mailto:person@example.org>")
    m.add_attachment(b"", maintype="application", subtype="octet-stream", filename="leer.bin")
    m.add_attachment(b"inline", maintype="image", subtype="png", filename="bild.png",
                     disposition="inline", cid="<bild>")
    m.add_attachment(EmailMessage(), filename="weitergeleitet.eml")
    raw = m.as_bytes()
    path = v.write("test.eml", raw.decode("ascii"))
    r = subprocess.run([sys.executable, os.path.join(HERE, "eml_to_md.py"), path],
                       capture_output=True, text=True)
    expect("attachment hashes cover actual zero-byte and inline payloads", r.returncode == 0
           and hashlib.sha256(b"").hexdigest() in r.stderr
           and hashlib.sha256(b"inline").hexdigest() in r.stderr
           and hashlib.sha256(raw).hexdigest() in r.stderr and "bild.png" not in r.stdout,
           r.stdout + r.stderr)
    expect("no empty hash fabricated for non-byte MIME attachment", "weitergeleitet.eml" in r.stderr
           and hashlib.sha256(b"").hexdigest() not in next(
               (line for line in r.stderr.splitlines() if "weitergeleitet.eml" in line), ""), r.stderr)
    expect("standalone evidence link preserved, duplicate annotation removed",
           "<https://example.org/beleg>" in r.stdout and "person@example.org" in r.stdout
           and "mailto:" not in r.stdout, r.stdout)
    r2 = subprocess.run([sys.executable, os.path.join(HERE, "eml_to_md.py"), path, "--no-header"],
                        capture_output=True, text=True)
    expect("--no-header omits outer header block",
           r2.returncode == 0 and "Betreff:" not in r2.stdout and "Nachricht" in r2.stdout, r2.stdout)


SCENARIOS = [
    ("templates-clean", t_templates_clean),
    ("readonly", t_readonly),
    ("case-id-and-prefixes", t_case_id_and_prefixes),
    ("dossier-and-case-rules", t_dossier_and_case_rules),
    ("gates-and-masterdata", t_gates_and_masterdata),
    ("archive-isolation", t_archive_isolation),
    ("headings-and-duplicates", t_headings_and_duplicates),
    ("sources-and-yaml", t_sources_and_yaml),
    ("search", t_search),
    ("eml", t_eml),
]


def main():
    want = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "-k" else None
    print("selftest — %s" % SKILL)
    for name, fn in SCENARIOS:
        if want and want not in name:
            continue
        print("\n[%s]" % name)
        v = Vault()
        try:
            fn(v)
        except AssertionError as e:
            expect("%s crashed" % name, False, e)
        finally:
            v.close()
    bad = [r for r in RESULTS if not r[1]]
    print("\n%d checks, %d failed" % (len(RESULTS), len(bad)))
    if bad:
        for name, _, detail in bad:
            print("  FAILED: %s" % name)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
