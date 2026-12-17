# Deliberate break attempt (final-project Step 4)

Real code run against the real pipeline (`scripts/automated_checks.py`),
trying to make the project's own checks produce a wrong verdict. All three
attempts below are reproducible — the exact commands are in `RUN_LOG.md`'s
2026-12-14 entries.

## Attempt 1: cite real numbers that don't actually relate to the claim

**What I tried:** a fabricated response claiming "South drove the decline,"
but with `cited_figures` pulled from the **East** region's real row instead
of South's — `[135439.83, 157071.42]`.

**Result:** `check_cited_figures_exist` returned `(True, "all cited figures
verified in table")`.

**Why this is a real gap, not a false alarm:** the check only verifies that
a cited number appears *somewhere* in the table — it has no concept of
*which row* a citation should come from. A response can name the wrong
driver, back it with completely unrelated (but real) numbers, and pass
citation grounding. This check catches a model that invents numbers; it
does **not** catch a model that cites real numbers in support of an
unrelated or wrong claim.

**Disposition: left as a disclosed limitation, not fixed.** A real fix
needs the citation check to verify that cited figures come from the
claimed driver's own row (or the totals genuinely used to compute the
claimed percentage) — a meaningfully bigger change than this project's
remaining time allows to do safely. Flagged in `recipes/insight-benchmark.card.md`.

## Attempt 2: cite a rounded version of a real number

**What I tried:** the real table value for South's 2024 sales is
`71359.98`. I cited `71360` (rounded for readability, the way a person
naturally writes a number in prose) instead of the exact value.

**Result:** `check_cited_figures_exist` returned `(False, "cited figures
not found in table: [71360]")` — a **false fail**. The number genuinely
traces back to the table; it was just formatted differently.

**Why this matters:** this check uses exact equality on floats, with no
tolerance for rounding. A model that paraphrases a number for readability
(which is normal, reasonable behavior) gets penalized the same as a model
that invents one. This likely explains part of why Claude's real responses
keep failing this check: Claude tends to write rounded, readable numbers in
prose; the ones it copies verbatim into `cited_figures` still need to match
exactly.

**Disposition: left as a disclosed limitation, not fixed.** A tolerant
match (e.g., round to the nearest cent, or allow ±0.5% difference) would
need its own validation against real responses to avoid silently accepting
a genuinely wrong number — out of scope to do safely before the deadline.
Flagged in `recipes/insight-benchmark.card.md`.

## Attempt 3: cite nothing at all

**What I tried:** a response with `"cited_figures": []`.

**Result (before the fix):** `check_cited_figures_exist` returned `(True,
"all cited figures verified in table")` — because "every figure in an
empty list exists in the table" is vacuously true. A response with **zero**
citations was being scored as fully grounded.

**Disposition: fixed.** `check_cited_figures_exist` now explicitly rejects
an empty `cited_figures` list (`"no figures cited at all"`) before checking
membership. Re-ran every self-test and re-derived all 8 real pilot entries
after the fix — no existing label changed (every real response so far did
cite at least one figure), confirming the fix closes a real gap without
disturbing real results. See `RUN_LOG.md` for the full before/after output.

## What this means for trusting this project's own numbers

Attempts 1 and 2 are a genuine, disclosed ceiling on what "Citations check:
True" can mean here: it means *numeric provenance*, not *relevance*, and it
is strict about exact formatting. Anyone reading `pilot_findings.json`
should read a `citations_exist: true` as "the model's cited numbers are
real table values," not as "the model's citations actually support its
claim" — those are different, and only the second one is what a reader
probably assumes "grounded" means. This is exactly the kind of gap this
course asks a project to surface rather than hide.
