---
status: RUNNABLE-SAMPLE
todos_open: 0
last_gate: 2026-12-17 — offline tests, plausibility audit and ethics gate all pass; see ../RUN_LOG.md
attestation: ../reports/ATTESTATION.md (human-signed 2026-12-17; 4 of 7 items checked, 3 explained)
recipe_version: 1.1
human_card: insight-benchmark.card.md
---

# AI Instructions — AI Dashboard Insight Benchmark

Read-first order: this file, then `PROJECT-FILM-BRIEF.md` (the project's full
plan and honest history), then `../reports/VERIFIED-VS-INFERRED.md`. Do not
run anything before reading all three.

## 1. Executive summary

This project tests whether an AI model's written dashboard insight actually
matches what a business table shows — not whether it reads well. It sends 18
real tables (real Superstore retail transactions, 2023–2026) through a fixed
prompt contract to two models (Claude, via `claude -p`; Gemini, via Google AI
Studio — see §3 for why that one isn't scripted), runs 3 automated checks and
2 human-judgment checks on each response, and reports a precedence-ordered
label per response plus a findings table. You are either extending this
pipeline, running it, or auditing it — in all three cases, treat every number
it has already produced as real unless `VERIFIED-VS-INFERRED.md` labels it a
judgment call, and never silently round a partial run (8 of 36 generations
done, as of this writing) up to "complete."

## 2. Required reads

- `../PROJECT-FILM-BRIEF.md` — the full plan, the honest resource-access log,
  and the first real 6-generation comparative finding. Read the "Honest
  note" paragraphs at the end before touching the pilot data; they disclose
  a real blinding gap and a real AI-assisted judgment call.
- `../reports/VERIFIED-VS-INFERRED.md` — which field in which file is a
  record, a script output, or a human/model judgment. Read before quoting
  any number from this project anywhere (a video, a README, a PR).
- `scripts/derive_label.py` module docstring — the precedence order
  (Contract violation → Wrong driver → Wrong number → Misleading small base
  → Correct) and the empty-driver edge case. Get this wrong and every label
  downstream is wrong.

## 3. Phase gates

Each gate has a real failure path — if a gate can't fail, it isn't a gate.

| Gate | Pass condition | Failure path |
|---|---|---|
| **G1 — Table integrity** | `scripts/automated_checks.py` run as `__main__` passes both the correct- and wrong-response self-tests (exit 0, both assertions hold) | If either self-test fails, STOP. Do not generate against `data/real_tables.json` until the checker itself is proven correct — a broken checker silently mislabels every downstream response. |
| **G2 — No API key** | `grep -ri "ANTHROPIC_API_KEY\|sk-ant-\|sk-proj-" scripts/ data/ reports/` returns nothing live (a docstring explaining the rule is fine; a real key or a `os.environ.get("ANTHROPIC_API_KEY")` read used to actually authenticate is not) | If a key appears, STOP and remove it before any commit. This is an entry condition, not a style note — the project is not gradable with a key in it. |
| **G3 — Schema valid before anything else** | `check_schema_valid()` returns `True` for a given model response | If `False`, the response is labeled **Contract violation** immediately; do not run citation/tolerance checks on it (they're skipped, not failed — see `derive_label.py` lines 27–29) and do not ask a human to judge driver-correctness on a schema-invalid response. |
| **G4 — Citation grounding** | Every number in `cited_figures` exists verbatim in the table's own rows | If any cited figure is absent from the table, label **Contract violation**, even if the claimed driver and percentage are both correct — this is the exact failure Claude's 3-generation pilot showed (right answer, ungrounded citation). Do not weaken this check to make a model look better. |
| **G5 — Ethics gate (privacy + honesty)** | `scripts/ethics_gate.py` exits 0 | If it exits non-zero, no run happens — not "run and fix later." See §7. |
| **G6 — Plausibility audit** | `scripts/plausibility_audit.py` exits 0: all 18 stored ground truths match a recomputation from raw rows, and every impossible or malformed answer (e.g. +5000%, a boolean percentage, a missing human label) is rejected or scored wrong | If it exits 1, STOP. A flagged case means the checker would quietly score a bad answer; fix the checker (and add a test in `tests/`) before labeling anything. |
| **G7 — Human labels present** | `derive_label()` is called with a real True/False for `q1_correct_driver`, and for `q2_small_base_caveat` on small-base tables | `derive_label()` raises `ValueError`. Do not catch it and substitute a default; get the human judgment. |

## 4. Primary stored tools

No single stored orchestration script runs the full pipeline against live
models end to end — that is a deliberate, disclosed gap, not an oversight.
What exists:

- `scripts/prompt_contract.py` — builds the exact prompt and the required
  response schema from a table. Stored, deterministic, has a `__main__` demo.
- `scripts/automated_checks.py` — the 3 automated checks. Stored,
  deterministic, self-testing.
- `scripts/derive_label.py` — precedence-ordered label derivation. Stored,
  deterministic, self-testing (4 assertions, including the empty-driver edge
  case named in the Appendix).
- `scripts/findings_report.py` — aggregates labeled results into counts and
  individual check pass rates. Stored, deterministic, self-testing.
- `scripts/full_pipeline_dryrun.py` — chains all of the above with an
  explicitly labeled placeholder response, to prove the mechanics work with
  no real model call. Stored.
- `scripts/run_claude_pilot.py` — calls Claude for real, via `claude -p`
  (no API key). Stored, but **only covers the Claude side**: Gemini has no
  stored calling script. The 3 real Gemini generations run so far were made
  by hand in Google AI Studio's Playground (pasting the exact prompt that
  `prompt_contract.py` generates, pasting the response back) — disclosed in
  `PROJECT-FILM-BRIEF.md`'s Nov 23 entry. If you add a scripted Gemini
  caller, it must not use a Google API key either, unless that key is
  entered interactively at run time and never written to disk or committed
  — match the spirit of the no-API-key rule even though it's an Anthropic
  rule by letter.
- `scripts/ethics_gate.py` — the privacy + honesty gate (§7). Scans tracked
  and staged files for keys and personal email addresses.
- `scripts/plausibility_audit.py` — recomputes all 18 ground truths and feeds
  the checker impossible answers (§3, G6).
- `tests/test_checks.py` — the offline test suite (§7).
- `scripts/classify_citations.py` — classifies every cited figure as a table
  cell, a value derived from the table (total or change), or not derivable.
  Run it before calling a citation failure a hallucination.

If you are an agent being asked to "just run the benchmark," say plainly that
no single command does that today, and name which stored script covers which
piece instead of inventing one.

## 5. Workflow

1. Run G1 (automated_checks.py self-test) before touching anything else.
2. To add a new table: append to `data/all_tables.json` (synthetic/demo) or
   `data/real_tables.json` (real, ground-truth-verifiable) following the
   existing schema (`table_id`, `domain`, `source`, `years_compared`,
   `small_base`, `columns`, `rows`, `ground_truth`). Never add a table whose
   `ground_truth` you invented rather than recomputed from `rows`.
3. To run a real Claude generation: `python3 scripts/run_claude_pilot.py --model sonnet`
   (or another model name) on a machine logged into Claude Code with a
   Northeastern account (no `ANTHROPIC_API_KEY` set — the script refuses to
   run if the variable exists, and strips it from the `claude -p`
   subprocess). Always pass `--model`; without it the log records
   `claude-code-default-unpinned`, because the script cannot see which model
   Claude Code picked. Output appends to `reports/claude_pilot_log.json`
   with the run time and `claude --version`.
4. To run a real Gemini generation: follow `recipes/insight-benchmark.card.md` §
   "annotated commands" — this step is manual by disclosed design.
5. For each new real response: run the 3 automated checks, then get the 2
   human judgments (correct driver? small-base caveat, if applicable?), then
   call `derive_label.derive_label(...)` with those 4 inputs. Append the
   result to `reports/pilot_findings.json` (don't overwrite prior entries).
6. Re-run `scripts/findings_report.py`-style aggregation whenever
   `pilot_findings.json` changes, and refresh any number quoted elsewhere
   (README, portfolio piece, video script) from the regenerated output —
   never hand-edit a reported count.
7. Log every session's real decisions in `../FRICTIONAL.md` (dated) and every
   real run's command + outcome in `../RUN_LOG.md`, the same day.

## 6. Output contract

Every script in `scripts/` that produces a labeled result must emit a dict
containing: `table_id`, `model_name` (the exact string the model call
actually used — not a marketing name), `final_label` (one of the 5
precedence categories), `checks` (all 5, with `None` where a check was
correctly skipped, never a fabricated `True`/`False`), and `messages` (the
human-readable reason for each check, not just the boolean). A result
missing any of these keys is not gradeable output — fix the script, don't
hand-patch the JSON.

## 7. Verification checks

- Schema/citation/tolerance checks: re-run `scripts/automated_checks.py` and
  `scripts/derive_label.py` directly (`python3 <file>.py`) — both carry their
  own assertions and will raise if broken.
- Ethics gate: `cd .. && python3 scripts/ethics_gate.py` — must print PASS for
  both the privacy and honesty checks before any new real data enters the
  repo. Its real output goes in `../reports/ethics_gate_output.txt`, refreshed
  each time it's run, never hand-edited.
- Plausibility: `python3 scripts/plausibility_audit.py` must exit 0 (G6).
- Test suite (offline, no model, no login): `python3 -m unittest discover -s tests -v`
  must pass. Model behaviour is tested on recorded real `claude -p` output in
  `tests/fixtures/`, never on a live call.
- Reproducibility: `scripts/full_pipeline_dryrun.py` must still run clean
  (explicit placeholder, no real claim) after any change to the 4 core
  modules — if it breaks, the core pipeline is broken, not just the dry run.

## 8. Logging rules

- `../FRICTIONAL.md`: one dated entry per session with a real decision,
  switch, or correction — written the day it happens, never backfilled or
  smoothed over after the fact. A disclosed mistake (like the un-blinded
  first batch) stays in the log; do not delete or soften a prior entry to
  make the project look more finished than it was.
- `../RUN_LOG.md`: one entry per real run of any script against real data —
  the exact command, the date, and either the real output or a pointer to
  the file it wrote. A run that errored belongs in the log too, with the
  real error.

### Log template

`scripts/run_claude_pilot.py` appends this entry to `../RUN_LOG.md` by itself
after every real run. For any other real run, append it by hand, the same day:

```markdown
## YYYY-MM-DD — <what ran>
- **Recipe:** insight-benchmark
- **Input:** data/real_tables.json (table ids: ...)
- **Command:** `...`
- **Model:** <model passed with --model, or claude-code-default-unpinned>
- **Output:** reports/... (raw responses incl. the exact prompt sent)
- **Worked:** ...
- **Did not work:** ... (errors verbatim)
- **Evidence:** per-table schema / citations / tolerance results
- **Human labels still needed:** correct_driver, small_base_caveat (small-base tables)
- **Next:** ...
```

## 9. Stop conditions

Stop and surface the problem to a human instead of proceeding if:

- The ethics gate (`scripts/ethics_gate.py`) exits non-zero.
- Any script would read or write a real API key (Anthropic, Google, or
  otherwise) to authenticate a call — flag it, don't route around it.
- A number you're about to report (a count, a rate, a label) has no script
  output or table row behind it — write "not yet run" instead of a number.
- You cannot tell, from the data alone, whether a figure in a model response
  is a raw table cell or a derived value (sum/delta/percent) — this is
  exactly the ambiguity that caused Claude's pilot citations to fail G4;
  don't paper over it by assuming either way.
- A requested change would make this file and `recipes/insight-benchmark.card.md`
  disagree — update both in the same commit, or don't make the change yet.
