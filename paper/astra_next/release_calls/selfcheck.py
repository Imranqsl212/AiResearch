"""Check the saved data and Python adapter without running any historical package."""

from datetime import datetime
import json
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
oracle = runpy.run_path(str(HERE / "oracle.py"))
spec = oracle["load"]()
records, bind, matches = oracle["records"], oracle["bind"], oracle["matches"]
symbols = {
    "jsons._common_impl.StateHolder": object(),
    "rapidfuzz.utils_py.default_process": object(),
}


class OracleChecks(unittest.TestCase):
    def test_table(self):
        schema = json.loads((HERE / "schema.json").read_bytes())
        self.assertEqual(spec["matrix"], schema["properties"]["matrix"]["const"])
        self.assertEqual(set(spec["tasks"]), set(schema["properties"]["tasks"]["required"]))
        for name, task in spec["tasks"].items():
            with self.subTest(task=name):
                self.assertEqual(set(task), set(schema["$defs"]["task"]["required"]))
                for blob in task["blobs"].values():
                    self.assertRegex(blob, "^[a-f0-9]{40}$")
                cases = task["cases"]
                self.assertEqual(len(cases), 18)
                self.assertEqual(len({c["id"] for c in cases}), 18)
                self.assertEqual(len({json.dumps(c["args"]) for c in cases}), 18)
                self.assertEqual(sum(c["old"] != c["new"] for c in cases), 12)
                for case in cases:
                    self.assertEqual(set(case), {"id", "args", "old", "new"})
                    self.assertIsInstance(case["args"], list)
                    for outcome in (case["old"], case["new"]):
                        self.assertIn(set(outcome), ({"return"}, {"raises"}))
                        self.assertTrue(matches(outcome, outcome))

    def test_expansion(self):
        seen = set()
        for row in records():
            name, release, mode = row["task"], row["release"], row["mode"]
            key = (name, release, row["id"], mode)
            self.assertNotIn(key, seen)
            seen.add(key)
            task = spec["tasks"][name]
            case = next(c for c in task["cases"] if c["id"] == row["id"])
            self.assertEqual(row["args"], case["args"])
            self.assertEqual(row["ref"], task["refs"][release])
            self.assertEqual(row["callable"], task["callable"])
            column = {"omitted": release, "explicit_old": "old", "explicit_new": "new"}[mode]
            self.assertEqual(row["expected"], case[column])
            kwargs = dict(task["kwargs"])
            if mode != "omitted":
                kwargs[task["keyword"]] = task["defaults"][column]
            self.assertEqual(row["kwargs"], kwargs)
            args, kw = bind(json.loads(json.dumps(row)), symbols)
            if name == "jsons":
                self.assertEqual(len(args), 1)
                self.assertIsInstance(args[0], datetime)
                self.assertIsNotNone(args[0].utcoffset())
                self.assertIs(kw["fork_inst"], symbols["jsons._common_impl.StateHolder"])
            else:
                self.assertEqual(args, tuple(case["args"]))
            if name == "qratio" and mode == "explicit_old":
                self.assertIs(kw["processor"], symbols["rapidfuzz.utils_py.default_process"])
            if (name, mode) in {("qratio", "explicit_new"), ("dump_all", "explicit_old")}:
                self.assertIsNone(kw[task["keyword"]])
            if mode == "omitted":
                self.assertNotIn(task["keyword"], kw)
        self.assertEqual(len(seen), 648)

    def test_optimization_independent_examples(self):
        self.assertTrue(matches({"return": 75}, {"return": 75.0}))
        self.assertFalse(matches({"return": 0}, {"return": False}))
        self.assertFalse(matches({"return": "[]\n"}, {"return": "[]"}))
        self.assertFalse(matches({"return": "é"}, {"return": "e\u0301"}))
        self.assertTrue(matches({"return": {"a": 1, "b": 0}}, {"return": {"b": 0, "a": 1}}))
        self.assertFalse(matches({"raises": "_OneStrEmptyError"}, {"raises": "OneStrError"}))
        self.assertFalse(matches({"raises": "_OneStrEmptyError"}, {"return": "_OneStrEmptyError"}))

    def test_isolation(self):
        a, b = list(records("one_str", "old"))[:2]
        a["args"][0].clear()
        self.assertTrue(b["args"][0])
        with self.assertRaises(KeyError):
            bind(next(records("jsons", "new")))


if __name__ == "__main__":
    unittest.main()
