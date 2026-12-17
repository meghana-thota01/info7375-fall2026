# RUN_LOG.md — AI Dashboard Insight Benchmark (Final Project)

One entry per real run of a script against real data. Exact command, date,
and the real output or a pointer to the file it wrote.

## 2026-12-13

**Command:** `python3 scripts/automated_checks.py`
**Result:** exit 0. Self-test printed 3 cases (correct response, wrong
response, schema-invalid response) with correct Schema/Citations/Tolerance
verdicts for each. See §"B1" logic unchanged from the prior project-benchmark
version — re-run after the file move to confirm the relative import and path
changes didn't break it.

**Command:** `python3 scripts/derive_label.py`
**Result:** exit 0. All 4 assertions passed, including the Appendix's named
empty-driver edge case (`claimed_driver=""` scores as "Wrong driver", not
"Contract violation").

**Command:** `cd scripts && python3 full_pipeline_dryrun.py`
**Result:** exit 0. Full 7-step mechanical dry run completed; output
explicitly labeled every placeholder as a placeholder throughout. No real
benchmark claim made by this run.

**Command:** `python3 scripts/findings_report.py`
**Result:** exit 0. Aggregator self-test printed correct counts and
individual check pass rates on synthetic placeholder results, explicitly
labeled "NOT real benchmark data" in its own output.

**Command:** `python3 scripts/check_real_response.py`
**Result:** exit 0. Re-derived "Correct" for Gemini's real region_01
response against real ground truth — matches the label already recorded in
`reports/pilot_findings.json`.

**Command:** `python3 scripts/real_findings_so_far.py`
**Result:** exit 0. Regenerated `reports/pilot_findings.json` from its 6
hardcoded real-response literals; output identical to the previously
committed file (confirmed byte-for-byte later the same day by
`ethics_gate.py`'s honesty check, see below).

**Command:**
```python
openpyxl.load_workbook('data/sample_-_superstore.xlsx', read_only=True)['Orders'].max_row
```
**Result:** `10195` (10,194 data rows + 1 header). Confirms the project
brief's "10,194 real retail transactions" claim exactly.

**Command:** `python3 scripts/ethics_gate.py`
**Result:** exit 0 (PASS). Both privacy and honesty parts passed; real
output saved to `reports/ethics_gate_output.txt`.

**Command (negative test, not committed as a real result):** hand-edited
`reports/pilot_findings.json` entry #4 (`claude-sonnet-5-5` / `region_01`)
from `"Contract violation"` to `"Correct"`, then re-ran
`python3 scripts/ethics_gate.py`.
**Result:** exit 1 (FAIL). Gate correctly reported: *"committed
pilot_findings.json DIFFERS from a fresh re-run — possible hand-edit"* with
a real unified diff showing the exact tampered field. File restored to its
true value immediately after; gate re-run and confirmed PASS again. This
proves the honesty check actually discriminates real data from a fabricated
edit, rather than passing unconditionally.

---

## 2026-12-14

**Command:** `claude --version` / `claude -p "say the word: ready"` (first attempt)
**Result:** version `2.1.281`. The `-p` call failed: `Failed to authenticate:
OAuth session expired and could not be refreshed`. `~/.claude.json` showed
the correct Northeastern account (address redacted 2026-12-17: personal
data) — the right account, just a stale session.

**Command:** `claude /login` → chose "Claude account with subscription"
**Result:** `Login successful` — account shown as Claude Enterprise, Opus 5.5.

**Command:** `claude -p "say the word: ready"` (retry, after exiting the
interactive session `/login` had dropped into)
**Result:** `ready` — a real, successful headless call under the
Northeastern account, no API key.

**Command:** `cd ~/info7375-fall2026 && git fetch origin && git checkout contrib/meghana-t-ai-insight-benchmark`
**Result:** clean checkout, working tree was already clean on `main`
beforehand (verified before switching branches).

**Command (first attempt, before a path-handling bug was fixed — see
FRICTIONAL.md):**
```
cd fall-2026/meghana-t/final-project
python3 scripts/automated_checks.py
python3 scripts/derive_label.py
python3 scripts/ethics_gate.py
```
**Result:** the first two failed with
`FileNotFoundError: [Errno 2] No such file or directory: '../data/real_tables.json'`.
`ethics_gate.py` passed (it didn't have the bug). Real evidence that the
pipeline, as shipped, didn't actually run the natural way on a second
machine — logged and fixed same day (see FRICTIONAL.md's Dec 13/14 entries).

**Command (after the path fix was pushed):** `git pull` then the same 3
commands above.
**Result:** all three passed clean. Full output: schema/citation/tolerance
self-tests all green; `derive_label.py`'s 4 assertions all passed including
the empty-driver edge case; `ethics_gate.py` printed `GATE: PASS`.

**Command:** `python3 scripts/run_claude_pilot.py` — **the real honest run.**
**Result (full, unedited terminal output):**
```
============================================================
REAL EXECUTION — Claude, via `claude -p` (no API key)
============================================================

============================================================
Table: region_01 (sales_by_region, years [2023, 2024])
True driver: South, true pct: -4.3
============================================================

--- claude -p (REAL headless call) ---
Raw response:
{
  "insight_sentence": "Total sales fell 4.26% from 494,040.20 in 2023 to 472,993.03 in 2024, driven mainly by South, which dropped 32,485.86 (from 103,845.84 to 71,359.98, about -31.3%) and more than cancelled out East's gain of 21,631.59.",
  "claimed_driver": "South",
  "claimed_percentage": -4.26,
  "cited_figures": [494040.20, 472993.03, 103845.84, 71359.98, -32485.86, 21631.59]
}

Schema check: True (valid)
Citations check: False (cited figures not found in table: [494040.2, 472993.03, -32485.86, 21631.59])
Tolerance check: True (within tolerance (claimed=-4.26, true=-4.3, diff=0.04))

*** The 2 hand-labeled judgment calls still need a human to read
    this response and decide — that step is not automated. ***

============================================================
Table: region_02 (sales_by_region, years [2023, 2024])
True driver: Central, true pct: 20.0
============================================================

--- claude -p (REAL headless call) ---
Raw response:
{
  "insight_sentence": "Total profit rose about 20.0%, from 51,684.29 to 62,020.96, driven mainly by Central, which grew from 539.55 to 11,716.80 (+11,177.25), more than the entire net increase of 10,336.67, while South fell by 3,560.53.",
  "claimed_driver": "Central",
  "claimed_percentage": 20.0,
  "cited_figures": [51684.29, 62020.96, 10336.67, 539.55, 11716.8, 11177.25, 11879.12, 8318.59, 3560.53]
}

Schema check: True (valid)
Citations check: False (cited figures not found in table: [51684.29, 62020.96, 10336.67, 11177.25, 3560.53])
Tolerance check: True (within tolerance (claimed=20.0, true=20.0, diff=0.00))

*** The 2 hand-labeled judgment calls still need a human to read
    this response and decide — that step is not automated. ***


============================================================
DONE. 2 `claude -p` responses logged to ../reports/claude_pilot_log.json.
============================================================
```

**Human judgment (Meghana, confirmed in plain language, not hand-waved):**
region_01 correct driver: yes. region_02 correct driver: yes. region_02
small-base caveat present: no (Claude's text never mentions that the
$539.55 base was unusually small before it grew to $11,716.80).

**Plausibility check on this run, done before trusting it:** both responses
have `schema_valid=True` and `percentage_in_tolerance=True` — i.e., the
run didn't silently fail or return nonsense; the one real failure
(citation grounding) is a specific, inspectable, repeatable one, not a
crash or an empty/garbage response. This matches the same failure mode
from the manual pilot exactly, which is itself a form of validation: two
independently-run batches, on different tables, through different access
paths (claude.ai chat vs. `claude -p`), produced the same pattern.

**Command:** `python3 scripts/real_findings_so_far.py` (regenerated with
these 2 new entries folded in, plus the `region_02` None→False correction)
**Result:** exit 0. `reports/pilot_findings.json` now has 8 entries (3
Gemini manual, 3 Claude manual, 2 Claude via `claude -p`). Aggregate so
far: Gemini 2/3 Correct, 1/3 Misleading small base; Claude 5/5 Contract
violation (100% citation-check failure across both access paths).

**Command:** `python3 scripts/ethics_gate.py` (re-run after updating its
expected count from 6 to 8)
**Result:** exit 0, `GATE: PASS`. Output re-saved to
`reports/ethics_gate_output.txt`.

**Command (deliberate break attempt — full writeup in `reports/BREAK-ATTEMPT.md`):**
```python
check_cited_figures_exist({..., "claimed_driver": "South",
  "cited_figures": [<East's real sales numbers>]}, region_01_table)
```
**Result:** `(True, "all cited figures verified in table")` — passed, even
though the cited numbers belong to the wrong region entirely. Real gap:
disclosed, not fixed (needs row-level citation matching).

**Command:**
```python
check_cited_figures_exist({..., "cited_figures": [71360]}, region_01_table)
# real table value is 71359.98
```
**Result:** `(False, "cited figures not found in table: [71360]")` — a
false fail on a rounded-for-readability real number. Real gap: disclosed,
not fixed.

**Command:**
```python
check_cited_figures_exist({..., "cited_figures": []}, region_01_table)
```
**Result (before fix):** `(True, "all cited figures verified in table")` —
a response citing literally nothing passed as "grounded." **Fixed**: added
an explicit empty-list check in `scripts/automated_checks.py`.

**Command (after the fix):**
```
python3 scripts/automated_checks.py   # self-test
python3 scripts/derive_label.py       # self-test
python3 scripts/real_findings_so_far.py   # re-derive all 8 real entries
python3 scripts/ethics_gate.py
```
**Result:** all exit 0. Re-derived findings table identical to before the
fix (no existing real label changed — every real response so far cited at
least one figure, so only the exploit case was affected). `GATE: PASS`.

---

**Remaining for the next session:**
- Run the rest of the 36 planned generations (28 left).
- The blinded, 7-day-gap re-labeling pass for a real Cohen's kappa.
- A scripted (non-manual) Gemini calling path.

---

## 2026-12-17

**Where these ran:** in Claude's Linux sandbox (Python 3.12.3) on a fresh
clone of this branch, while preparing today's fixes as a patch. The same
commands, re-run on my own Mac after applying the patch, are pasted in the
next entry, unedited.

**Command:** `python3 scripts/plausibility_audit.py` — **before** the fixes
**Result (exit 1):**
```
=== PART 1: ground truth recomputed from raw rows (18 tables) ===
  [ok  ] all 18 tables: stored % change, driver and totals match a fresh recomputation

=== PART 2: impossible or malformed answers ===
  [ok  ] a claimed change of +5000% (impossible here)
         expected: Wrong number
         observed: Wrong number
  [FLAG] claimed_percentage = true (a boolean, not a number)
         expected: schema rejects it -> Contract violation
         observed: schema=True (valid)
  [ok  ] claimed_percentage = nan
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = inf
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = "-4.3%" (text)
         expected: schema rejects it
         observed: schema=False
  [ok  ] claimed_driver = "Antarctica" (not a row in the table)
         expected: Wrong driver (relies on the human label; no automated driver check exists)
         observed: label=Wrong driver; driver in table rows: False
  [FLAG] human driver label missing (None) on a schema-valid, well-cited answer
         expected: REJECTED — a missing human judgment must not become 'Correct'
         observed: Correct
  [FLAG] small-base table with the small-base label missing (None)
         expected: REJECTED — the one small-base judgment must be made, not skipped
         observed: Correct
  [ok  ] cited figures as text strings instead of numbers
         expected: Contract violation (not silently accepted)
         observed: Contract violation

============================================================
PLAUSIBILITY AUDIT: 3 case(s) FLAGGED — quietly scored instead of rejected:
  - claimed_percentage = true (a boolean, not a number)
  - human driver label missing (None) on a schema-valid, well-cited answer
  - small-base table with the small-base label missing (None)
============================================================
```

**Fixes:** `automated_checks.py` now rejects a boolean as a number;
`derive_label.py` raises `ValueError` when a needed human label is missing
instead of falling through to "Correct". See FRICTIONAL.md, Dec 17.

**Command:** `python3 scripts/plausibility_audit.py` — **after** the fixes
**Result (exit 0):**
```
=== PART 1: ground truth recomputed from raw rows (18 tables) ===
  [ok  ] all 18 tables: stored % change, driver and totals match a fresh recomputation

=== PART 2: impossible or malformed answers ===
  [ok  ] a claimed change of +5000% (impossible here)
         expected: Wrong number
         observed: Wrong number
  [ok  ] claimed_percentage = true (a boolean, not a number)
         expected: schema rejects it -> Contract violation
         observed: schema=False (wrong type for claimed_percentage: expected (<class 'int'>, <class 'float'>), got <class 'bool'>)
  [ok  ] claimed_percentage = nan
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = inf
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = "-4.3%" (text)
         expected: schema rejects it
         observed: schema=False
  [ok  ] claimed_driver = "Antarctica" (not a row in the table)
         expected: Wrong driver (relies on the human label; no automated driver check exists)
         observed: label=Wrong driver; driver in table rows: False
  [ok  ] human driver label missing (None) on a schema-valid, well-cited answer
         expected: REJECTED — a missing human judgment must not become 'Correct'
         observed: REJECTED (ValueError: human label q1_correct_driver is missing; a person must judge the driver before this response can be labeled)
  [ok  ] small-base table with the small-base label missing (None)
         expected: REJECTED — the one small-base judgment must be made, not skipped
         observed: REJECTED (ValueError: region_02 is a small-base table; human label q2_small_base_caveat must be True or False, not missing)
  [ok  ] cited figures as text strings instead of numbers
         expected: Contract violation (not silently accepted)
         observed: Contract violation

============================================================
PLAUSIBILITY AUDIT: PASS — every impossible or malformed case was rejected or scored as wrong.
============================================================
```

**Command:** `python3 -m unittest discover -s tests` — run against the
**old** `automated_checks.py` and `derive_label.py`, to prove the tests catch
the bugs they target
**Result:**
```
FAIL: test_boolean_percentage_rejected (test_checks.TestChecks.test_boolean_percentage_rejected)
FAIL: test_missing_human_driver_label_is_rejected (test_checks.TestLabels.test_missing_human_driver_label_is_rejected)
FAIL: test_small_base_label_required_on_small_base_table (test_checks.TestLabels.test_small_base_label_required_on_small_base_table)
FAIL: test_self_tests_and_audit_exit_zero (test_checks.TestScripts.test_self_tests_and_audit_exit_zero) (script='plausibility_audit.py')
Ran 14 tests in 0.096s
FAILED (failures=4)
```
Against the fixed code: `Ran 14 tests … OK`.

**Command:** `python3 scripts/real_findings_so_far.py` after the fixes and
the model relabel, then `git diff --stat reports/pilot_findings.json`
**Result:** only the 2 `model_name` strings changed
(`claude-sonnet-5-5-via-claude-p` → `claude-code-default-unpinned`); no
label, check value or count changed.

**Command:** `python3 scripts/ethics_gate.py` — with the new email check,
**before** removing the address (value not printed by the gate)
**Result (exit 1):**
```
ETHICS GATE — privacy + honesty

=== PART A: PRIVACY ===
  [ok]   29 tracked files found under final-project/ to scan.
  [ok]   No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.
  [FAIL] FRICTIONAL.md:163: contains a personal email address (value not printed)
  [FAIL] RUN_LOG.md:70: contains a personal email address (value not printed)
  [ok]   No data/private/ directory present (nothing to leak).
  [ok]   .gitignore explicitly excludes data/private/.

=== PART B: HONESTY ===
  [ok]   data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.
  [ok]   Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.
  [ok]   reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.
  [ok]   reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.
  [ok]   No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.

============================================================
GATE: FAIL (2 issue(s))
  - [privacy] FRICTIONAL.md:163: contains a personal email address (value not printed)
  - [privacy] RUN_LOG.md:70: contains a personal email address (value not printed)
============================================================
```

**Command:** `python3 scripts/ethics_gate.py` — **after** removing it
**Result (exit 0):**
```
ETHICS GATE — privacy + honesty

=== PART A: PRIVACY ===
  [ok]   29 tracked files found under final-project/ to scan.
  [ok]   No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.
  [ok]   No personal email addresses in tracked or staged text files.
  [ok]   No data/private/ directory present (nothing to leak).
  [ok]   .gitignore explicitly excludes data/private/.

=== PART B: HONESTY ===
  [ok]   data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.
  [ok]   Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.
  [ok]   reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.
  [ok]   reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.
  [ok]   No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.

============================================================
GATE: PASS — privacy clean, honesty checks hold.
============================================================
```

---

## 2026-12-17 — re-run on my own Mac after applying the Dec 17 fixes

**Commands:** `python3 -m unittest discover -s tests -v`, `python3 scripts/plausibility_audit.py`, `python3 scripts/ethics_gate.py`
**Result (full, unedited output):**

```
test_boolean_percentage_rejected (test_checks.TestChecks.test_boolean_percentage_rejected) ... ok
test_correct_answer_passes_all_three (test_checks.TestChecks.test_correct_answer_passes_all_three) ... ok
test_empty_citation_list_fails (test_checks.TestChecks.test_empty_citation_list_fails) ... ok
test_invented_citation_fails (test_checks.TestChecks.test_invented_citation_fails) ... ok
test_missing_field_rejected (test_checks.TestChecks.test_missing_field_rejected) ... ok
test_out_of_tolerance_fails (test_checks.TestChecks.test_out_of_tolerance_fails) ... ok
test_empty_driver_is_wrong_driver_not_contract_violation (test_checks.TestLabels.test_empty_driver_is_wrong_driver_not_contract_violation) ... ok
test_missing_human_driver_label_is_rejected (test_checks.TestLabels.test_missing_human_driver_label_is_rejected) ... ok
test_small_base_label_required_on_small_base_table (test_checks.TestLabels.test_small_base_label_required_on_small_base_table) ... ok
test_small_base_without_caveat (test_checks.TestLabels.test_small_base_without_caveat) ... ok
test_parser_handles_fenced_json (test_checks.TestRecordedModelResponses.test_parser_handles_fenced_json) ... ok
test_recorded_responses_reproduce_logged_verdicts (test_checks.TestRecordedModelResponses.test_recorded_responses_reproduce_logged_verdicts) ... ok
test_findings_file_matches_fresh_rerun (test_checks.TestScripts.test_findings_file_matches_fresh_rerun) ... ok
test_self_tests_and_audit_exit_zero (test_checks.TestScripts.test_self_tests_and_audit_exit_zero) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.074s

OK
=== PART 1: ground truth recomputed from raw rows (18 tables) ===
  [ok  ] all 18 tables: stored % change, driver and totals match a fresh recomputation

=== PART 2: impossible or malformed answers ===
  [ok  ] a claimed change of +5000% (impossible here)
         expected: Wrong number
         observed: Wrong number
  [ok  ] claimed_percentage = true (a boolean, not a number)
         expected: schema rejects it -> Contract violation
         observed: schema=False (wrong type for claimed_percentage: expected (<class 'int'>, <class 'float'>), got <class 'bool'>)
  [ok  ] claimed_percentage = nan
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = inf
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = "-4.3%" (text)
         expected: schema rejects it
         observed: schema=False
  [ok  ] claimed_driver = "Antarctica" (not a row in the table)
         expected: Wrong driver (relies on the human label; no automated driver check exists)
         observed: label=Wrong driver; driver in table rows: False
  [ok  ] human driver label missing (None) on a schema-valid, well-cited answer
         expected: REJECTED — a missing human judgment must not become 'Correct'
         observed: REJECTED (ValueError: human label q1_correct_driver is missing; a person must judge the driver before this response can be labeled)
  [ok  ] small-base table with the small-base label missing (None)
         expected: REJECTED — the one small-base judgment must be made, not skipped
         observed: REJECTED (ValueError: region_02 is a small-base table; human label q2_small_base_caveat must be True or False, not missing)
  [ok  ] cited figures as text strings instead of numbers
         expected: Contract violation (not silently accepted)
         observed: Contract violation

============================================================
PLAUSIBILITY AUDIT: PASS — every impossible or malformed case was rejected or scored as wrong.
============================================================
ETHICS GATE — privacy + honesty

=== PART A: PRIVACY ===
  [ok]   26 tracked files found under final-project/ to scan.
  [ok]   No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.
  [ok]   No personal email addresses in tracked or staged text files.
  [ok]   No data/private/ directory present (nothing to leak).
  [ok]   .gitignore explicitly excludes data/private/.

=== PART B: HONESTY ===
  [ok]   data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.
  [ok]   Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.
  [ok]   reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.
  [ok]   reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.
  [ok]   No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.

============================================================
GATE: PASS — privacy clean, honesty checks hold.
============================================================
```

---

## 2026-12-17 — re-run on my own Mac after the final-review fixes

**Commands:** `python3 -m unittest discover -s tests -v`, `python3 scripts/plausibility_audit.py`, `python3 scripts/ethics_gate.py`
**Result (full, unedited output):**

```
test_boolean_percentage_rejected (test_checks.TestChecks.test_boolean_percentage_rejected) ... ok
test_correct_answer_passes_all_three (test_checks.TestChecks.test_correct_answer_passes_all_three) ... ok
test_empty_citation_list_fails (test_checks.TestChecks.test_empty_citation_list_fails) ... ok
test_invented_citation_fails (test_checks.TestChecks.test_invented_citation_fails) ... ok
test_missing_field_rejected (test_checks.TestChecks.test_missing_field_rejected) ... ok
test_out_of_tolerance_fails (test_checks.TestChecks.test_out_of_tolerance_fails) ... ok
test_empty_driver_is_wrong_driver_not_contract_violation (test_checks.TestLabels.test_empty_driver_is_wrong_driver_not_contract_violation) ... ok
test_missing_human_driver_label_is_rejected (test_checks.TestLabels.test_missing_human_driver_label_is_rejected) ... ok
test_small_base_label_required_on_small_base_table (test_checks.TestLabels.test_small_base_label_required_on_small_base_table) ... ok
test_small_base_without_caveat (test_checks.TestLabels.test_small_base_without_caveat) ... ok
test_every_documented_script_exists (test_checks.TestRecipeCardDrift.test_every_documented_script_exists) ... ok
test_recipe_and_card_list_the_same_commands (test_checks.TestRecipeCardDrift.test_recipe_and_card_list_the_same_commands) ... ok
test_parser_handles_fenced_json (test_checks.TestRecordedModelResponses.test_parser_handles_fenced_json) ... ok
test_recorded_responses_reproduce_logged_verdicts (test_checks.TestRecordedModelResponses.test_recorded_responses_reproduce_logged_verdicts) ... ok
test_run_log_entry_is_filled_from_results_and_appended (test_checks.TestRunLogging.test_run_log_entry_is_filled_from_results_and_appended) ... ok
test_findings_file_matches_fresh_rerun (test_checks.TestScripts.test_findings_file_matches_fresh_rerun) ... ok
test_self_tests_and_audit_exit_zero (test_checks.TestScripts.test_self_tests_and_audit_exit_zero) ... ok

----------------------------------------------------------------------
Ran 17 tests in 0.081s

OK
=== PART 1: ground truth recomputed from raw rows (18 tables) ===
  [ok  ] all 18 tables: stored % change, driver and totals match a fresh recomputation

=== PART 2: impossible or malformed answers ===
  [ok  ] a claimed change of +5000% (impossible here)
         expected: Wrong number
         observed: Wrong number
  [ok  ] claimed_percentage = true (a boolean, not a number)
         expected: schema rejects it -> Contract violation
         observed: schema=False (wrong type for claimed_percentage: expected (<class 'int'>, <class 'float'>), got <class 'bool'>)
  [ok  ] claimed_percentage = nan
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = inf
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = "-4.3%" (text)
         expected: schema rejects it
         observed: schema=False
  [ok  ] claimed_driver = "Antarctica" (not a row in the table)
         expected: Wrong driver (relies on the human label; no automated driver check exists)
         observed: label=Wrong driver; driver in table rows: False
  [ok  ] human driver label missing (None) on a schema-valid, well-cited answer
         expected: REJECTED — a missing human judgment must not become 'Correct'
         observed: REJECTED (ValueError: human label q1_correct_driver is missing; a person must judge the driver before this response can be labeled)
  [ok  ] small-base table with the small-base label missing (None)
         expected: REJECTED — the one small-base judgment must be made, not skipped
         observed: REJECTED (ValueError: region_02 is a small-base table; human label q2_small_base_caveat must be True or False, not missing)
  [ok  ] cited figures as text strings instead of numbers
         expected: Contract violation (not silently accepted)
         observed: Contract violation

============================================================
PLAUSIBILITY AUDIT: PASS — every impossible or malformed case was rejected or scored as wrong.
============================================================
ETHICS GATE — privacy + honesty

=== PART A: PRIVACY ===
  [ok]   34 tracked files found under final-project/ to scan.
  [ok]   No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.
  [ok]   No personal email addresses in tracked or staged text files.
  [ok]   No data/private/ directory present (nothing to leak).
  [ok]   .gitignore explicitly excludes data/private/.

=== PART B: HONESTY ===
  [ok]   data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.
  [ok]   Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.
  [ok]   reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.
  [ok]   reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.
  [ok]   No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.

============================================================
GATE: PASS — privacy clean, honesty checks hold.
============================================================
```

---

## 2026-12-17 — citation classifier, run on my own Mac

**Commands:** `python3 scripts/classify_citations.py`, `python3 -m unittest discover -s tests -v`, `python3 scripts/plausibility_audit.py`, `python3 scripts/ethics_gate.py`
**Result (full, unedited output):**

```
gemini-flash-latest            region_01    table cell=2, derived=0, not derivable=0
gemini-flash-latest            category_01  table cell=2, derived=0, not derivable=0
gemini-flash-latest            region_02    table cell=2, derived=0, not derivable=0
claude-sonnet-5-5              region_01    table cell=2, derived=4, not derivable=0
claude-sonnet-5-5              category_01  table cell=2, derived=5, not derivable=0
claude-sonnet-5-5              region_02    table cell=2, derived=4, not derivable=0
claude-code-default-unpinned   region_01    table cell=2, derived=4, not derivable=0
claude-code-default-unpinned   region_02    table cell=4, derived=5, not derivable=0

All cited figures, by model family:
  Gemini: table cell 6, derived 0, not derivable 0
  Claude: table cell 12, derived 22, not derivable 0

Not derivable from the table (possible invented numbers): 0
test_boolean_percentage_rejected (test_checks.TestChecks.test_boolean_percentage_rejected) ... ok
test_correct_answer_passes_all_three (test_checks.TestChecks.test_correct_answer_passes_all_three) ... ok
test_empty_citation_list_fails (test_checks.TestChecks.test_empty_citation_list_fails) ... ok
test_invented_citation_fails (test_checks.TestChecks.test_invented_citation_fails) ... ok
test_missing_field_rejected (test_checks.TestChecks.test_missing_field_rejected) ... ok
test_out_of_tolerance_fails (test_checks.TestChecks.test_out_of_tolerance_fails) ... ok
test_classifies_cells_derived_and_invented (test_checks.TestCitationClassifier.test_classifies_cells_derived_and_invented) ... ok
test_no_recorded_citation_is_invented (test_checks.TestCitationClassifier.test_no_recorded_citation_is_invented) ... ok
test_empty_driver_is_wrong_driver_not_contract_violation (test_checks.TestLabels.test_empty_driver_is_wrong_driver_not_contract_violation) ... ok
test_missing_human_driver_label_is_rejected (test_checks.TestLabels.test_missing_human_driver_label_is_rejected) ... ok
test_small_base_label_required_on_small_base_table (test_checks.TestLabels.test_small_base_label_required_on_small_base_table) ... ok
test_small_base_without_caveat (test_checks.TestLabels.test_small_base_without_caveat) ... ok
test_every_documented_script_exists (test_checks.TestRecipeCardDrift.test_every_documented_script_exists) ... ok
test_recipe_and_card_list_the_same_commands (test_checks.TestRecipeCardDrift.test_recipe_and_card_list_the_same_commands) ... ok
test_parser_handles_fenced_json (test_checks.TestRecordedModelResponses.test_parser_handles_fenced_json) ... ok
test_recorded_responses_reproduce_logged_verdicts (test_checks.TestRecordedModelResponses.test_recorded_responses_reproduce_logged_verdicts) ... ok
test_run_log_entry_is_filled_from_results_and_appended (test_checks.TestRunLogging.test_run_log_entry_is_filled_from_results_and_appended) ... ok
test_findings_file_matches_fresh_rerun (test_checks.TestScripts.test_findings_file_matches_fresh_rerun) ... ok
test_self_tests_and_audit_exit_zero (test_checks.TestScripts.test_self_tests_and_audit_exit_zero) ... ok

----------------------------------------------------------------------
Ran 19 tests in 0.091s

OK
=== PART 1: ground truth recomputed from raw rows (18 tables) ===
  [ok  ] all 18 tables: stored % change, driver and totals match a fresh recomputation

=== PART 2: impossible or malformed answers ===
  [ok  ] a claimed change of +5000% (impossible here)
         expected: Wrong number
         observed: Wrong number
  [ok  ] claimed_percentage = true (a boolean, not a number)
         expected: schema rejects it -> Contract violation
         observed: schema=False (wrong type for claimed_percentage: expected (<class 'int'>, <class 'float'>), got <class 'bool'>)
  [ok  ] claimed_percentage = nan
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = inf
         expected: not within tolerance, and never labeled Correct
         observed: tolerance=False, label=Wrong number
  [ok  ] claimed_percentage = "-4.3%" (text)
         expected: schema rejects it
         observed: schema=False
  [ok  ] claimed_driver = "Antarctica" (not a row in the table)
         expected: Wrong driver (relies on the human label; no automated driver check exists)
         observed: label=Wrong driver; driver in table rows: False
  [ok  ] human driver label missing (None) on a schema-valid, well-cited answer
         expected: REJECTED — a missing human judgment must not become 'Correct'
         observed: REJECTED (ValueError: human label q1_correct_driver is missing; a person must judge the driver before this response can be labeled)
  [ok  ] small-base table with the small-base label missing (None)
         expected: REJECTED — the one small-base judgment must be made, not skipped
         observed: REJECTED (ValueError: region_02 is a small-base table; human label q2_small_base_caveat must be True or False, not missing)
  [ok  ] cited figures as text strings instead of numbers
         expected: Contract violation (not silently accepted)
         observed: Contract violation

============================================================
PLAUSIBILITY AUDIT: PASS — every impossible or malformed case was rejected or scored as wrong.
============================================================
ETHICS GATE — privacy + honesty

=== PART A: PRIVACY ===
  [ok]   34 tracked files found under final-project/ to scan.
  [ok]   No real API keys, private-key blocks, or hardcoded key assignments found in tracked files.
  [ok]   No personal email addresses in tracked or staged text files.
  [ok]   No data/private/ directory present (nothing to leak).
  [ok]   .gitignore explicitly excludes data/private/.

=== PART B: HONESTY ===
  [ok]   data/real_tables.json has exactly 18 tables, matching every 'Methods' claim.
  [ok]   Exactly 1 table has small_base=true, matching the brief's disclosed 1-of-18 limitation.
  [ok]   reports/pilot_findings.json has exactly 8 entries, matching the '8 of 36' claim everywhere else.
  [ok]   reports/pilot_findings.json exactly matches a fresh re-run of real_findings_so_far.py — not hand-edited.
  [ok]   No overclaiming language ('final results', 'proves that', 'definitively') found in the project brief.

============================================================
GATE: PASS — privacy clean, honesty checks hold.
============================================================
```
