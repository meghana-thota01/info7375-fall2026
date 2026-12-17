# Metric readout (final-project Step 4)

Real counts, re-derivable by running `scripts/real_findings_so_far.py` —
not hand-typed, not rounded up. **8 of 36 planned generations**, as of
2026-12-14 (model labels corrected 2026-12-17; no counts changed).

## Per-model label counts (precedence-ordered — one label per response)

| Model | Contract violation | Wrong driver | Wrong number | Misleading small base | Correct | Total |
|---|---|---|---|---|---|---|
| `gemini-flash-latest` | 0 | 0 | 0 | 1 | 2 | 3 |
| `claude-sonnet-5-5` (manual, via claude.ai) | 3 | 0 | 0 | 0 | 0 | 3 |
| `claude-code-default-unpinned` (scripted `claude -p`, model not recorded) | 2 | 0 | 0 | 0 | 0 | 2 |
| **All Claude responses, both access paths** | **5** | 0 | 0 | 0 | 0 | **5** |

The two Claude rows may be **different Claude models** (see
`VERIFIED-VS-INFERRED.md`: the scripted runs did not record a model). The
combined row counts Claude responses; it is not a claim about one model.

## Per-check pass rate (not precedence-ordered — shows true prevalence per check)

| Model | schema_valid | citations_exist | percentage_in_tolerance | correct_driver |
|---|---|---|---|---|
| Gemini | 1.0 (3/3) | 1.0 (3/3) | 1.0 (3/3) | 1.0 (3/3) |
| All Claude responses (both paths) | 1.0 (5/5) | **0.0 (0/5)** | 1.0 (5/5) | 1.0 (5/5) |

## Reading this honestly

- **"Claude fails 100% of the time" is the wrong takeaway.** Claude named
  the correct driver and the correct percentage in all 5 of 5 real
  generations — it failed only the strict citation-grounding check, every
  time, for the same reason: citing a derived figure (a sum or delta)
  instead of only raw table cells. `reports/BREAK-ATTEMPT.md` shows this
  check is also stricter than most people would assume "grounded" means
  (no tolerance for rounding) — so part of this 0/5 may be measuring
  Claude's writing style (rounding numbers in prose) as much as its
  reasoning.
- **n=8 is a pilot, not a result.** With 28 of 36 generations still unrun,
  and Gemini's side entirely manual (no scripted, repeatable calling path
  yet), these rates are not a claim about either model in general.
- **Coverage, not accuracy, is the number that's actually complete right
  now**: 8/36 = 22% of the planned run. No error rate, PASS rate, or
  calibration number here should be read as final until that reaches 36/36
  and the blinded re-labeling pass has run (for a real Cohen's kappa).
- **No kappa yet.** The reliability check (re-labeling after a 7-day gap)
  has not been run on any of these 8 responses. Nothing in this file should
  be read as a reliability claim.
- **What kind of citation failure (added 2026-12-17, `scripts/classify_citations.py`).**
  Of Claude's 34 cited figures across the 5 responses: 12 table cells, 22
  derived from the table (totals or changes, within 0.02), 0 not derivable.
  Gemini: 6 table cells. Every cited figure traces to the table within ±0.02;
  the failures are violations of the strict cite-only-table-cells contract.
