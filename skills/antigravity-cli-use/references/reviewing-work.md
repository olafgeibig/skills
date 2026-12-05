# Reviewing work with Antigravity

Load this reference when using `agy` as a reviewer or for a second opinion. Do
**not** wrap reviews in a script with a fixed rubric: a frozen prompt checks every
change against the same criteria and misses what makes *this* change risky. The
rubric must come from the subject and from the skills `agy` has loaded; the
Hermes agent's job is to hand over the subject and verify the findings afterwards.

On the configured installation, `agy` can load canonical skills by name and read
registered vaults through TurboVault. Name those resources instead of exporting
them into prompt files. Project files still need explicit directory or file
paths. See **Context handover** in `SKILL.md` for the locator rules.

## 1 — Locate the subject, then let `agy` brief itself

Use a unique scratch workspace per review run for the brief, findings, and JSON
results; add the subject repository with `--add-dir` and identify vault content
through TurboVault. A scratch workspace separates output artifacts, but is not a
read-only sandbox. Do not reuse another run's output directory: matching
filenames do not establish which conversation produced an artifact.

Before a repeat review, retire the previous run's brief/findings from the active
workspace when cleanup is authorized; preserve needed evidence in an explicitly
named archive outside the next review's context. Match artifacts to the captured
conversation ID before moving or deleting them, because another writer may own a
similarly named report. Do not copy old findings into a fresh review by default.

Before launch, establish the review boundary:

1. Inspect status and tracked paths in each repository; name the intended
   packages, authoritative spec, and known pre-existing edits in a short scope
   file. Let the reviewer inspect these sources directly; if a snapshot is needed, export only relevant paths, not the entire dirty worktree or every untracked file. For a non-git subject (an installed skill, a spec), copy the in-scope files into `subject/` and record their SHA-256; compare against the live files before disposition, so findings stay attributable to the reviewed bytes and non-mutation is proven.
2. Include new in-scope files explicitly: `git diff` omits untracked files. If
   the subject has no tracked baseline, label it a current-state/spec review; do
   not invent a before-state or attribute the full file to the implementation.
3. Separate independently executed checks from implementer self-reports. Preserve
   the actual commands and results, but keep suspect claims open for review. Count
   metadata constraints on parsed values, not serialized YAML quotes or
   whitespace.
4. Check the reviewer account, workspace sensitivity, and MCP allowlist before launch. Enumerate every read tool the brief's checks will plausibly call and put each in the allowlist — a tool missing there is denied mid-run, aborts the review, and costs a resume cycle. Treat prompt-only write prohibitions as instructions, not enforced permissions—especially with `--dangerously-skip-permissions`. If read-only enforcement is required, establish it before granting access; a later snapshot comparison can detect changes but cannot prevent them or prove no writes occurred.
5. When the review subject is a change set — a branch of several skill packages with change docs and
   linked tickets — freeze the change docs and plain-text ticket exports into the workspace beside
   the code snapshot. Consistency between code, change docs and tickets is part of the subject and
   must be reviewable as bytes; a locator the reviewer cannot resolve mid-run turns every
   consistency finding into an unverified one.

From that run's scratch workspace, use this shape (replace placeholders with
verified roots, exact project paths, and the exact model name from `agy models`):

```bash
agy --add-dir <subject-repo> --model '<exact model display name>' --output-format json -p 'Lies zuerst ./SCOPE.md. Lade die dort genannten Skills. Prüfe den Repository-Stand direkt; lies die dort benannten Vault-Notizen über TurboVault. Schreibe ./BRIEF.md: Änderungsabsicht, konkrete Prüfkriterien und Risiken. Noch keine Bewertung und keine Änderungen am Prüfgegenstand. Antworte nur mit dem Pfad.'
```

Keep the JSON envelope and capture its `conversation_id` for step 2. Include an
explicit Git baseline in `SCOPE.md` when reviewing a diff, or state that the
review is current-state/spec-based when no tracked baseline exists.

The briefing is the deliverable of step 1: it names the affected areas, the
cross-references that must still hold, and the specific risks. It is far more
targeted than any static list because the model just read the change.

## 2 — Review against that briefing, in the same conversation

```bash
agy --conversation <captured-conversation-id> --add-dir <subject-repo> --model '<exact model display name>' --output-format json -p 'Reviewe jetzt diesen Change gegen dein eigenes BRIEF.md.
Arbeite die Prüfpunkte ab, belege jeden Befund an den Originalquellen.
Nur verifizierte Befunde, keine Vermutungen, keine Stil-Nitpicks und keine
Änderungen am Prüfgegenstand. Schreibe ./FINDINGS.md: je Befund ID, Schweregrad, Datei:Zeile, Problem, Evidenz (bei empirischen Befunden den ausgeführten Befehl und die beobachtete Ausgabe), Fix; am Ende verworfene Hypothesen und nicht verifizierbare Punkte.'
```

- `--continue` (or better, `--conversation <id>` captured from step 1's
  `--output-format json` envelope, which stays safe if parallel `agy` runs occur)
  reuses the conversation, so a large diff is not read twice.
- Ask for the findings **in a file**: long prose in stdout is unreadable, and the file survives. Require the executed command and the observed output for every empirical finding, and explicit rejected-hypotheses and not-verifiable sections at the end — the reviewer's prose otherwise buries what it could not prove.
- Budget `(High)`-model structural reviews generously: step 1 + step 2 on a
  ~36-file diff with `'Gemini 4 Neon (High)'` took ~3.5m + ~10.2m, so use
  `timeout=900` (or `background=true`) rather than a 600s default; use `(Medium)`
  for routine diffs.
- Static parsing is not a runtime check: when a change introduces or modifies schema, SQL, or `.base` query artifacts, instruct step 2 to run a live runtime smoke test against the target tool/MCP (e.g. TurboVault `query_base`), or run it in the calling agent — `yaml.safe_load` misses semantic errors. Behavior claims in a skill or spec (how a CLI reacts to a flag) get the same treatment: have the reviewer exercise them in a throwaway sandbox instance created in the scratch workspace, never against live data; `--help` text and prose are not evidence of runtime behavior.
- Verify every finding you accept or fix against the current repository or
  runtime; spot-checking a few does not justify claiming all findings reproduce.
  Keep an unverified finding explicitly pending, and reject one that fails
  reproduction. If an artifact or script appears missing, resolve its path from
  the package or review workspace before rejecting the reviewer's claim.
- Classify each accepted discrepancy before editing: implementation defect,
  outdated specification, or internally contradictory specification. Read all
  clauses governing the disputed behavior and compare the baseline; do not
  silently choose one clause and call the other an implementation defect. If the
  user has already authorized that behavior, reconcile the specification;
  otherwise present the exact conflict and a recommendation before changing the
  contract. When the user chooses existing behavior, correct the specification
  and affected instructions rather than changing implementation to satisfy a
  superseded requirement. For stale consumer metadata, verify the consumer's
  current shape first; correct obsolete declarations rather than widening a
  shared compatibility contract to preserve them.
- **A pre/post snapshot difference proves that something changed, not who changed
  it.** Before reverting any file a snapshot comparison flags, identify the actor.
  A second authorized writer can share the working tree (a background
  self-improvement review, a parallel worker, the user's own editor), and its
  edits look exactly like a permission violation. Modification times and matching
  filenames do not establish authorship either. Reverting first and asking later
  destroys authorized work. Leave unknown attribution explicit; revert only when
  evidence establishes an unauthorized change.
- After applying findings, distinguish **reviewed original**, **fixes
  incorporated**, and **fixed revision re-reviewed**. Do not report the last state
  without another review of the changed bytes; a review's conditional approval
  does not verify its proposed fixes. Keep document approval status unchanged
  until the user explicitly approves it.
- When reviewing a package split or major skill upgrade, trace existing consumers
  before accepting a deferred migration: an in-place package replacement affects
  unmigrated projects immediately. Check template fields against the target lint,
  ownership of every retained rule/file, and coverage across excluded subtrees;
  manifests alone miss these seams.
- Track dispositions by finding ID: fixed, specification corrected, deferred,
  rejected, or unverified. Derive remaining counts and lists from those
  dispositions; a finding resolved by a specification correction is not still
  open. Keep executed test counts separate from earlier runs and reviewer
  self-reports, because stale totals misstate coverage.
- When asked to audit what happened or clarify review scope, inspect read-only
  first and report before making more fixes or deleting artifacts; an audit
  request is not permission to keep implementing. Separate implementation,
  consumer/config changes, review artifacts, and unrelated concurrent edits.
  Include changed specifications and consumers in integration review even when
  the primary deliverable is a package.
- Reconcile the finding dispositions with the change doc, task state, and case
  log before reporting; stale summaries obscure what was actually reviewed.
  Evaluate compatibility exceptions per subcheck and its prerequisites, not only
  by check ID, because a mixed check can combine schema validation with
  unavailable backlog checks.
- Report completion briefly: artifact, actual review verdict, incorporated fixes,
  remaining approval or verification boundary. Link the detailed report rather
  than repeating the spec. When the user asks what a check or finding means,
  explain its purpose, one concrete failure example, practical consequence, and
  proposed decision in plain language before using check numbers or severity
  labels; those identifiers are not explanations.
- `.agy-review/` belongs in `.gitignore`.
- **Resume an interrupted review run instead of restarting it.** When step 1 or
  step 2 dies mid-run (denied tool confirmation, server restart, timeout), the
  conversation survives in Antigravity's own store. Recover the ID from the run's
  log line (`Print mode: ... conversationID="..."` in the newest
  `~/.gemini/antigravity-cli/log/cli-*.log`) or from the `brain/<id>/` transcript
  directory, then re-invoke with `--conversation <id>` and the same `--model` /
  `--add-dir` set. In the resume prompt, state explicitly which action must be
  skipped and that any check depending on it is reported as unverified, so the
  reviewer completes `FINDINGS.md` rather than retrying the denied call or
  inventing a substitute tool for it.
- For a machine-readable variant, add `--output-format json --json-schema <file>`
  to step 2 — but keep the *prompt* dynamic; the schema only fixes the shape, not
  the criteria.