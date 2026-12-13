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

**Still to log** (needs a machine logged into Claude Code with the
Northeastern account — not available in this session):
- A real `claude -p` call via `scripts/run_claude_pilot.py`, with its real
  terminal output pasted here.
- The deliberate break attempt and plausibility audit (Step 4 of the
  assignment).
- The metric readout and "what the machine could not know" account.
