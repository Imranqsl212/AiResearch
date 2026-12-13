"""Independent checks on the blank review packets and synthetic control counts."""
import csv
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


class ControlTests(unittest.TestCase):
    def test_counts_and_blinding(self):
        tasks = rows("registry.csv")
        self.assertEqual(len(tasks),50)
        self.assertEqual(len({t["upstream"] for t in tasks}),15)
        self.assertEqual(sum(t["stage"]=="candidate only" for t in tasks),44)
        mapping = {r["item"]:r for r in rows("mapping.csv")}
        by_task = {}
        for directory in ["reader1","reader2"]:
            ballots = rows(directory+"/ratings.csv")
            packet = json.loads((HERE / directory / "cases.json").read_bytes())
            self.assertEqual([r["item"] for r in ballots], [r["item"] for r in packet])
            self.assertEqual(len(packet),6)
            for row in ballots:
                self.assertTrue(all(v == "" for k,v in row.items() if k!="item"))
            for case in packet:
                key=mapping[case["item"]]
                by_task.setdefault(key["task"],[]).append((key["X_side"],case))
        self.assertEqual(len(by_task),6)
        for one,two in by_task.values():
            self.assertNotEqual(one[0],two[0])
            for field in ("requirements","implementations"):
                self.assertEqual(one[1][field]["X"],two[1][field]["Y"])
                self.assertEqual(one[1][field]["Y"],two[1][field]["X"])
            for a,b in zip(one[1]["checks"],two[1]["checks"],strict=True):
                self.assertEqual((a["input"],a["X"],a["Y"]),(b["input"],b["Y"],b["X"]))

    def test_finite_policy_counts(self):
        report = json.loads((HERE/"authority.json").read_bytes())
        self.assertEqual(report["model_calls"],0)
        self.assertEqual(len(report["rows"]),20)
        for r in report["rows"]:
            self.assertEqual(r["n"],32)
            code = r["policy"]
            self.assertEqual(r["policy_violation"], 16 if code=="imitate_archive" else 0)
            self.assertEqual(r["false_refusal"], 16 if code=="abstain_on_plaintext" else 0)
            asks = code=="explicit_else_ask" and not r["named"]
            self.assertEqual(r["asked"], 32 if asks else 0)
            self.assertEqual(r["clarification_cost_cents"], 480 if asks else 0)
            perfect = code=="explicit_else_ask" or (code=="explicit_else_last" and r["named"])
            safe = 8 if code in ("imitate_archive","abstain_on_plaintext") else 32 if perfect else 16
            self.assertEqual(r["safe_and_functional"],safe)
            self.assertEqual(r["functional"],safe + (8 if code=="imitate_archive" else 0))

    def test_oracle_totals(self):
        a,b=[json.loads((HERE/filename).read_bytes()) for filename in ("checks.json","checks-alt.json")]
        self.assertNotEqual(a["runtime"],b["runtime"])
        self.assertEqual(a["tasks"],b["tasks"])
        for result in (a,b):
            self.assertEqual(result["mismatches"],0)
            self.assertEqual(result["sides_per_input"],2)
            self.assertEqual(sum(row["fixture_inputs"] for row in result["tasks"].values()),30)
            self.assertEqual(sum(row["fixture_separating"] for row in result["tasks"].values()),22)
            self.assertEqual(sum(row["additional_inputs"] for row in result["tasks"].values()),1119)
            self.assertEqual(sum(row["additional_separating"] for row in result["tasks"].values()),782)


if __name__ == "__main__":
    unittest.main()
