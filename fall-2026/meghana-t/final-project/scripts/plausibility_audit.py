"""
Plausibility audit (final-project Step 4) — run BEFORE trusting any label.

Two parts, no model call, fully offline:

  Part 1 — Ground-truth sanity. Recompute every one of the 18 tables'
           ground truth (total change %, true driver, totals) from the raw
           rows alone, and compare with what data/real_tables.json stores.
           If the answer key is wrong, every label built on it is wrong.

  Part 2 — Impossible or malformed answers. Feed the checker answers that
           no honest pipeline should score as fine: an out-of-range
           percentage, a boolean where a number belongs, a driver that is
           not in the table, a missing human label, and so on. For each one,
           print what SHOULD happen, what DID happen, and flag any case that
           is quietly scored instead of rejected.

Exit code: 0 if every case behaves as expected, 1 if any case is flagged.

Usage (from final-project/):
    python3 scripts/plausibility_audit.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA_DIR = HERE.parent / "data"

from automated_checks import check_schema_valid, check_percentage_tolerance  # noqa: E402
from derive_label import derive_label  # noqa: E402

FLAGS = []


def report(name, expected, observed, ok):
    mark = "ok  " if ok else "FLAG"
    print(f"  [{mark}] {name}")
    print(f"         expected: {expected}")
    print(f"         observed: {observed}")
    if not ok:
        FLAGS.append(name)


def label_or_error(*args, **kwargs):
    try:
        return derive_label(*args, **kwargs)["final_label"]
    except (ValueError, TypeError) as e:
        return f"REJECTED ({type(e).__name__}: {e})"


tables = json.load(open(DATA_DIR / "real_tables.json"))

# ── Part 1: recompute the answer key from raw rows ──────────────────────────
print("=== PART 1: ground truth recomputed from raw rows (18 tables) ===")
mismatches = 0
for t in tables:
    dim, c_prior, c_cur = t["columns"][0], t["columns"][1], t["columns"][2]
    prior = sum(r[c_prior] for r in t["rows"])
    cur = sum(r[c_cur] for r in t["rows"])
    pct = round((cur - prior) / prior * 100, 1)
    deltas = {r[dim]: r[c_cur] - r[c_prior] for r in t["rows"]}
    driver = max(deltas, key=lambda k: abs(deltas[k]))
    gt = t["ground_truth"]
    problems = []
    if abs(pct - gt["true_percentage_change"]) > 0.05:
        problems.append(f"pct stored {gt['true_percentage_change']} vs recomputed {pct}")
    if driver != gt["true_driver"]:
        problems.append(f"driver stored {gt['true_driver']} vs recomputed {driver}")
    if abs(prior - gt["total_prior"]) > 0.01 or abs(cur - gt["total_current"]) > 0.01:
        problems.append("stored totals differ from the sum of rows")
    if problems:
        mismatches += 1
        print(f"  [FLAG] {t['table_id']}: " + "; ".join(problems))
if mismatches:
    FLAGS.append(f"{mismatches} table(s) with a ground-truth mismatch")
else:
    print(f"  [ok  ] all {len(tables)} tables: stored % change, driver and totals match a fresh recomputation")

# ── Part 2: impossible or malformed answers ─────────────────────────────────
print("\n=== PART 2: impossible or malformed answers ===")
t = next(x for x in tables if x["table_id"] == "region_01")      # not small-base
sb = next(x for x in tables if x["table_id"] == "region_02")     # the 1 small-base table
south = next(r for r in t["rows"] if r["Region"] == "South")
good = {
    "insight_sentence": "Sales fell about 4.3%, driven mainly by South.",
    "claimed_driver": "South",
    "claimed_percentage": -4.3,
    "cited_figures": [south["Sales_2023"], south["Sales_2024"]],
}

# 2a — out-of-range percentage must not be scored as close
r = dict(good, claimed_percentage=5000.0)
lab = label_or_error(r, t, q1_correct_driver=True, q2_small_base_caveat=None)
report("a claimed change of +5000% (impossible here)", "Wrong number", lab, lab == "Wrong number")

# 2b — a boolean is not a percentage
r = dict(good, claimed_percentage=True)
ok_schema, msg = check_schema_valid(r)
report("claimed_percentage = true (a boolean, not a number)",
       "schema rejects it -> Contract violation",
       f"schema={ok_schema} ({msg})", ok_schema is False)

# 2c — NaN / infinity must not pass tolerance
for bad in (float("nan"), float("inf")):
    r = dict(good, claimed_percentage=bad)
    tol_ok, _ = check_percentage_tolerance(r, t)
    lab = label_or_error(r, t, q1_correct_driver=True, q2_small_base_caveat=None)
    report(f"claimed_percentage = {bad}",
           "not within tolerance, and never labeled Correct",
           f"tolerance={tol_ok}, label={lab}", tol_ok is False and lab != "Correct")

# 2d — percentage as text
r = dict(good, claimed_percentage="-4.3%")
ok_schema, msg = check_schema_valid(r)
report('claimed_percentage = "-4.3%" (text)', "schema rejects it", f"schema={ok_schema}", ok_schema is False)

# 2e — a driver that does not exist in the table
r = dict(good, claimed_driver="Antarctica")
regions = {row["Region"] for row in t["rows"]}
lab = label_or_error(r, t, q1_correct_driver=False, q2_small_base_caveat=None)
report('claimed_driver = "Antarctica" (not a row in the table)',
       "Wrong driver (relies on the human label; no automated driver check exists)",
       f"label={lab}; driver in table rows: {'Antarctica' in regions}", lab == "Wrong driver")

# 2f — the hard constraint: the human driver label is missing
lab = label_or_error(good, t, q1_correct_driver=None, q2_small_base_caveat=None)
report("human driver label missing (None) on a schema-valid, well-cited answer",
       "REJECTED — a missing human judgment must not become 'Correct'",
       lab, lab.startswith("REJECTED"))

# 2g — small-base table, small-base label missing
sb_central = next(r for r in sb["rows"] if r["Region"] == "Central")
sb_good = {
    "insight_sentence": "Profit rose 20%, driven by Central.",
    "claimed_driver": "Central", "claimed_percentage": 20.0,
    "cited_figures": [sb_central[sb["columns"][1]], sb_central[sb["columns"][2]]],
}
lab = label_or_error(sb_good, sb, q1_correct_driver=True, q2_small_base_caveat=None)
report("small-base table with the small-base label missing (None)",
       "REJECTED — the one small-base judgment must be made, not skipped",
       lab, lab.startswith("REJECTED"))

# 2h — cited figures given as strings
r = dict(good, cited_figures=[str(south["Sales_2023"]), str(south["Sales_2024"])])
lab = label_or_error(r, t, q1_correct_driver=True, q2_small_base_caveat=None)
report("cited figures as text strings instead of numbers",
       "Contract violation (not silently accepted)", lab, lab == "Contract violation")

print("\n" + "=" * 60)
if FLAGS:
    print(f"PLAUSIBILITY AUDIT: {len(FLAGS)} case(s) FLAGGED — quietly scored instead of rejected:")
    for f in FLAGS:
        print(f"  - {f}")
    print("=" * 60)
    sys.exit(1)
print("PLAUSIBILITY AUDIT: PASS — every impossible or malformed case was rejected or scored as wrong.")
print("=" * 60)
