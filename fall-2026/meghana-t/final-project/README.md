# AI Dashboard Insight Benchmark

## What it is

A benchmark that tests whether an AI model's written business-dashboard
insight actually matches the table it was given. It sends 18 real tables
(real Superstore retail transactions, 2023–2026) through a fixed prompt
contract to two models, runs 3 automated checks (no AI judging AI) and 2
human-judgment checks on each response, and reports a precedence-ordered
label plus a findings table. See `recipes/insight-benchmark.card.md` for what it can
and can't verify, and `PROJECT-FILM-BRIEF.md` for the full plan and honest
history.

## Install

Requirements: Python 3.10+ and Git. The pipeline uses the Python standard
library only; nothing to `pip install`. (`data/sample_-_superstore.xlsx` is
the raw source file; the 18 tables already extracted from it are committed
in `data/real_tables.json`, so no spreadsheet library is needed to run
anything.)

```bash
git clone https://github.com/meghana-thota01/info7375-fall2026
cd info7375-fall2026
git checkout contrib/meghana-t-ai-insight-benchmark
cd fall-2026/meghana-t/final-project
```

## Tests

Offline, no model, no login, no internet. Model behaviour is tested on
**recorded** real `claude -p` responses (`tests/fixtures/`), not live calls.

```bash
python3 -m unittest discover -s tests -v   # offline test suite
python3 scripts/plausibility_audit.py      # recomputes all 18 answer keys; feeds impossible answers
python3 scripts/ethics_gate.py             # privacy + honesty gate (needs the git checkout)
```

## How to run it

```bash
# The checkers' own self-tests and the pipeline, fully offline:
python3 scripts/automated_checks.py
python3 scripts/derive_label.py
python3 scripts/findings_report.py         # self-test on SYNTHETIC placeholder rows (labeled as such)
python3 scripts/check_real_response.py
python3 scripts/real_findings_so_far.py    # regenerates reports/pilot_findings.json from recorded responses
python3 scripts/full_pipeline_dryrun.py

# A real model call — the ONLY step that needs a model and internet.
# Needs Claude Code logged in with a Northeastern account; no API key.
python3 scripts/run_claude_pilot.py --model sonnet
```

Every command except the last runs offline, deterministically, on the data
already committed in `data/`. See `recipes/insight-benchmark.card.md` for the annotated
version of each command, and `recipes/insight-benchmark.md` for the
nine-section AI-facing instructions.

## How it was validated

- **The checkers validate themselves.** `automated_checks.py` and
  `derive_label.py` each carry their own `__main__` self-tests — including a
  named edge case from the Methods appendix (an empty `claimed_driver` must
  score as "Wrong driver," not "Contract violation") — and both must pass
  before any real model response is labeled. `ethics_gate.py` re-derives
  every count this project claims (18 tables, 1 small-base table, 8 of 36
  generations run) directly from the committed data files, and re-runs
  `real_findings_so_far.py` into a clean temp directory to prove
  `reports/pilot_findings.json` matches the stored script's output exactly —
  i.e., it was not hand-edited.
- **Negative-tested, not just positive-tested.** Before trusting the ethics
  gate, I hand-tampered one real label in `pilot_findings.json`
  (`Contract violation` → `Correct`) and confirmed the gate catches it and
  exits 1 with a real diff — see `RUN_LOG.md`'s 2026-12-13 entries.
- **A real pilot already produced a genuine, checkable finding**, not a
  placeholder: Claude's first 3 manual responses (via claude.ai) all named
  the correct driver and percentage, but all 3 cited *derived* figures
  (sums/deltas) rather than raw table cells, failing this project's strict
  citation-grounding check in all 3 cases. A follow-up 2 scripted responses
  via `claude -p` (the sanctioned no-API-key path) reproduced the exact
  same pattern — 5 of 5 real Claude generations so far are a citation
  Contract violation. Gemini's 3 manual responses all cited raw table
  cells (3 of 3 passed citation grounding); 2 of 3 were fully Correct, and the
  third (the one small-base table) omitted a caveat about the small base.
  (Corrected 2026-12-17: an earlier version of this README said "2 of 3"
  passed citation grounding; `reports/pilot_findings.json` shows 3 of 3.) See `reports/pilot_findings.json` for the exact
  labeled results and `reports/VERIFIED-VS-INFERRED.md` for which part of
  that is a script output versus a human judgment call.
- **A plausibility audit caught 3 real holes before they produced a bad
  label** (2026-12-17, `scripts/plausibility_audit.py`): a boolean `true`
  was accepted as a percentage, and a response with a **missing** human
  label was scored "Correct" instead of being rejected, on both the driver
  check and the small-base check. All 3 fixed; `tests/test_checks.py` fails
  on the old code (4 failures: the 3 targeted tests plus the audit run) and
  passes on the fixed code. No existing
  label changed. It also recomputed all 18 answer keys from raw rows: all
  match.
- **Every cited figure traces to the source table.** `scripts/classify_citations.py`
  checks every cited figure in the 8 recorded responses: of Claude's 34 cited
  figures, 12 are table cells and 22 are values derived from the table (column
  totals, the total change, or one row's change, within 0.02 for rounding);
  0 are not derivable. Gemini cited 6 figures, all table cells. So all 34
  figures Claude cited trace to the source table within that tolerance, and
  Claude's 0/5 reflects this project's strict "cite only table cells" rule
  rather than untraceable numbers.
- **One label corrected, not just counts checked.** The 2 scripted Claude
  runs were first labeled as Sonnet 5.5, but `claude -p` was called
  without `--model`, so no record shows which model answered (the login
  screen showed Opus 5.5 as the default). Relabeled
  `claude-code-default-unpinned`; the "5 of 5" figure counts Claude
  *responses* across two access paths, not one model.
- **What hasn't been validated yet, said plainly**: only 8 of a planned 36
  generations have run; the blinded, 7-day-gap re-labeling pass that would
  produce a real Cohen's kappa hasn't happened; and the Gemini side still
  has no scripted calling path (it is recorded as run by hand in Google AI
  Studio's Playground, per `FRICTIONAL.md`'s Nov 23 entry; I have not yet
  re-confirmed those runs' execution details — see `reports/ATTESTATION.md`).

## Why these decisions

- **Direct recomputation over an LLM-as-judge.** InsightBench and InsightEval
  (the closest prior work) both score generated insights by having another
  LLM judge semantic similarity to a ground-truth sentence. This project
  checks 3 of 5 error categories by recomputing directly from the table's
  own rows instead, and measures its own human reliability on the 2
  categories that do require judgment — the thing that's verifiable by
  someone who isn't an AI at all.
- **Gemini instead of GPT-6.1 Terra**, and **manual Gemini calls instead of
  a scripted API path**, both logged with the real evidence behind them in
  `FRICTIONAL.md` — a funding/account constraint, not a methodology
  preference.
- **`claude -p` instead of a direct Anthropic API key**, per the course's
  no-API-key rule — `scripts/run_claude_pilot.py` actively refuses to run
  if it detects `ANTHROPIC_API_KEY` in the environment, rather than silently
  allowing a key to work if one happened to be set.
- **Real data over synthetic, even though it weakens one check.** Switching
  to the real Superstore dataset (per TA guidance) left only 1 of 18 tables
  with a naturally occurring small-base effect, instead of the 6 that had
  been deliberately planted in the earlier synthetic version — too few for
  a real Cohen's kappa on that one check. Reported as a single case
  observation instead of inflating the sample artificially; see
  `FRICTIONAL.md`'s Nov 23 entry.

## AI use disclosure

Claude (via claude.ai and Claude Code) assisted extensively with the implementation, code and documentation under my direction. I reviewed the research methodology, made or confirmed the documented human judgment labels, and reviewed the available execution results. The division of human and AI contributions is documented in `FRICTIONAL.md`. My verification status and any limitations are documented in `reports/ATTESTATION.md`.

## License

MIT — see `LICENSE`. The Superstore data is Tableau's public sample dataset
and keeps its own terms.

## Links

- Repository: https://github.com/meghana-thota01/info7375-fall2026
- Branch: `contrib/meghana-t-ai-insight-benchmark`
- PR: https://github.com/meghana-thota01/info7375-fall2026/pull/1
- Final commit: the hash given in the Canvas submission (a commit cannot contain its own hash)
- Portfolio piece: [PORTFOLIO.md](PORTFOLIO.md) (public; this is the maintained version)
- Explainer video (4:14, unlisted): https://youtu.be/JtoARMdRXJM
