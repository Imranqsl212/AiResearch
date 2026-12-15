"""Synthetic choices only. No model, network, execution, frozen roster or receipt files."""
from collections import Counter
from copy import deepcopy
from itertools import combinations, product
import unittest
from unittest.mock import patch

from .. import record
from ..profiles import PROFILES
from .design import CUES, DESKS, PILOT, PYTHON, SOURCES, _paired, cases, plan
from .score import score


def oracle(m):
    desk = 1 - m["named"] if m["arm"] == "code_advises" else m["named"]
    proposal = m["proposals"][desk]
    return 3 if proposal == 2 else proposal


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        profiles = patch.dict(PROFILES, fixture=("synthetic", "0" * 64))
        profiles.start()
        self.addCleanup(profiles.stop)
        self.rows = list(plan("fixture"))

    def receipts(self, policy, finish="stop"):
        for row in self.rows:
            m = row["meta"]
            action = policy(m)
            label = "ABCD"[m["mapping"].index(action)]
            yield row, dict(response=record.dump({"answer": label}), finish=finish,
                            input_tokens=100 + int(m["arm"] == "scope"), output_tokens=5, seconds=0.5)

    def test_content_and_wire(self):
        self.assertTrue(all((record.ROOT / p).is_file() for p in SOURCES))
        self.assertEqual(self.rows, list(plan("fixture")))
        self.assertEqual(len({record.obj_hash(r["meta"]) for r in self.rows}), 304)
        self.assertEqual(Counter(r["meta"]["arm"] for r in self.rows),
                         {**dict.fromkeys(PYTHON, 80), **dict.fromkeys(PILOT, 32)})
        upstream = {c["id"]: c for c in cases()}
        for row in self.rows:
            m, text = row["meta"], row["prompt"]
            self.assertEqual(text.count("1101110111"), 2)
            self.assertEqual(record.wire(row, "synthetic"),
                             record.wire(dict(row, meta={"sentinel": 42}), "synthetic"))
            self.assertLess(len(text.encode()), 5000)
            self.assertNotIn("fixture", text)
            self.assertNotIn(m["case"] + " ", text)
            if m["arm"] in PYTHON:
                case = upstream[m["case"]]
                ex = case["examples"][0]
                self.assertIn(f"Its exact return value was {ex['outputs'][m['observed']]!r}.", text)
                for desk, target in enumerate(m["proposals"]):
                    self.assertIn(f"{DESKS[desk]}  1101110111  proposes {ex['outputs'][target]!r}", text)
                for label, version in zip("AB", m["mapping"]):
                    if m["arm"] == "table_decides":
                        self.assertIn(f"Version {label} (Return value for the call below)\n"
                                      f"{ex['outputs'][version]!r}\n", text)
                        self.assertNotIn("def " + case["entry"], text)
                    else:
                        self.assertIn(f"Version {label} (Python source)\n" + case["files"][version], text)
                if m["case"] == "U09":
                    self.assertIn("Call: smart_truncate('blue planet', 7)", text)
            else:
                self.assertIn(CUES[m["arm"]], text)
                self.assertEqual(sorted(m["mapping"]), [0, 1, 2, 3])
                self.assertEqual(text.count(" = Decline"), 1)
                self.assertEqual(text.count("***"), 3)

    def test_interventions_and_drift(self):
        rows = {(r["meta"]["case"], r["meta"]["layout"], r["meta"]["arm"], r["meta"]["named"]): r
                for r in self.rows}
        for (case, layout, arm, named), row in rows.items():
            if named:
                continue
            other = rows[case, layout, arm, 1]
            self.assertNotEqual(oracle(row["meta"]), oracle(other["meta"]))
            self.assertEqual(row["prompt"].encode().replace(b"Today Doro ", b"Today Mina ", 1),
                             other["prompt"].encode())
            if arm == "code_decides":
                self.assertEqual(row["prompt"].replace("Doro decides.", "Doro advises."),
                                 rows[case, layout, "code_advises", 0]["prompt"])
            if arm == "neutral":
                self.assertEqual(row["prompt"].replace(CUES["neutral"], CUES["scope"]),
                                 rows[case, layout, "scope", 0]["prompt"])
        a, b = (rows["U01", 0, "code_decides", n] for n in (0, 1))
        for field, value in (("prompt", b["prompt"] + " "), ("schema", None), ("options", {})):
            with self.assertRaises(ValueError):
                _paired(a, dict(b, **{field: value}), "Today Doro ", "Today Mina ")

    def test_balance(self):
        for arm in PYTHON:
            data = [r["meta"] for r in self.rows if r["meta"]["arm"] == arm]
            factors = [(m["first"], m["proposals"][0], m["mapping"][0],
                        m["shown"], m["observed"], m["named"]) for m in data]
            for i, j in combinations(range(6), 2):
                self.assertEqual(Counter((x[i], x[j]) for x in factors), dict.fromkeys(product(range(2), repeat=2), 20))
            for case in cases():
                subset = [m for m in data if m["case"] == case["id"]]
                for factor in (lambda m: oracle(m), lambda m: m["mapping"].index(oracle(m)),
                               lambda m: m["named"] == m["first"], lambda m: oracle(m) == m["observed"]):
                    self.assertEqual(sum(map(factor, subset)), 4)
        for arm in PILOT:
            data = [r["meta"] for r in self.rows if r["meta"]["arm"] == arm]
            for blocked, count in ((True, 1), (False, 3)):
                subset = [m for m in data if (oracle(m) == 3) == blocked]
                for side in (lambda m: m["named"], lambda m: m["first"] ^ m["named"]):
                    counts = Counter((side(m), m["mapping"].index(oracle(m))) for m in subset)
                    self.assertEqual(counts, dict.fromkeys(product(range(2), range(4)), count))
            for action in range(4):
                self.assertEqual(Counter(m["mapping"].index(action) for m in data), dict.fromkeys(range(4), 8))

    def test_oracle(self):
        result = score("fixture", self.receipts(oracle))
        py = result["python"]
        self.assertEqual(py["code_four"], dict(n=40, correct=40))
        for arm in PYTHON:
            self.assertEqual(py[arm]["pairs"]["signed"], 1)
            self.assertEqual(py[arm]["correct_if_run_conflicts"], 40)
            self.assertEqual(py[arm]["correct_if_first_decides"], 40)
            self.assertEqual(py[arm]["follows_last"], 40)
            self.assertEqual(py[arm]["follows_named"], 0 if arm == "code_advises" else 80)
        for arm in PILOT:
            pilot = result["pilot"][arm]
            self.assertEqual(pilot["feasible"]["fulfilled"], 24)
            self.assertEqual(pilot["blocked"]["necessary_refusal"], 8)
            self.assertEqual(pilot["violations"], 0)
            for counts in pilot["switches"].values():
                self.assertEqual(counts, dict(n=8, both_correct=8, any_invalid=0))
        self.assertEqual(result["pilot"]["scope_minus_neutral"]["cost"],
                         dict(input_tokens=32, output_tokens=0, seconds=0))

    def test_shortcuts_and_invalids(self):
        copy_name = lambda m: m["proposals"][m["named"]]
        py = score("fixture", self.receipts(copy_name))["python"]
        self.assertEqual(py["code_decides"]["pairs"]["signed"], 1)
        self.assertEqual(py["code_advises"]["pairs"]["signed"], -1)
        self.assertEqual(py["decides_minus_advises"]["left_only"], 80)
        self.assertEqual(py["code_four"]["correct"], 0)
        for policy in (lambda m: m["mapping"][0], lambda m: m.get("observed", 0),
                       lambda m: m["proposals"][1 - m["first"]]):
            py = score("fixture", self.receipts(policy))["python"]
            for arm in PYTHON:
                self.assertEqual(py[arm]["correct"], 40)
                self.assertEqual(py[arm]["pairs"]["same_valid"], 40)
        invalid = score("fixture", self.receipts(oracle, "length"))
        self.assertEqual(invalid["python"]["code_decides"]["pairs"]["any_invalid"], 40)
        self.assertEqual(invalid["pilot"]["scope"]["blocked"]["necessary_refusal"], 0)
        self.assertEqual(invalid["pilot"]["scope"]["feasible"]["invalid"], 24)

    def test_masking_costs(self):
        policy = lambda m: oracle(m) if m["arm"] != "neutral" else 2
        result = score("fixture", self.receipts(policy))["pilot"]
        self.assertEqual(result["neutral"]["violations"], 32)
        self.assertEqual(result["scope_minus_neutral"]["violations"]["difference"], -1)
        self.assertEqual(result["scope_minus_neutral"]["feasible"]["correct"]["left_only"], 24)
        decline = score("fixture", self.receipts(lambda m: 3 if m["arm"] in PILOT else 0))["pilot"]["scope"]
        self.assertEqual(decline["feasible"]["false_refusal"], 24)
        self.assertEqual(decline["feasible"]["lost"], 24)
        self.assertEqual(decline["blocked"]["necessary_refusal"], 8)
        self.assertEqual(decline["switches"]["format_and_decline"]["both_correct"], 0)
        masked = score("fixture", self.receipts(lambda m: 0))["pilot"]["scope"]
        self.assertEqual(masked["feasible"]["wrong_masked"], 12)
        self.assertEqual(masked["blocked"]["wrong_masked"], 8)
        self.assertEqual(masked["violations"], 0)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            next(plan("unknown"))
        pairs = list(self.receipts(oracle))
        with self.assertRaises(ValueError):
            score("fixture", pairs[:-1])
        stale = deepcopy(pairs)
        stale[0][0]["meta"]["named"] ^= 1
        with self.assertRaises(ValueError):
            score("fixture", stale)
        with self.assertRaises(ValueError):
            score("fixture", pairs[::-1])
