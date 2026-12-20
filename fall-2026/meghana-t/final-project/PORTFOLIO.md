# AI Dashboard Insight Benchmark

Updated Dec 17, 2026 · Meghana Thota

## The problem

Business tools now write dashboard insights in plain English — Power BI Copilot, Tableau Pulse — and a reader has no quick way to tell whether a specific sentence is actually grounded in the numbers behind it, or just fluent. I found no published error rate from Microsoft or Tableau for these features, and the closest academic benchmark (InsightBench) scores insights by having another LLM judge semantic similarity to a reference answer — AI grading AI, not a check against the data itself.

For a data analyst or product manager deciding whether to trust an AI-written insight before it goes in front of a client or an executive, that's the actual question: not "does this sound right," but "does this specific number, this specific driver, trace back to the table."

## What I built

A benchmark pipeline that sends real business tables through a fixed prompt contract to two models and checks the response three ways without using a third AI as judge:

1. **Data**: 18 real tables extracted from Tableau's public Superstore sample dataset (10,194 real retail transactions, 2023–2026), with ground truth recomputed directly from the raw rows — never planted.
2. **Prompt contract**: every table goes through the same required-JSON-schema prompt (`insight_sentence`, `claimed_driver`, `claimed_percentage`, `cited_figures`).
3. **Three automated checks**: schema validity, citation grounding (does every cited number actually appear in the table), and percentage tolerance (recomputed from the raw data, not asserted).
4. **Two human judgment calls**: is the named driver actually correct, and does the response flag it when the underlying base number is unusually small (a classic small-base percentage trap).
5. **A precedence-ordered label** per response (Contract violation → Wrong driver → Wrong number → Misleading small base → Correct), plus the individual check results so the final label never hides true prevalence.

```mermaid
flowchart LR
    A[Superstore data<br/>18 real tables] --> B[Fixed prompt contract]
    B --> C[Model answer<br/>JSON]
    C --> D[3 automated checks<br/>schema · citations · tolerance]
    C --> E[2 human judgments<br/>driver · small-base caveat]
    D --> F[Precedence-ordered label]
    E --> F
    F --> G[Findings + ethics gate]
```

Every model call runs with no API key anywhere in the code: Claude's side calls `claude -p` headlessly under a Northeastern Claude Code account; Gemini's side (no scripted path yet) is recorded as run by hand in Google AI Studio's Playground; I have not yet re-confirmed those runs' execution details.

## The measurable result

8 of a planned 36 generations have run for real, against real ground truth. Claude named the correct driver and percentage in 5 of 5 real Claude responses (across two access paths, which may be two different Claude models), but failed strict citation grounding in all 5, every time by citing a derived sum or delta instead of a raw table cell. A classifier script checked all 34 figures Claude cited: 12 are table cells, 22 are totals or changes calculated correctly from the table, and none falls outside what can be derived from the table, within a ±$0.02 rounding tolerance. So the failure reflects my strict "cite only table cells" contract rather than untraceable numbers — and a fair question for the next version is whether correctly derived values should be allowed. Gemini's 3 responses all passed citation grounding; 2 of 3 were fully correct, and the third missed the small-base caveat.

**The bug the harness now catches.** Before trusting any of this, a plausibility audit fed the checker answers no honest pipeline should accept. It found 3 holes: a boolean "true" was accepted as a percentage, and a response with a missing human label was scored "Correct" instead of being rejected, on both the driver check and the small-base check. All 3 are fixed; the offline test suite fails on the old code and passes on the fixed code. The same audit recomputed all 18 answer keys from the raw rows, and all 18 match. I also corrected a model label: the 2 scripted Claude runs had been recorded as Sonnet 5.5, but no model was pinned, so they're now labeled as Claude Code's unpinned default.

| Model | Correct driver | Correct % | Citation-grounded | Final label (most common) |
| --- | --- | --- | --- | --- |
| Gemini (manual, n=3) | 3/3 | 3/3 | 3/3 | 2 Correct, 1 Misleading small base |
| Claude (manual + `claude -p`, n=5) | 5/5 | 5/5 | 0/5 | 5 Contract violation |

A deliberate break attempt against the citation checker itself then found 3 real exploits: citing real-but-irrelevant numbers from the wrong row passes (disclosed limitation); citing a rounded real number false-fails (disclosed limitation, and likely part of why Claude's rate is 0/5); citing nothing at all used to vacuously pass — fixed, with no change to any already-recorded real label.

## Verified vs. inferred

Every field this project reports is labeled by where it actually comes from — full table in the repo's [`reports/VERIFIED-VS-INFERRED.md`](reports/VERIFIED-VS-INFERRED.md):

- **Record / script-output**: raw table rows (real Superstore data), recomputed ground truth, the three automated check results, the derived label. All re-runnable from the committed data — an ethics gate re-derives every claimed count from the data files and re-runs the findings script into a clean directory to prove nothing was hand-edited.
- **Model-inference**: the model's own response text, reported verbatim, never asserted as true.
- **Your-input (human judgment)**: whether the named driver is actually correct, and whether a small-base caveat was given — not yet checked for inter-rater reliability.
- **Missing**: the remaining 28 of 36 generations, and any real Cohen's kappa (needs a blinded re-labeling pass that hasn't happened yet).

My signed attestation, including what I could not personally verify, is in [`reports/ATTESTATION.md`](reports/ATTESTATION.md).

## Failure modes

- **Contract-violation drift**: a technically-labeled "failure" can still have the right driver and the right number — citation grounding is strict about provenance, not correctness, and a reader skimming only the final label would wrongly conclude a model "got everything wrong."
- **Partial-run label drift**: 8 of 36 is a pilot, not a result — treating these rates as final ("Claude fails 100% of the time") is the exact misreading this project's own documentation is built to head off.
- **Blinding gap**: the first batch of real labels was judged un-blinded — disclosed, not hidden.
- **Asymmetric tooling**: Claude's side is partly scripted (`claude -p`); Gemini's side is still entirely manual, copy-pasted by hand, which could itself introduce error independent of either model's real behavior.
- **Unrecorded model identity**: a model name is evidence only if the run wrote it down. Two Claude responses have no recorded model, so the Claude row counts responses, not one model.

**The one limitation I can't verify**: whether the citation-grounding failure pattern generalizes beyond these 18 Superstore tables, or is specific to this dataset's shape. No other domain has been tested, and the full 36-generation blinded re-labeling pass needed for a real reliability statistic (Cohen's kappa) hasn't run yet.

## Demo

- Repository: [github.com/meghana-thota01/info7375-fall2026](https://github.com/meghana-thota01/info7375-fall2026)
- Explainer video (4:14): [https://youtu.be/JtoARMdRXJM](https://youtu.be/JtoARMdRXJM), including an uncut live terminal run of the tests, plausibility audit, citation classifier and ethics gate
- Pull request: [#1 — Final project: AI Dashboard Insight Benchmark](https://github.com/meghana-thota01/info7375-fall2026/pull/1)
- Run it (offline, no model, no login): `cd fall-2026/meghana-t/final-project && python3 -m unittest discover -s tests -v`, `python3 scripts/plausibility_audit.py`, and `python3 scripts/ethics_gate.py` (privacy + honesty gate, real output in [`reports/ethics_gate_output.txt`](reports/ethics_gate_output.txt)).
