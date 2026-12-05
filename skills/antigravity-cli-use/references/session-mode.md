# Antigravity session mode

Load this reference when running multi-turn `agy` work across separate process
invocations. Session mode is the default for multi-turn work; the measured
behavior below was verified against agy 1.5.21.

`agy --conversation <id>` keeps one Antigravity conversation across separate
process invocations, so the file handover disappears: agy works in the
workspace itself and reads what it needs. Measured in `/tmp/agy_probe`:

| Turn | Call | Result |
| --- | --- | --- |
| 1 | `agy --output-format json -p='Merke dir: …'` | `conversation_id`, `num_turns: 1`, 4.7 s |
| 2 | `agy --conversation <id> --output-format json -p='Was steht in note.txt?'` | remembered turn 1 **and** read `note.txt` itself (`num_turns: 2`, 20 s) |
| 3 | same, asking for a **write** | `status: SUCCESS`, empty `response`, `denied_actions: [{action: write_file}]`, no file |
| 4 | same plus `--dangerously-skip-permissions` | file written correctly (`num_turns: 4`, 51 s) |

## Consequences

- Reads inside the session cwd need **no** allow-rule; writes, edits and
  `run_command` do. Pass `--dangerously-skip-permissions` (optionally with
  `--sandbox`) or add `permissions.allow` rules — headless cannot prompt.
- **Do not pass files.** Point at the workspace; the conversation already knows
  what it read. Reserve `BRIEF.md` / `diff.patch` for frozen snapshots.
- Every turn re-sends the conversation as prompt (`input_tokens` grows turn over
  turn: 11.8k → 16.5k → 33.4k), but `cache_read_tokens` shows prompt caching
  absorbing most of it. Long sessions still get slower and pricier — compact with
  `agy conversations compact` when a thread gets stale.
- Capture `conversation_id` from the first `--output-format json` envelope and
  reuse it; `--continue` is the unsafe variant when parallel runs are possible.