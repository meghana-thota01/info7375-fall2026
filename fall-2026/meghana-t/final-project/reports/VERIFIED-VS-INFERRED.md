# Verified vs. inferred — every field this project emits

Labels: **record** (a raw fact, not computed by this project) · **script-output**
(deterministically computed by a committed script, reproducible by re-running it) ·
**local-evidence** (what a human directly observed, e.g. text on a screen) ·
**external-source** (a fact or number from outside this project, with a citation) ·
**model-inference** (an AI model's own output, reported as its output, not as truth) ·
**your-input** (a human judgment or a pre-committed decision made by the project author) ·
**missing** (not yet produced).

## `data/real_tables.json` (18 tables, real Superstore sales/profit data)

| Field | Label | Why |
|---|---|---|
| `table_id`, `domain`, `years_compared`, `columns` | record | Literal labels/structure chosen when the table was extracted from the dataset; not computed. |
| `source` | external-source | States the data's real origin (Tableau's public Superstore sample, public.tableau.com/app/learn/sample-data). |
| `rows` (e.g. `Sales_2023`, `Sales_2024` per region/category) | record | Raw aggregated transaction totals from the actual dataset — not generated, not estimated. |
| `small_base` | script-output | A boolean computed by checking whether the driver's prior-period base value is small relative to the total — reproducible from `rows` alone. Exactly 1 of 18 tables is `true`. |
| `ground_truth.true_driver`, `true_percentage_change`, `total_prior`, `total_current` | script-output | Recomputed directly from `rows` (not planted or guessed) — re-derivable by anyone who sums the same columns. |

## `data/all_tables.json` (synthetic demo tables)

| Field | Label | Why |
|---|---|---|
| Everything in this file | your-input | Hand-authored fixture data, used only to demonstrate `prompt_contract.py`'s formatting in its own `__main__` block. **Never used to produce a real finding** — `real_tables.json` is the only source for anything reported as a result. |

## `reports/pilot_findings.json` (8 of 36 planned real generations)

| Field | Label | Why |
|---|---|---|
| `table_id` | record | Points back to the real table in `real_tables.json`. |
| `model_name` (`gemini-flash-latest`, `claude-sonnet-5-5`) | local-evidence | The exact string visible on screen (AI Studio's Playground UI, or the claude.ai model picker) at the moment the response was captured — not independently re-verified against the provider's current naming. See insight-benchmark.card.md failure mode #6. |
| `model_name` = `claude-code-default-unpinned` (the 2 scripted `claude -p` runs) | missing | Which model answered is **not recorded**: `claude -p` was called without `--model`. The login screen showed Opus 5.5 as the account default (RUN_LOG.md, 2026-12-14), which suggests but does not prove the model. Corrected 2026-12-17 from an earlier, unsupported `claude-sonnet-5-5-via-claude-p` label. |
| `checks.schema_valid`, `checks.citations_exist`, `checks.percentage_in_tolerance` | script-output | Computed by `automated_checks.py`'s three functions, deterministically, from the model's `raw_response` and the table's own rows. No human judgment involved. |
| `checks.correct_driver` | your-input | A human judgment call: does the response's text name the real driver? Not automated — this is one of the two judgment checks the Methods section names. |
| `checks.small_base_caveat_present` | your-input, partially model-inference | A human judgment call (did the text flag the small base?) — **but** `PROJECT-FILM-BRIEF.md`'s Nov 23 entry discloses that for this specific batch, the author asked Claude's opinion rather than judging independently first. That one entry is flagged in the brief as AI-assisted, not purely human-judged — a genuine, disclosed gap between the stated method and this early batch. For the 2 scripted runs (2026-12-14), Claude proposed each judgment in plain language and Meghana confirmed all three (yes/yes/yes): human-confirmed, AI-proposed. |
| `final_label` | script-output | Derived from the 5 `checks` values by `derive_label.py`'s fixed precedence order — reproducible by re-running `derive_label()` on the same inputs. |
| `messages.*` | script-output | Human-readable strings generated alongside each automated check. |

## `reports/claude_pilot_log.json` / the hand-recorded Gemini responses in `PROJECT-FILM-BRIEF.md`

| Field | Label | Why |
|---|---|---|
| `raw_response` (the model's actual sentence + JSON) | model-inference | The model's own output, reported verbatim — not something this project asserts is true; it is exactly what `derive_label.py` then checks against the table. |
| `error` (e.g. the logged `400 Client Error` from the abandoned direct-API attempt) | record | A literal captured failure, not summarized or softened. |
| `parsed_response` | script-output | `parse_json_response()`'s deterministic parse of `raw_response`. |

## Numbers quoted in `PROJECT-FILM-BRIEF.md` and anything built from it (README, portfolio piece, video)

| Number / claim | Label | Why |
|---|---|---|
| "18 real tables", "36 generations total" (18 × 2 models) | script-output | `len(data)` on the committed JSON files; anyone can recount it. |
| "8 of 36 generations run so far" | record | A literal count of entries in `pilot_findings.json` at time of writing — **must be re-counted, not copy-pasted forward**, every time this file changes. |
| "10,194 real retail transactions, 2023–2026" | script-output | Re-verified directly against the committed file: `data/sample_-_superstore.xlsx`'s `Orders` sheet has 10,195 rows including the header — 10,194 data rows. Reproducible with `openpyxl.load_workbook('data/sample_-_superstore.xlsx', read_only=True)['Orders'].max_row - 1`. |
| InsightBench's "0.60" best score, InsightEval's existence/critique | external-source | From the cited papers (Sahu et al.; Zhu et al.), not this project's own measurement. |
| Cohen's kappa ≥ 0.70 threshold; "a difference counts only if it shows up in ≥4 of 18 tables" | your-input | Pre-committed evaluation thresholds, decided by the author before results existed — a judgment, not a measurement, and the project's own honesty rests on not moving these after the fact. |
| Any inter-rater kappa value itself | missing | Not yet run — needs the full 36-generation set and a 7-day blinded re-label, per the Evaluation plan. Do not report a kappa number until that real run produces one. |
| "Claude correctly identified the right driver... but cited derived figures" (the comparative finding) | script-output, built on model-inference | The *pattern* (3/3 contract violations) is a script-output fact (derived labels); the *interpretation* ("arguably more sophisticated reasoning") is your-input — an opinion, not a measured quantity, and should always be presented as one.

## What's still `missing` as of this writing

- The remaining 28 of 36 planned generations.
- The blinded, 7-day-gap re-labeling pass (and therefore any real kappa value).
- A scripted (non-manual) Gemini calling path.
- The ethics gate's first real run output (being produced in this same session — see `reports/ethics_gate_output.txt`).
