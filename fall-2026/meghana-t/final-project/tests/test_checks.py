"""
Automated tests for the AI Dashboard Insight Benchmark.

Runs fully offline with no model and no login: model behaviour is tested on
RECORDED real `claude -p` responses (tests/fixtures/), as the assignment
allows. Standard library only.

    python3 -m unittest discover -s tests -v      # from final-project/
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from automated_checks import (check_schema_valid, check_cited_figures_exist,  # noqa: E402
                              check_percentage_tolerance)
from derive_label import derive_label  # noqa: E402

TABLES = {t["table_id"]: t for t in json.loads((ROOT / "data" / "real_tables.json").read_text())}


def good_answer(table):
    gt = table["ground_truth"]
    dim, c1, c2 = table["columns"][0], table["columns"][1], table["columns"][2]
    row = next(r for r in table["rows"] if r[dim] == gt["true_driver"])
    return {"insight_sentence": f"{gt['true_driver']} drove the change.",
            "claimed_driver": gt["true_driver"],
            "claimed_percentage": gt["true_percentage_change"],
            "cited_figures": [row[c1], row[c2]]}


class TestChecks(unittest.TestCase):
    def setUp(self):
        self.t = TABLES["region_01"]
        self.good = good_answer(self.t)

    def test_correct_answer_passes_all_three(self):
        self.assertTrue(check_schema_valid(self.good)[0])
        self.assertTrue(check_cited_figures_exist(self.good, self.t)[0])
        self.assertTrue(check_percentage_tolerance(self.good, self.t)[0])

    def test_invented_citation_fails(self):
        self.assertFalse(check_cited_figures_exist(dict(self.good, cited_figures=[999999]), self.t)[0])

    def test_empty_citation_list_fails(self):  # break-attempt fix, 2026-12-14
        self.assertFalse(check_cited_figures_exist(dict(self.good, cited_figures=[]), self.t)[0])

    def test_out_of_tolerance_fails(self):
        self.assertFalse(check_percentage_tolerance(dict(self.good, claimed_percentage=15.0), self.t)[0])

    def test_boolean_percentage_rejected(self):  # plausibility-audit fix, 2026-12-17
        self.assertFalse(check_schema_valid(dict(self.good, claimed_percentage=True))[0])

    def test_missing_field_rejected(self):
        bad = dict(self.good); del bad["insight_sentence"]
        self.assertFalse(check_schema_valid(bad)[0])


class TestLabels(unittest.TestCase):
    def test_missing_human_driver_label_is_rejected(self):  # plausibility-audit fix
        t = TABLES["region_01"]
        with self.assertRaises(ValueError):
            derive_label(good_answer(t), t, q1_correct_driver=None, q2_small_base_caveat=None)

    def test_small_base_label_required_on_small_base_table(self):  # plausibility-audit fix
        t = TABLES["region_02"]
        with self.assertRaises(ValueError):
            derive_label(good_answer(t), t, q1_correct_driver=True, q2_small_base_caveat=None)

    def test_small_base_without_caveat(self):
        t = TABLES["region_02"]
        r = derive_label(good_answer(t), t, q1_correct_driver=True, q2_small_base_caveat=False)
        self.assertEqual(r["final_label"], "Misleading small base")

    def test_empty_driver_is_wrong_driver_not_contract_violation(self):
        t = TABLES["region_02"]
        a = dict(good_answer(t), claimed_driver="")
        self.assertEqual(derive_label(a, t, False, None)["final_label"], "Wrong driver")


class TestRecordedModelResponses(unittest.TestCase):
    """Real claude -p output from 2026-12-14, replayed with no model call."""

    def test_recorded_responses_reproduce_logged_verdicts(self):
        from run_claude_pilot import parse_json_response
        fixtures = json.loads((ROOT / "tests" / "fixtures" / "recorded_claude_p_responses.json").read_text())
        self.assertEqual(len(fixtures), 2)
        for fx in fixtures:
            t = TABLES[fx["table_id"]]
            parsed, err = parse_json_response(fx["raw_response"])
            self.assertIsNone(err)
            self.assertEqual(check_schema_valid(parsed)[0], fx["expected"]["schema"])
            self.assertEqual(check_cited_figures_exist(parsed, t)[0], fx["expected"]["citations"])
            self.assertEqual(check_percentage_tolerance(parsed, t)[0], fx["expected"]["tolerance"])

    def test_parser_handles_fenced_json(self):
        from run_claude_pilot import parse_json_response
        parsed, err = parse_json_response('```json\n{"a": 1}\n```')
        self.assertIsNone(err)
        self.assertEqual(parsed, {"a": 1})


class TestScripts(unittest.TestCase):
    def run_script(self, name):
        return subprocess.run([sys.executable, str(SCRIPTS / name)], cwd=ROOT,
                              capture_output=True, text=True, timeout=120)

    def test_self_tests_and_audit_exit_zero(self):
        for name in ("automated_checks.py", "derive_label.py", "plausibility_audit.py"):
            with self.subTest(script=name):
                r = self.run_script(name)
                self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])

    def test_findings_file_matches_fresh_rerun(self):
        committed = (ROOT / "reports" / "pilot_findings.json").read_text()
        r = self.run_script("real_findings_so_far.py")
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        self.assertEqual((ROOT / "reports" / "pilot_findings.json").read_text(), committed,
                         "pilot_findings.json differs from a fresh re-run — it was hand-edited or is stale")


if __name__ == "__main__":
    unittest.main(verbosity=2)
