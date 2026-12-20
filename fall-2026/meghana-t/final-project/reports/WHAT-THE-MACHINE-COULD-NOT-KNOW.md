# What the machine could not know (final-project Step 4)

The judgments this project's scripts cannot make, the records they cannot
see, and the human calls they hand back.

## What the automated checks cannot judge

- **Whether a citation actually supports the claim it's attached to.**
  `check_cited_figures_exist` can only confirm a number exists somewhere in
  the table — see `reports/BREAK-ATTEMPT.md`'s Attempt 1. A response could
  cite real numbers from the wrong row entirely and this check would not
  catch it. Telling a relevant citation from an irrelevant-but-real one is
  a judgment this script cannot make; only the two human-judgment checks
  (`correct_driver`, `small_base_caveat_present`) touch relevance at all,
  and only for the specific things they ask about.
- **Whether a number was rounded for readability or genuinely wrong.** The
  citation check treats `71360` and `71359.98` as equally "not found" —
  see Attempt 2. A human reading the same sentence would recognize the
  rounding; the script cannot.
- **Whether the model's prose is clear, useful, or well-written to an
  actual business reader.** Every check here is about factual grounding,
  not communication quality. A technically "Correct"-labeled insight could
  still be a bad business insight (confusing, poorly prioritized, missing
  context a reader needs) and this project would never flag it.
- **Whether the driver this project calls "true" is the only reasonable
  explanation.** The ground truth here is "the single category/region with
  the largest change," computed deterministically from the data. Real
  business data can have two categories that both moved a lot for different
  reasons; this project's ground-truth derivation picks one driver by
  construction, and a model naming a second, also-defensible driver would
  be marked wrong even if a human analyst might accept either answer. None
  of the 18 real tables have been individually checked for this ambiguity —
  it's a structural limitation of a single-driver ground truth, not
  something any script here can detect per-table.

## What the human judgment calls cannot fully resolve either

- **`correct_driver` and `small_base_caveat_present` are single-rater
  judgments**, not yet inter-rater-checked. The plan (re-label after a
  7-day gap, compute Cohen's kappa) measures whether *the same person*
  agrees with themselves later — it does not by itself prove a *different*
  person would judge the same way. A true reliability claim needs more than
  one rater, which this project's scope and timeline don't include.
- **One judgment call in the very first batch (Nov 23) was AI-assisted**,
  disclosed in `FRICTIONAL.md` — the project's own evidence that even its
  "human" judgment checks aren't perfectly independent of the thing being
  tested, by the author's own admission.

## What the project cannot see at all

- **Anything about either model's training, weights, or internal
  reasoning.** This project only ever sees the final text response — it
  has no visibility into *why* Claude tends to cite derived sums rather
  than raw cells, only that it does, consistently, across both access
  paths tested.
- **Whether this finding generalizes beyond 18 Superstore tables.** Real
  retail sales/profit data has a specific shape (one dominant driver,
  moderate magnitudes, mostly non-small bases). Nothing here says whether
  the same citation-grounding failure would appear on a different kind of
  dashboard (e.g., funnel conversion rates, inventory counts, survey
  results) — that would need new tables and new ground truth, which this
  project has not built.
- **Whether a model's behavior today will match its behavior at
  submission.** Gemini's model string in this data is `gemini-flash-latest`
  — an alias, not a pinned version — and could silently point to a
  different model build between now and the full 36-generation run. This
  is named directly as a disclosed risk, not glossed over, in
  `reports/VERIFIED-VS-INFERRED.md`.

## The human call this project hands back

Given all of the above: whether an AI-written dashboard insight is "good
enough to trust" is not a question this project answers on its own. It
answers a narrower one — does the insight's specific factual claims
(driver, percentage, cited evidence) hold up against the real data — and
hands back to a human reader everything else: whether the citation is
actually relevant, whether the explanation is useful, and whether the
single ground-truth driver this project picked is the one that mattered.
