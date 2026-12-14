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
`"emailAddress": "thota.meg@northeastern.edu"` — the right account, just a
stale session.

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
