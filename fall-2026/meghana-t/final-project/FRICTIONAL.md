# FRICTIONAL.md — AI Dashboard Insight Benchmark (Final Project)

Dated, real entries only. A disclosed mistake stays in this log; it is not
deleted or smoothed over once fixed.

## Nov 22, 2026 — Model superseded, switched before building anything

While checking resource access for the project film (per the professor's "do
you have what you need" requirement), found that GPT-5.6 Terra — the model
named in the original pitch — had been superseded by GPT-6.1 Terra, released
Oct 26, 2026. Verified this directly: OpenAI's own announcement (multiple
locale versions) and independent press coverage (BleepingComputer, The
Register) confirm GPT-6.1 Terra replaces GPT-5.6 Terra in OpenAI's lineup,
with better benchmark scores on software engineering and visual reasoning,
and roughly 50% lower pricing. Also directly confirmed GPT-5.6 Terra (plain,
non-Pro tier) is absent from at least one major model-aggregator's current
listings, while GPT-6.1 Terra is present and self-serve accessible.

Switched the benchmark's second model from GPT-5.6 Terra to GPT-6.1 Terra
rather than build a comparison against an already-outdated model. This is a
deliberate change, not a correction of an error — GPT-5.6 Terra was
accurately the current model when the original pitch was written.

Evidence, commit, and next step (added retrospectively on Dec 17, 2026, to link this entry to its record): commit `534245c` ("Log model supersession (GPT-5.6 to GPT-6.1 Terra)…"); next step was checking access, in the Nov 23 entry below.

## Nov 23, 2026 — Second model switched again, and first real execution achieved

After confirming GPT-6.1 Terra requires real payment on three separate
platforms (OpenAI direct, AIML API, OpenRouter), and that Claude Sonnet
5.5's free credit is blocked behind a mandatory billing-setup step on
Anthropic's own platform, checked Google's Gemini API as a third option.
Confirmed directly: Gemini's free tier (`gemini-flash-latest`) requires no
payment and no billing setup — verified by generating a real key and
getting real output. Switched the benchmark's second model from GPT-6.1
Terra to Gemini for this reason.

The direct API endpoint was hitting genuine "high demand" 503 errors across
three different model names tried — a real, temporary platform congestion
issue, not a key or billing problem (the same key worked immediately through
Google AI Studio's web Playground). Used the Playground manually — pasting
the real prompt from `prompt_contract.py`, copying the real response back —
to get real model output despite the API congestion.

Ran 3 real generations through the complete, actual pipeline, checked
against real ground truth from the real Superstore data (see
`reports/pilot_findings.json` for the exact labeled results). Claude's side
was then run manually too, via claude.ai, in a fresh conversation with no
prior knowledge of the ground truth. This produced a genuine 3-vs-3 real
comparison, written up in full in `PROJECT-FILM-BRIEF.md`.

**Honest note on the small-base judgment call:** for the one subjective
judgment in this batch, I asked Claude's opinion rather than deciding
independently first. Flagging this: this one call was AI-assisted, not
independently human-judged — worth being explicit about in a project whose
whole premise is testing reliable *human* judgment. Carried forward into
`recipes/VERIFIED-VS-INFERRED.md`'s labeling of that field.

**Honest note on blinding:** this initial batch of 6 real generations was
**not blinded** — I went to each model's interface separately and knew
which response came from which model while judging it. The actual blinded
reliability test (re-labeling after a 7-day gap, names hidden) still needs
to happen on the full 36-generation run. Carried forward into
`recipes/HUMAN-CARD.md` failure mode #3.

## Nov 23, 2026 — Switched from synthetic to real data, per TA guidance

TA suggested using a found dataset rather than synthetic data with planted
ground truth. Switched to the Superstore Sales dataset (Tableau's official
public sample data) — real retail transactions, 2023–2026. Extracted 18
real tables, ground truth DISCOVERED from real historical numbers rather
than planted by construction. Re-verified all 18 independently (recomputing
true driver and true percentage from raw rows alone) — all 18 pass.

Honest consequence: only 1 of the 18 tables has a naturally occurring
small-base effect, versus the 6 that had been deliberately planted in the
earlier synthetic version. This meaningfully weakens the reliability
statistic for that one judgment call (2 items total across both models is
too few for a real Cohen's kappa). Reporting this honestly as a single case
observation instead of a reliability statistic, rather than force more
small-base cases artificially.

Evidence, commit, and next step (added retrospectively on Dec 17, 2026, to link this entry to its record): the 18 extracted tables are `data/real_tables.json`, from `data/sample_-_superstore.xlsx`, first committed in `0641d28`; on Dec 17 `scripts/plausibility_audit.py` recomputed all 18 answer keys from the raw rows and all matched.

## Dec 13, 2026 — Final-project assignment received; restructured for it

Received the real 250-point Final Project assignment (vs. the earlier
25-point progress-report film). Per the assignment's own rule ("your final
project is the one you pitched"), kept the AI Dashboard Insight Benchmark as
the project rather than starting over, and began closing the real gaps
between what existed (a working 6-generation pilot, a prompt contract, 3
automated checks, a label-derivation module, a findings aggregator — all
self-testing) and what this assignment actually requires.

Work done today, each as its own real commit on branch
`contrib/meghana-t-ai-insight-benchmark`:

1. **Restructured** `project-benchmark/` into `final-project/{scripts,data,reports,recipes}`,
   matching the assignment's suggested layout. Re-ran every moved script's
   self-test from its new location before committing — all pass unchanged.
2. **Removed the API-key code path entirely.** The old
   `run_real_generations_claude_only.py` read `ANTHROPIC_API_KEY` and called
   `api.anthropic.com` directly (and, per `reports/claude_api_attempt_log.json`,
   never actually succeeded — both attempts logged a real `400 Client Error`,
   since no funded key existed). Rewrote it as `scripts/run_claude_pilot.py`:
   calls `claude -p` as a subprocess instead, refuses to run if
   `ANTHROPIC_API_KEY` is set in the shell (so it can't silently prefer a key
   over a Northeastern login), and is the only sanctioned model-calling path
   going forward, per the course's no-API-key rule.
3. **Wrote the two-customer pair**: `recipes/AI-INSTRUCTIONS.md` (9 sections)
   and `recipes/HUMAN-CARD.md` (6 named failure modes, including the real
   contract-violation pattern Claude's pilot already produced, and the
   blinding gap disclosed above).
4. **Wrote `reports/VERIFIED-VS-INFERRED.md`**, the full boundary table for
   every field this project emits. While writing it, re-verified the
   brief's "10,194 real retail transactions" claim directly against the
   committed `data/sample_-_superstore.xlsx` (10,195 rows including header
   in the `Orders` sheet) rather than leaving it as an unchecked external
   claim — it holds exactly.
5. **Wrote and ran `scripts/ethics_gate.py`** (privacy + honesty). Privacy:
   scans every tracked file under `final-project/` for real secret patterns;
   none found. Honesty: re-derives the 18-table and 6-generation counts from
   the committed data files, and re-runs `real_findings_so_far.py` into a
   clean temp directory to prove `reports/pilot_findings.json` matches
   exactly what the stored script produces — i.e., it has not been
   hand-edited. **Negative-tested before trusting it**: hand-changed one
   real entry's label (`Contract violation` → `Correct`) and confirmed the
   gate catches it and exits 1 with a real diff; restored the true value and
   confirmed it passes again. Real output committed at
   `reports/ethics_gate_output.txt`.

Still open (see `RUN_LOG.md` and the task list): the honest run (real
`claude -p` terminal output, a plausibility audit, a deliberate break
attempt, a metric readout, a "what the machine could not know" account) —
this needs to happen on a machine actually logged into Claude Code with the
Northeastern account, which this session does not have. Flagged to
Meghana to run and paste back real output, rather than simulated here.

## Dec 13, 2026 — Real bug found by actually running on a second machine

Meghana re-ran `scripts/automated_checks.py` and `scripts/derive_label.py`
on her own Mac, the natural way (`python3 scripts/automated_checks.py` from
`final-project/`, not from inside `scripts/`), and both threw
`FileNotFoundError` on `"../data/real_tables.json"`. The path was only ever
correct if you first `cd scripts`; written as `python3 scripts/foo.py` from
the project root — the way `README.md` itself tells a reader to run it in
one case and the natural way in general — it breaks. `scripts/ethics_gate.py`
didn't have this bug because it already built its paths off
`Path(__file__).resolve().parent`, not off the current working directory.

Fixed by making every script compute its data/reports paths the same way
`ethics_gate.py` does: relative to the script's own file location, not the
caller's cwd. Re-ran all affected scripts both from `final-project/` and
from inside `scripts/` before committing — both work now. Re-ran
`scripts/ethics_gate.py` after the fix too, to make sure the honesty check's
temp-directory re-run of `real_findings_so_far.py` (which depends on the
exact same path logic) still passes — it does.

This is logged rather than quietly fixed because it's a real instance of
"ran, looked reasonable here, and was wrong in exactly the way fluency
hides" — every self-test had passed in the original sandbox precisely
because I happened to always run them the same way. Running the same code
on a different machine, the ordinary way a reader would, is what caught it.

## Dec 14, 2026 — First real scripted `claude -p` run, and a second data bug caught

Ran `scripts/run_claude_pilot.py` for real on my Mac, logged into Claude
Code under my Northeastern account (address redacted 2026-12-17), no
`ANTHROPIC_API_KEY` set. 2 real, live `claude -p` calls, against
`region_01` and `region_02`. Full terminal output is in `RUN_LOG.md`.

Both responses named the correct driver and percentage. Both cited derived
figures (sums/deltas like `-32485.86`, `10336.67`) instead of only raw
table cells, so both failed the citation check — the exact same failure
mode the earlier manual pilot found, now reproduced independently through
the scripted, no-API-key path. I judged the 2 required human calls myself
(correct driver: yes both times; small-base caveat on `region_02`: not
present), read out to me in plain language and confirmed yes/yes/yes.

**A second, pre-existing bug surfaced while folding this in.** The
original `region_02` entry (from the Nov 23 manual Claude batch) had been
recorded with `q2_small_base_caveat=None` — but `region_02` *is* the one
real small-base table, so `None` (meaning "not applicable") was simply
wrong; it should have been a real True/False human judgment. It didn't
change that response's final label (it was already "Contract violation" on
the citation check, which outranks the small-base check in the precedence
order), but it meant the per-check prevalence numbers for
`small_base_caveat_present` were silently missing one case they should have
counted. Fixed by re-reading that response's actual text (it never mentions
the small base, same as the new one) and recording `False`, not `None`.

Updated every place in the repo that quoted "6 of 36" to "8 of 36"
(`README.md`, `recipes/AI-INSTRUCTIONS.md`, `recipes/HUMAN-CARD.md`,
`reports/VERIFIED-VS-INFERRED.md`, `scripts/ethics_gate.py`'s own count
check) rather than leaving some of them stale. Re-ran `ethics_gate.py`
after all of this — still PASS, and its honesty check (re-running
`real_findings_so_far.py` into a clean temp dir and diffing) now covers all
8 entries, not just the original 6.

## Dec 14, 2026 — Deliberate break attempt, and a third real bug found and fixed

Tried, on purpose, to make `scripts/automated_checks.py` produce a wrong
verdict. Three real attempts, full writeup in `reports/BREAK-ATTEMPT.md`:

1. Citing **real** numbers from the wrong row (East's, while claiming
   South is the driver) — the citation check passed it anyway. **Real
   limitation, disclosed, not fixed**: the check verifies a number exists
   somewhere in the table, not that it's relevant to the specific claim.
   Fixing this properly needs row-level citation matching, a bigger change
   than there's time to do safely right now.
2. Citing a **rounded** real number (`71360` instead of `71359.98`) —
   the citation check wrongly failed it. **Real limitation, disclosed, not
   fixed**: no tolerance for reasonable rounding. This may explain part of
   why Claude keeps failing this check — it tends to round numbers in
   prose.
3. Citing **nothing at all** (`cited_figures: []`) — the citation check
   passed it, since "every figure in an empty list is in the table" is
   vacuously true. **Fixed**: the check now explicitly rejects an empty
   citation list. Re-ran every self-test and re-derived all 8 real pilot
   entries after the fix — no existing real label changed, confirming the
   fix closes a real gap without disturbing anything already recorded.

Wrote `reports/METRIC-READOUT.md` (the real per-model and per-check counts,
labeled as an 8/36 pilot, not a result) and
`reports/WHAT-THE-MACHINE-COULD-NOT-KNOW.md` (what the automated checks,
the human judgment calls, and the project as a whole cannot verify).

## Dec 17, 2026 — Requirements re-check, plausibility audit, and a model label I could not back up

Date: Dec 17, 2026

What I tried and expected: Checked the whole project line by line against the final-project instructions before submitting, and ran the professor's Frictional audit on it. I expected only small gaps (README sections, a LICENSE).

What happened / what I found difficult or checked: Four things I had not expected. (1) The 2 scripted `claude -p` runs were labeled `claude-sonnet-5-5-via-claude-p`, but `run_claude_pilot.py` never passed `--model`, and my own RUN_LOG says the login screen showed Opus 5.5. Nothing recorded which model answered. (2) My school email address was committed in `RUN_LOG.md` and `FRICTIONAL.md`, and the ethics gate had not caught it because it only looked for keys. (3) There was no human-signed attestation. (4) My "plausibility check" was one paragraph. When I wrote a real one (`scripts/plausibility_audit.py`), it flagged 3 holes: a boolean `true` passed as a percentage, and a response with a missing human label was scored "Correct", on both the driver and the small-base check.

What I did next: Fixed the 3 checker holes, and wrote `tests/test_checks.py` (14 offline tests, using the 2 recorded `claude -p` responses as fixtures). Confirmed the tests fail on the old code (4 failures: the 3 targeted tests plus the audit run) and pass on the fixed code. Re-derived all 8 labels: none changed. Relabeled the 2 scripted runs `claude-code-default-unpinned` and stopped pooling them with the claude.ai runs as one model; `run_claude_pilot.py` now takes `--model`, records it with the run time and `claude --version`, appends to its log instead of overwriting it, and strips the key variable from the subprocess. Added an email check to the ethics gate, ran it (FAIL on the 2 lines), removed the address, and re-ran it (PASS). Added `reports/ATTESTATION.md` for me to sign, a LICENSE, and README Install, Tests and AI-use sections.

What Claude or another person contributed: Claude ran the requirements check and the Frictional audit, found the 4 problems above, and wrote the code and document changes in this entry as a patch. I reviewed the patch, applied it on my Mac, re-ran every command myself, and checked and signed the attestation. The model-label problem and the label fixes were Claude's finding; I decided to relabel honestly rather than keep the Sonnet label.

What I understand now / still do not understand: A missing label is more dangerous than a wrong one, because the checker treated "nobody judged this" as "nothing is wrong", and that would have printed as a clean result. I also learned that a model name is a record only if the run wrote it down. Still unresolved: which model actually answered the 2 unpinned runs.

Evidence, commit, and next step: `scripts/plausibility_audit.py`, `tests/test_checks.py`, `scripts/ethics_gate.py`, `reports/ATTESTATION.md`, today's `RUN_LOG.md` entry. Next: record the explainer video and submit.


## Dec 17, 2026 (evening) — Final line-by-line review against the assignment

Date: Dec 17, 2026

What I tried and expected: Before recording the video, I asked for a final check of every requirement in the assignment against a fresh clone of the repository, expecting everything to be met after the afternoon's fixes.

What happened / what I found difficult or checked: The review found one factual error and five unmet details. The error: the README and the portfolio said Gemini passed citation grounding in 2 of 3 responses, but `reports/pilot_findings.json` shows 3 of 3 (2 of 3 were fully Correct; the third missed the small-base caveat). That number had been wrong since before today, and nothing automated compared the prose to the findings file. The unmet details: (1) the human card was not named `*.card.md` as the assignment and Chapter 4 specify; (2) the AI recipe had no log template; (3) a real run did not write its own RUN_LOG entry; (4) the Claude run log recorded what came back but not the exact prompt that was sent; (5) the professor's clean-machine audit (`--run`) would have found no `frictional-run.json` and been unable to install and test the project. Also, my afternoon entry above says "Confirmed the tests fail on the old code" as if I did it; that before/after run was done by Claude in its sandbox (RUN_LOG.md, Dec 17), and I re-ran only the fixed version on my Mac.

What I did next: Corrected the Gemini figure in the README and portfolio (with a note saying what changed) and calibrated one external claim ("neither publishes" became "I found no published error rate"). Renamed the pair to `recipes/insight-benchmark.md` and `recipes/insight-benchmark.card.md` with lifecycle frontmatter (status RUNNABLE-SAMPLE), added the log template, made `run_claude_pilot.py` record the prompt and append a RUN_LOG entry by itself, and added `frictional-run.json`. Added tests for recipe/card drift and for the automatic run log; the drift test fails when a command is removed from the card. Kept `PORTFOLIO.md` in the repo as the single maintained portfolio, so there is no second copy to drift. Decided not to rewrite git history to remove my email from old log lines: the same address is already in the author field of my own commits, so a rewrite would remove no exposure but would erase the real commit history the assignment requires. This is disclosed in `reports/ATTESTATION.md`.

What Claude or another person contributed: Claude ran the review and the professor's audit, found the problems above, proposed the single-portfolio approach and the no-history-rewrite decision, and prepared the fixes as a patch. I reviewed those proposals, accepted them by applying the patch, and re-ran the checks on my Mac.

What I understand now / still do not understand: A number can be correct in the data and wrong in the write-up; only a check against the record catches that. Still unresolved: the Gemini runs' execution details (attestation box 4).

Evidence, commit, and next step: `frictional-run.json`, `recipes/insight-benchmark.md`, `recipes/insight-benchmark.card.md`, `tests/test_checks.py` (drift and run-log tests), `README.md`, `PORTFOLIO.md`. Next: record the explainer video and submit.

## Dec 17, 2026 (night) — An outside review before recording, and a claim I could only make with a script

Date: Dec 17, 2026

What I tried and expected: Before recording, I had my video script reviewed from a strict professor's point of view. I expected wording fixes only.

What happened / what I found difficult or checked: The review flagged six wording risks (cause vs. contributing segment; "no AI judges AI" when some labels were AI-proposed; claiming one Claude model; citation violations vs. hallucinations; what passing tests prove; how to state the sample-size limitation). The fourth was a new claim — that Claude's failed citations were derived values, not invented numbers — and this project's own rule is no finding-shaped statement without a script behind it.

What I did next: Added `scripts/classify_citations.py`, which classifies every cited figure in the 8 recorded responses as a table cell, a value derived from the table, or not derivable. Result: Claude 12 cells, 22 derived, 0 not derivable; Gemini 6 cells. Added tests (including one that an invented number is classified "not derivable"), listed the script in both the recipe and the card, and put the result in the README, metric readout and portfolio. Updated the video script's wording on all six points, then on three more from a second pass: no absolute claim about hallucination ("traceable to the source table within ±0.02" instead), separating the 3 manual claude.ai responses from the 2 scripted `claude -p` ones, and stating that some model identities and manual execution details remain unverified.

What Claude or another person contributed: The review was written outside this repository; Claude checked each point against the records, wrote the classifier and tests, and revised the script. I decided to adopt the review's wording.

What I understand now / still do not understand: Whether my "cite only table cells" rule is too strict is itself an open design question: Claude's totals were correct, and a future version could accept correctly derived values while still rejecting invented ones.

Evidence, commit, and next step: `scripts/classify_citations.py`, `tests/test_checks.py`, `reports/METRIC-READOUT.md`. Next: record the video.

## Dec 20, 2026 — The explainer video (recorded Dec 19)

Date: Dec 20, 2026 (recording made Dec 19)

What I tried and expected: Build the 3–6 minute explainer with the Brutalist pipeline, with the live run as a real screen capture, as the assignment allows.

What happened / what I found difficult or checked: My first usable recording showed my browser with private chat titles for a few seconds, so I discarded it and re-recorded with Terminal full screen and a one-line runner that paused between the four commands (tests, plausibility audit, citation classifier, ethics gate). The kept take is one continuous 66-second screen capture with no audio; I chose not to narrate it in my own voice. The first full video met the requirements but every card had the same layout, one card's highlight order did not match its narration, and Gate T flagged narration that read the card aloud. A rebuilt version in my pitch film's style then failed Gate T once (two labels overlapping on the data card), and on review had a stray "?." in the opening line and a cut-off sentence on the "34 of 34" card.

What I did next: Fixed each one (moved the data card's highlight, reworded its narration, corrected the opening line, shortened the card sentence) and re-rendered until Gate T passed. The final video is the Brutalist card master with my uncut recording inserted after the data card and Kokoro narration lines laid over it at each command's start. Claude checked that all 1,985 frames of the recording appear in the final video as one unbroken, identical run. Uploaded as unlisted: https://youtu.be/JtoARMdRXJM (4:14).

What Claude or another person contributed: Claude wrote the beat sheets and build scripts, fixed the Gate T failure, assembled the final video in its sandbox, and verified it frame by frame. I recorded the terminal run, rendered every card on my Mac with the pipeline, reviewed each version, chose the pitch-film style, and uploaded the video.

What I understand now / still do not understand: A gate passing is not the same as the video being right: two visible defects passed Gate T and were only caught by looking at the frames.

Evidence, commit, and next step: https://youtu.be/JtoARMdRXJM; `README.md` and `PORTFOLIO.md` links. Next: submit on Canvas.
