# Verified-data attestation (final-project Step 3)

This project does not certify its own honesty. A script can check that
numbers match their records (`scripts/ethics_gate.py`,
`scripts/plausibility_audit.py`, `tests/`); only a person can attest to the
things below. **Each box is checked by me, by hand, after I verified it
myself. A box I could not honestly check stays unchecked, with a note.**

## What I checked

- [x] I ran `python3 -m unittest discover -s tests -v`, `python3 scripts/plausibility_audit.py` and `python3 scripts/ethics_gate.py` on my own Mac on the date below, and all three passed. Their output is pasted in `RUN_LOG.md` under that date.
- [x] I read both scripted `claude -p` responses (`RUN_LOG.md`, 2026-12-14) myself and agree with the human labels recorded for them: correct driver = yes (region_01), yes (region_02); small-base caveat present = no (region_02). These were proposed by Claude in plain language and confirmed by me.
- [ ] For the 3 manual Claude responses (Nov 23, claude.ai), the model selected in claude.ai at the time was Claude Sonnet 5.5. *(If I cannot confirm this from memory or a screenshot, I leave this box unchecked and the label is treated as unverified.)*
- [ ] The 3 Gemini responses were run by me in Google AI Studio's Playground, and the model shown on screen was `gemini-flash-latest`.
- [ ] Every number in `README.md`, `reports/METRIC-READOUT.md`, the PR description, the portfolio piece and the video traces to a file or script named in `reports/VERIFIED-VS-INFERRED.md`, or is labeled as a judgment.
- [x] No API key, credential, personal data or private conversation transcript is in this repository. (Known history note: my school email address appeared in `RUN_LOG.md` and `FRICTIONAL.md` in earlier commits; it was removed on 2026-12-17 and the ethics gate now checks for email addresses. It still exists in git history.)
- [x] The split of my work and Claude's work described in `README.md` ("AI use disclosure") and `FRICTIONAL.md` is accurate.

## What I could not verify

- The execution details of the 3 Gemini runs (account, date, and the model shown on screen): not yet re-confirmed by me in Google AI Studio. Box 4 stays unchecked until I do.
- Which model was selected in claude.ai for the 3 manual Claude runs (box 3 unchecked; the `claude-sonnet-5-5` label on those runs is unverified).
- I have not personally re-traced every reported number to its source (box 5 unchecked). The counts that `scripts/ethics_gate.py`, `scripts/plausibility_audit.py` and `tests/` check are verified by those scripts.
- Which model answered the 2 scripted `claude -p` calls (no `--model` was passed; recorded as `claude-code-default-unpinned`).
- Inter-rater reliability: every human label was made or confirmed by me alone; no second labeler and no Cohen's kappa yet.
- Whether the citation-grounding failure pattern holds beyond these 18 Superstore tables.

## Signature

Signed: Meghana Thota

Date: 2026-12-17
