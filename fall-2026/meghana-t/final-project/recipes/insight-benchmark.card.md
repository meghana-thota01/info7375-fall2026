# Human card — AI Dashboard Insight Benchmark

## Purpose

Measures how often an AI model's written business-dashboard insight actually
matches the table it was given — not how fluent it sounds. Checks 3 things
by direct recomputation (no AI judging AI) and 2 things by human judgment,
then reports a single label per response plus a findings table.

## What it can verify

- Whether a model's output is valid JSON with the required fields.
- Whether every number the model cited as evidence actually appears in the
  input table.
- Whether the model's claimed percentage change is within 1 point of the
  true value, recomputed directly from the table's own rows.
- Whether the same human, re-labeling later, agrees with their earlier
  "correct driver" call (Cohen's kappa) — on the full 36-generation run,
  once it exists; not yet measured on the current 6-generation pilot.

## What it can't verify

- Whether the model's *prose* is good, clear, or useful to a business
  reader — only whether its claimed facts hold up.
- Whether a model names the right driver *for reasons that generalize* —
  it checks this one dataset's 18 tables, not the model's general skill.
- Anything about a model's behavior on data shapes not in these 18 tables
  (more than one plausible driver, ties, missing cells).
- Right now: the small-base caveat check's reliability — only 1 of 18
  tables has a real small-base effect, too few items for a meaningful kappa.
  Reported as a single case observation, not a statistic.

## Dependencies

- Python 3.10+, no external packages for the core checks (stdlib `json`
  only in `automated_checks.py`, `derive_label.py`, `findings_report.py`,
  `prompt_contract.py`).
- For a real Claude run: `claude` CLI logged into Claude Code with a
  Northeastern account (no `ANTHROPIC_API_KEY` set — see
  `scripts/run_claude_pilot.py`'s refusal check).
- For a real Gemini run: a browser and a Google account with access to
  Google AI Studio's Playground (manual — see annotated commands below).
  No scripted path exists for this side yet.
- Internet access is needed only for the two real-model steps above; every
  other script in `scripts/` runs fully offline on the committed data.

## Annotated commands

```bash
cd fall-2026/meghana-t/final-project

# 1. Prove the checkers themselves are correct before trusting any label.
python3 scripts/automated_checks.py      # runs 3 self-tests, prints results
python3 scripts/derive_label.py          # runs 4 self-tests incl. the empty-driver edge case

#    Then the full offline test suite and the plausibility audit:
python3 -m unittest discover -s tests -v   # tests/test_checks.py: no model, no login
python3 scripts/classify_citations.py      # cited figure: table cell, derived total/change, or not derivable
python3 scripts/plausibility_audit.py      # recomputes 18 answer keys; feeds impossible answers

# 2. See the whole pipeline run end to end with an explicitly labeled
#    placeholder response — no real model call, no real claim.
cd scripts && python3 full_pipeline_dryrun.py

# 3. Run a REAL Claude generation (needs claude -p logged in, no API key set).
python3 run_claude_pilot.py --model sonnet
#    Always pin --model: without it the log can only say
#    "claude-code-default-unpinned". Appends to ../reports/claude_pilot_log.json
#    (never overwrites). Read stdout before running again — each call counts
#    against your Northeastern usage limit.

# 4. Run a REAL Gemini generation — manual, by disclosed design:
#    a. python3 prompt_contract.py   # prints the exact prompt for one table
#    b. Paste that prompt into Google AI Studio's Playground, same model
#       used in the existing pilot: record the exact model name shown
#       on screen (do not assume it matches an earlier run's label).
#    c. Paste the raw response back; hand-check it against
#       automated_checks.py's three functions.

# 5. Run the privacy + honesty ethics gate before committing new real data.
cd .. && python3 scripts/ethics_gate.py
```

## What it produces

- `reports/pilot_findings.json` — per-response labels + per-check results
  for every real generation run so far (8 of a planned 36, as of this
  writing — partial, not final).
- `reports/claude_pilot_log.json` (real `claude -p` runs) / a Gemini-side
  log you create by hand — the raw model responses behind those labels.
- `reports/VERIFIED-VS-INFERRED.md` — which number is a record vs. a
  judgment, for every field this project reports.
- `reports/ethics_gate_output.txt` — the gate's real pass/fail output.
- Nothing is a dashboard, a chart, or a UI — this project's output is JSON
  and Markdown, read directly.

## Failure modes (≥4, including drift and contract-violation)

1. **Contract-violation drift** — a model can satisfy the prompt's intent
   (right driver, right number) while still failing the strict
   citation-grounding rule by citing a *derived* figure (a sum or delta)
   instead of a raw table cell. This already happened, twice: Claude's
   first 3 manual responses were labeled Contract violation in all 3 cases
   for exactly this reason, and a later, independent batch of 2 scripted
   `claude -p` responses reproduced the identical pattern — 5 of 5 real
   Claude generations so far. A reader skimming only the final label, not
   the per-check breakdown, would wrongly conclude Claude "got everything
   wrong," when it named the correct driver and percentage every time.
2. **Label drift under partial runs** — `pilot_findings.json` currently holds
   8 of a planned 36 generations. Treating its counts as the final rate
   (e.g., "Claude fails 100% of the time") rather than an 8-item pilot is a
   real misreading risk this card exists to head off.
3. **Blinding gap** — the current pilot was judged un-blinded (the judge knew
   which response came from which model while labeling it), disclosed in
   `PROJECT-FILM-BRIEF.md`. Any report built on this batch should carry that
   caveat forward, not drop it.
4. **Asymmetric tooling bias** — as of this writing, Claude's side is
   partly scripted and reproducible (2 of 5 responses via
   `run_claude_pilot.py`, 3 manual via claude.ai); Gemini's side is still
   entirely manual, copy-pasted by a human, with no scripted path at all.
   A difference in results could partly reflect this asymmetry (e.g. a typo
   in manual copy-paste) rather than a true model difference, until a
   Gemini-side script exists.
5. **Small-sample overreach on the small-base check** — only 1 of 18 tables
   has a real small-base effect. Reporting any pass/fail rate on this check
   as if it were statistically meaningful is a misuse of this project's own
   output; the card and the AI instructions both say to report it as a
   single case, not a rate.
6. **Stale model naming** — `model_name` fields recorded so far use
   `gemini-flash-latest`; a later check identified the current free-tier
   model more precisely as Gemini 4 Hydrogen (`gemini-4-hydrogen`). These
   may or may not be the same underlying model build — this has not been
   re-verified against what AI Studio's Playground actually ran at pilot
   time. Treat `model_name` as whatever string was on screen when the
   response was captured, not as a claim about the model's current name.
   **This already happened once on the Claude side:** the 2 scripted
   `claude -p` runs on 2026-12-14 were first labeled
   `claude-sonnet-5-5-via-claude-p`, but the script never passed `--model`,
   and the only record of Claude Code's default (the login screen) says
   Opus 5.5. Relabeled `claude-code-default-unpinned` on 2026-12-17, and
   `run_claude_pilot.py` now records the model it was told to use.
