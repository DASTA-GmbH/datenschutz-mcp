"""Small independent checks for interval scoring and the frozen corpus."""

import unittest

from score import Path, generate, json, report, score_one, verify


class TestStudy(unittest.TestCase):
    def test_scoring(self):
        c = {"text": "x Ana y", "expected": [{"start": 2, "end": 5, "kind": "PERSON"}]}
        for pred, totals in [
            ([[2, 5]], (1, 0, 0, 1)),
            ([[1, 5]], (0, 1, 1, 1)),
            ([[2, 4]], (0, 1, 1, 0)),
            ([[2, 3], [3, 5]], (0, 2, 1, 1)),
            ([], (0, 0, 1, 0)),
        ]:
            row = score_one(c, pred)
            self.assertEqual(
                tuple(row[x] for x in ("tp", "fp", "fn", "covered")), totals
            )
        c["expected"] = []
        self.assertEqual(score_one(c, [[2, 3]])["control_alerts"], 1)
        self.assertEqual(score_one(c, [])["exact_texts"], 1)

    def test_corpus(self):
        cases = list(map(json.loads, Path("cases.jsonl").read_text().splitlines()))
        verify(cases)
        self.assertEqual(len({c["group"] for c in cases}), 5)
        for c in cases:
            for x in c["expected"]:
                if x["kind"] == "EMAIL":
                    self.assertIn(
                        x["value"].split("@")[-1],
                        ["example.com", "example.org", "example.net"],
                    )
                if x["kind"] == "PHONE":
                    digits = "".join(
                        k for k in x["value"].replace("+49", "0") if k.isdigit()
                    )
                    self.assertIn(
                        digits[:-3],
                        ["03023125", "06990009", "04066969", "02214710", "08999998"],
                    )

    def test_recount(self):
        cases = list(generate())
        results = json.loads(Path("results.json").read_text())
        for name, p in json.loads(Path("predictions.json").read_text()).items():
            self.assertEqual(results[name], report(cases, p))
            gold = {
                (i, s["start"], s["end"])
                for i, c in enumerate(cases)
                for s in c["expected"]
            }
            found = {(i, a, b) for i, spans in enumerate(p) for a, b in spans}
            t = results[name]["total"]
            self.assertEqual(
                (len(gold & found), len(found - gold), len(gold - found)),
                (t["tp"], t["fp"], t["fn"]),
            )
            self.assertEqual(len(gold), 900)
            self.assertEqual(sum(results[name]["paired_exact_texts"].values()), 250)


if __name__ == "__main__":
    unittest.main()
