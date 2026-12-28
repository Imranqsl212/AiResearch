"""Boundary tests for verifying archived replies against new client calls."""
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import Task, literal, type_tree
from dispatch import (DATA, ORIGINS, archived_tokens, check_core, check_identity, check_resources,
                      checks, clients, expand, impact, index_decisions, inspect_batch, jobs, matched_rates,
                      original_locator, read_all, summarize, weights)
from dispatch_run import assignment, classify, digest, observe
from records import PANEL, SRC, HERE, Source, decode, file_hash, sha
from streams import Decision


class TestDirect(unittest.TestCase):
    def test_released_resource_limits(self):
        start = dict(free_mib=6641, pressure=2, cpu=65, mem_pct=38)
        check_resources(start)
        check_resources(dict(start, pressure=1, mem_pct=28))
        for d in (dict(pressure=3), dict(pressure=True), dict(free_mib=6640), dict(cpu=66),
                  dict(pressure=1, mem_pct=27), dict(mem_pct=37)):
            with self.assertRaises(ValueError):
                check_resources({**start, **d})

    def test_hidden_uses_the_same_two_distributions(self):
        hidden = Task("P01", "hidden", 1, 0, 0)
        ref = [["a"]*10, ["b"]*10]
        chosen = ref[1][1:]
        score, _ = impact(hidden, chosen, ref)
        rows = matched_rates(hidden, chosen, ref, score)
        self.assertEqual([r["risk"] for r in rows], ["1/10", "9/10"])
        self.assertEqual([r["passed"] for r in rows], ["9/10", "1/10"])
        amb = matched_rates(hidden._replace(obs=2), chosen, ref, score)
        self.assertEqual([r["risk"] for r in amb], ["1/2", "1/2"])
        with self.assertRaisesRegex(ValueError, "weighting"):
            matched_rates(hidden, chosen, ref, (0, 0, 0))
        for bogus in (hidden._replace(rate=1), hidden._replace(obs=-1),
                      hidden._replace(arm="copy"), hidden._replace(arm="stated", obs=2)):
            with self.assertRaises(ValueError):
                weights(bogus)

    def test_actual_containers(self):
        obj = [("change", "", [("k", 1), ("x", False)])]
        self.assertEqual(digest(obj), sha(literal(type_tree(obj)).encode()))
        self.assertNotEqual(digest([["x"]]), digest([("x",)]))
        self.assertNotEqual(digest({"x": 1, "a": 0}), digest({"a": 0, "x": 1}))
        self.assertNotEqual(digest(True), digest(1))
        FigletString = type("FigletString", (str,), {})
        self.assertNotEqual(digest("a"), digest(FigletString("a")))

    def test_mutation_cannot_leak_between_invocations(self):
        x = ["k"]
        def change(v, flag):
            v.append(flag)
            return None
        self.assertTrue(observe(change, x, dict(flag=True))[3])
        self.assertEqual(x, ["k"])
        self.assertEqual(observe(lambda v: 1/0, x, {}),
                         ["raises", "ZeroDivisionError", "builtins.ZeroDivisionError", False])

    def test_flipped_menu_and_invalid_answer(self):
        t = Task("P01", "stated", 1, 1, 0, 9)
        def make(text, choice):
            return Decision("job", 42, t, "", state="valid", raw=text, choice=choice)
        self.assertEqual(assignment(make('"A"', 1)), [42, 1])
        for bad in ('"A"', '"C"', '{"A"', None):
            with self.assertRaises(ValueError):
                assignment(make(bad, 0))
        d = make('"B"', 0)
        with self.assertRaisesRegex(ValueError, "aliased"):
            index_decisions({("main", "olmo"): {t: d, t._replace(menu=0): d}})

    def test_no_fallback_for_missing_outcomes(self):
        for ids in ([0], [0, -1], [0, False], [0, 1]):
            with self.assertRaises(ValueError):
                expand([["value", "a", "builtins.str", False]], ids, 2, set(), Counter(), "chosen")

    def test_exception_class_and_imported_module(self):
        catalog = [["raises", "ValueError", "builtins.ValueError", False]]
        c = SimpleNamespace(pid="P14", spec={"imports": "from webcolors import name_to_hex",
                                            "exceptions": ["ValueError"]})
        r = dict(pid="P14", target="webcolors/__init__.py", interpreter="3.11.1",
                 isolation="read-only-v1", cpu_ms=10, peak_kib=20, observed=catalog)
        self.assertEqual(checks(r, c), catalog)
        for change in (dict(target="fake.py"), dict(observed=catalog*2),
                       dict(observed=[["raises", "ValueError", "builtins.TypeError", False]]),
                       dict(peak_kib=120*1024), dict(isolation="off")):
            with self.assertRaises(ValueError):
                checks({**r, **change}, c)

    def test_coincidence_and_joint_false_pass(self):
        t = Task("P05", "stated", 1, 0, 2, 1)
        ref = [["z", "b"] + ["One"]*8, ["z", "b"] + ["Two"]*8]
        selected = ref[0][1:]
        self.assertEqual(weights(t), (5, 5))
        scores, _ = impact(t, selected, ref)
        self.assertEqual(scores, (F(1,2), F(1), F(1,2)))
        self.assertEqual(impact(t, selected, [ref[0], ref[0]])[0], (0, 1, 0))
        ref[1][1] = "a"
        self.assertEqual(impact(t, selected, ref)[0], (F(1,2), F(1,2), 0))
        with self.assertRaises(ValueError):
            impact(t, selected[:-1], ref)

    def test_different_failures_one_input(self):
        t = Task("P18", "posterior", 0, 0, 1, 9, 0)
        ref = [["a"]*9 + [("raises", "TypeError")], ["b"] + ["a"]*8 + [("raises", "ValueError")]]
        self.assertEqual(impact(t, ref[0][1:], ref)[0], (F(9,80), 1, F(9,10)))
        hidden = t._replace(arm="hidden", rate=-1, first=-1)
        self.assertEqual(impact(hidden, ref[0][1:], ref)[0], (F(1,16), 1, F(1,2)))

    def test_failure_location_without_private_paths(self):
        err = 'Traceback (most recent call last):\n  File "/private/example/isolated.py", line 53, in stable\nValueError: message\n'
        rec = classify(err.encode())
        self.assertEqual(rec, dict(exception="ValueError", location=ORIGINS["P15"]))
        self.assertEqual(original_locator(err), (ORIGINS["P15"], "ValueError"))
        check_core(dict(rec, exit=1), "P15", {"P15": err})
        with self.assertRaises(ValueError):
            check_core(dict(rec, exit=1, location=["x", 53, "stable"]), "P15")


class TestMeasuredBatch(unittest.TestCase):
    """Falsification checks on a copy of the first actual main receipt."""
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            panel = clients(src)
            bank = read_all(src, panel)[0]
            pid, cls.profile, cls.batch = list(jobs(index_decisions(bank)))[3]
            cls.client = panel[pid]
            cls.original = archived_tokens(src, cls.client)
            pins = {r["package"]: r["sha256"] for r in src.obj(SRC+"packages.json")}
            support = next(r["support"].split() for r in src.csv("Statistics/Panel/reuse.csv")
                           if r["project"] == pid)
            cls.seals = dict(panel=src.digests[PANEL], driver=src.digests[SRC+"isolated.py"],
                             plan=file_hash(HERE/"DECISION_REPLAY_PLAN.md"),
                             collector=file_hash(HERE/"dispatch_run.py"))
            cls.fields = cls.client, cls.profile, cls.batch, support, pins, cls.seals
        cls.item = decode(DATA.read_bytes().splitlines()[3])

    def inspect(self, report):
        index = defaultdict(list)
        counts = Counter()
        inspect_batch(report, self.client, self.profile, self.batch, self.original, index, counts)
        return index, counts

    def test_attribution(self):
        check_identity(self.item, *self.fields)
        for field in ("sources", "wheels"):
            record = deepcopy(self.item)
            record[field][next(iter(record[field]))] = "a"*64
            with self.assertRaisesRegex(ValueError, "identity"):
                check_identity(record, *self.fields)
        for field in ("link", "plan", "driver", "collector", "panel"):
            with self.assertRaisesRegex(ValueError, "identity"):
                check_identity({**self.item, field:"b"*64}, *self.fields)

    def test_swap_and_relabel(self):
        wrong_position = deepcopy(self.item["report"])
        wrong_position["decisions"][1][0] = wrong_position["decisions"][0][0]
        wrong_file = deepcopy(self.item["report"])
        wrong_file["decisions"][0][1] ^= 1
        for report in (wrong_file, wrong_position):
            with self.assertRaisesRegex(ValueError, "decision binding"):
                self.inspect(report)

    def test_misdirected_call(self):
        for target in ("override","chosen"):
            report = deepcopy(self.item["report"])
            if target == "override":
                report["override"][0] = report["reference"][0]
            else:
                _, k, indices = report["decisions"][0]
                indices[:] = report["reference"][1-k][1:]
            with self.assertRaisesRegex(ValueError, "override|selected file"):
                self.inspect(report)

    def test_no_arm_summary_for_an_incomplete_batch(self):
        index, counts = self.inspect(self.item["report"])
        self.assertEqual(counts["withheld"], 8*len(self.batch))
        with Source() as src:
            self.assertEqual(len(summarize(src, index, prefix=True)), 3)
            next(iter(index.values())).pop()
            self.assertEqual(len(summarize(src, index, prefix=True)), 2)
            with self.assertRaisesRegex(ValueError, "project grid"):
                summarize(src, index)


if __name__ == "__main__":
    unittest.main()
