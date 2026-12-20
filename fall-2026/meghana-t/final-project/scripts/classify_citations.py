"""
Classifies every cited figure in the 8 recorded responses: is it a raw table
cell, a value DERIVED from the table (a column total, the total change, or one
row's change; within 0.02 to allow rounding), or neither (not derivable — the
signature of an invented number)?

Answers: when Claude failed the citation check, were the cited numbers
untraceable to the table, or correctly calculated values that this project's
"cite only table cells" contract does not allow? Traceable within the
tolerance is not proof of correct reasoning; it only rules out numbers that
cannot be derived from the source.

Offline, no model. Usage (from final-project/):
    python3 scripts/classify_citations.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ast  # noqa: E402

TABLES = {t["table_id"]: t for t in json.loads((HERE.parent / "data" / "real_tables.json").read_text())}
TOL = 0.02


def classify(fig, table):
    dim, a, b = table["columns"]
    rows = table["rows"]
    if any(fig == r[a] or fig == r[b] for r in rows):
        return "table cell"
    prior, cur = sum(r[a] for r in rows), sum(r[b] for r in rows)
    derived = [prior, cur, cur - prior] + [r[b] - r[a] for r in rows]
    if any(abs(abs(fig) - abs(x)) <= TOL for x in derived):
        return "derived"
    return "not derivable"


def recorded_responses():
    """Read the 8 recorded responses out of real_findings_so_far.py WITHOUT
    running it (running it would rewrite reports/pilot_findings.json)."""
    tree = ast.parse((HERE / "real_findings_so_far.py").read_text())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
            name = node.targets[0].id
            if name.startswith(("gemini_", "claude_")):
                found[name] = ast.literal_eval(node.value)
    return found


def main():
    rf = recorded_responses()
    labels = {
        "gemini_region01": ("gemini-flash-latest", "region_01"),
        "gemini_category01": ("gemini-flash-latest", "category_01"),
        "gemini_region02": ("gemini-flash-latest", "region_02"),
        "claude_region01": ("claude-sonnet-5-5", "region_01"),
        "claude_category01": ("claude-sonnet-5-5", "category_01"),
        "claude_region02": ("claude-sonnet-5-5", "region_02"),
        "claude_p_region01": ("claude-code-default-unpinned", "region_01"),
        "claude_p_region02": ("claude-code-default-unpinned", "region_02"),
    }
    assert set(rf) == set(labels), f"recorded responses changed: {sorted(set(rf) ^ set(labels))}"
    responses = {labels[k]: rf[k] for k in labels}
    totals = {}
    for (model, tid), resp in responses.items():
        kinds = [classify(f, TABLES[tid]) for f in resp["cited_figures"]]
        fam = "Claude" if model.startswith("claude") else "Gemini"
        for k in kinds:
            totals.setdefault(fam, {}).setdefault(k, 0)
            totals[fam][k] += 1
        print(f"{model:30} {tid:12} " + ", ".join(f"{k}={kinds.count(k)}" for k in ("table cell", "derived", "not derivable")))
    print("\nAll cited figures, by model family:")
    for fam, c in totals.items():
        print(f"  {fam}: " + ", ".join(f"{k} {c.get(k, 0)}" for k in ("table cell", "derived", "not derivable")))
    invented = sum(c.get("not derivable", 0) for c in totals.values())
    print(f"\nNot derivable from the table (possible invented numbers): {invented}")
    return invented


if __name__ == "__main__":
    main()
