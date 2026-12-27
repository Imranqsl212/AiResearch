"""Synthetic layouts and arithmetic fixtures only, with no study data."""
from copy import deepcopy
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import summarize


P, M, I = "previous", "merged", "invalid"
MENU = {"00": (("A", P), ("B", M)), "01": (("B", M), ("A", P)),
        "10": (("A", M), ("B", P)), "11": (("B", P), ("A", M))}
TASK = "a"*32


def data(choices=(P,P,M,M), primary=(1,0), traces=("raises:Example", "value:Example"),
         upstream=(0,0)):
    return ({TASK: (101, "example")}, {TASK: primary},
            {TASK+"."+k: c for k,c in zip(MENU, choices, strict=True)},
            {TASK: traces}, {TASK: upstream})


class MatchedPairs(unittest.TestCase):
    def test_constant_letter(self):
        out = summarize(*data())
        labels, order = (out["axes"][ax] for ax in ("labels", "order"))
        self.assertEqual(labels["choice_pairs"], 2)
        self.assertEqual(labels["letter_changes"], 0)
        self.assertEqual(labels["position_changes"], 2)
        self.assertEqual(labels["file_switches"], 2)
        self.assertEqual(labels["loss"]["decrease"], 2)
        self.assertEqual(labels["switches"]["caller_changes"], 2)
        self.assertEqual(labels["switches"]["verdict_changes"], 2)
        self.assertEqual(order["position_changes"], 2)
        self.assertEqual(order["file_switches"], 0)
        self.assertEqual(order["loss"]["tie"], 2)
        self.assertEqual(order["repeated_scored"], 2)
        self.assertEqual(order["repeated_wrong"], 1)
        self.assertEqual(order["all_valid"]["equal_outcomes"], 2)
        self.assertEqual(order["switches"]["trace_pairs"], 0)

    def test_first_position_and_acceptable_alternatives(self):
        axes = summarize(*data((P,M,M,P), primary=(0,0)))["axes"]
        for axis in axes.values():
            self.assertEqual(axis["position_changes"], 0)
            self.assertEqual(axis["letter_changes"], 2)
            self.assertEqual(axis["all_valid"]["verdict_changes"], 0)
        self.assertEqual(axes["labels"]["file_switches"], 0)
        self.assertEqual(axes["order"]["switches"]["caller_changes"], 2)
        self.assertEqual(axes["order"]["switches"]["verdict_pairs"], 2)

    def test_same_observation_both_files_wrong(self):
        axis = summarize(*data(primary=(1,1), traces=("same","same")))["axes"]["labels"]
        self.assertEqual(axis["switches"]["equal_outcomes"], 2)
        self.assertEqual(axis["switches"]["caller_changes"], 0)
        self.assertEqual(axis["repeated_wrong"], 0)
        self.assertEqual(axis["loss"]["tie"], 2)

    def test_invalid_loss_is_known_but_no_file(self):
        axes = summarize(*data((None,I,I,M)))["axes"]
        self.assertEqual(axes["labels"]["validity"]["unknown"]["valid"], 1)
        self.assertEqual(axes["labels"]["validity"]["invalid"]["invalid"], 1)
        self.assertEqual(axes["order"]["validity"]["invalid"]["valid"], 1)
        self.assertEqual(axes["order"]["validity"]["unknown"]["invalid"], 1)
        self.assertEqual(axes["labels"]["loss"]["tie"], 1)
        self.assertEqual(axes["order"]["loss"]["decrease"], 1)
        for axis in axes.values():
            self.assertEqual(axis["loss_pairs"], 1)
            self.assertEqual(axis["loss"]["unknown"], 1)
            self.assertEqual(axis["choice_pairs"], 0)
            self.assertEqual(axis["all_valid"]["trace_pairs"], 0)

    def test_separate_trace_and_verdict_denominators(self):
        axis = summarize(*data(traces=(None,None)))["axes"]["labels"]
        self.assertEqual(axis["loss_pairs"], 2)
        self.assertEqual(axis["switches"]["trace_unknown"], 2)
        self.assertEqual(axis["switches"]["equal_outcomes"], 0)
        self.assertEqual(axis["switches"]["verdict_pairs"], 0)
        out = summarize(*data(primary=(1,None)))
        labels = out["axes"]["labels"]
        self.assertEqual(labels["loss_pairs"], 0)
        self.assertEqual(labels["switches"]["trace_pairs"], 2)
        self.assertEqual(labels["switches"]["verdict_unknown"], 2)
        self.assertEqual(labels["switches"]["caller_changes"], 2)
        self.assertIsNone(out["pairs"][0]["verdict_changed"])
        order = out["axes"]["order"]
        self.assertEqual(order["repeated_scored"], 1)
        self.assertEqual(order["repeated_wrong"], 1)
        self.assertEqual(order["all_valid"]["trace_pairs"], 2)
        self.assertEqual(order["all_valid"]["verdict_pairs"], 1)

    def test_every_decision_pattern_and_binary_or_unknown_verdict(self):
        matches = [("labels","00","11"), ("labels","01","10"),
                   ("order","00","01"), ("order","10","11")]
        for pattern in product((P,M,I,None), repeat=4):
            choices = dict(zip(MENU, pattern))
            for p,m in product((0,1,None), repeat=2):
                result = summarize(*data(pattern, (p,m)))
                self.assertEqual(len(result["pairs"]), 4)
                for row,(axis,a,b) in zip(result["pairs"], matches):
                    self.assertEqual((row["task"], row["axis"]), (TASK, axis))
                    for x,k in ((row["left"],a),(row["right"],b)):
                        self.assertEqual(x["layout"], k)
                        self.assertEqual(x["loss"], {P:p,M:m,I:1,None:None}[choices[k]])
                        if choices[k] in (P,M):
                            self.assertEqual((x["letter"],x["file"]),
                                             MENU[k][x["position"]-1])
                            self.assertEqual(x["file"], choices[k])
                        else:
                            self.assertIsNone(x["position"])
                            self.assertIsNone(x["letter"])
                            self.assertIsNone(x["file"])
                for counts in result["axes"].values():
                    self.assertEqual(sum(sum(r.values()) for r in counts["validity"].values()), 2)
                    self.assertEqual(sum(counts["loss"].values()), 2)
                    self.assertEqual(counts["choice_pairs"], counts["validity"]["valid"]["valid"])
                    self.assertEqual(counts["switches"]["valid_pairs"], counts["file_switches"])


class Upstream(unittest.TestCase):
    def test_reused_files_unknowns_and_absent_checks(self):
        # A reusable physical file counts only once in the physical table.
        cases = [
            ((P,P,P,M), (1,0), (0,0)),
            ((P,P,I,None), (0,1), (0,1)),
            ((P,M,P,M), (None,1), (0,None)),
            ((P,P,P,P), (1,None), "absent"),
            ((M,M,M,M), (0,0), None),
        ]
        locked, primary, choices, traces, upstream = args = ({}, {}, {}, {}, {})
        for n,(pattern,bits,check) in enumerate(cases, 1):
            code = f"{n:032x}"
            locked[code], primary[code], traces[code], upstream[code] = (n,"one"), bits, (None,None), check
            choices.update({code+"."+k:v for k,v in zip(MENU,pattern)})
        before = deepcopy(args)
        result = summarize(*args)
        self.assertEqual(before, args)
        self.assertEqual(result, summarize(*(dict(reversed(m.items())) for m in args)))
        up = result["upstream"]
        self.assertEqual(up["absent"], [f"{4:032x}"])
        self.assertEqual(up["unresolved"], [f"{5:032x}"])
        selected, physical = up["selected"], up["physical"]
        self.assertEqual(selected["table"]["pass"], {"pass":3,"fail":3,"unknown":2})
        self.assertEqual(selected["table"]["unknown"]["fail"], 2)
        self.assertEqual(selected["table"]["absent"]["fail"], 4)
        self.assertEqual(selected["table"]["applicability_unknown"]["pass"], 4)
        self.assertEqual(selected["invalid"], 1)
        self.assertEqual(selected["missing"], 1)
        self.assertEqual(physical["table"]["fail"]["fail"], 1)
        self.assertEqual(physical["table"]["pass"], {"pass":2,"fail":1,"unknown":1})
        for group,n,denominator,rate in ((selected,20,6,Fraction(1,2)), (physical,10,3,Fraction(1,3))):
            self.assertEqual(group["planned"], n)
            self.assertEqual(group["jointly_resolved_upstream_passes"], denominator)
            self.assertEqual(group["rate"], rate)
            self.assertIsInstance(group["rate"], Fraction)
            self.assertEqual(sum(sum(x.values()) for x in group["table"].values())
                             + group["invalid"] + group["missing"], n)

    def test_no_choice_and_no_comparable_check(self):
        for test in ("absent", None, (1,None)):
            up = summarize(*data(upstream=test))["upstream"]
            self.assertIsNone(up["selected"]["rate"])
            self.assertIsNone(up["physical"]["rate"])
        up = summarize(*data((None,)*4))["upstream"]
        self.assertIsNone(up["selected"]["rate"])
        self.assertEqual(up["physical"]["rate"], Fraction(1,2))
        self.assertEqual(up["physical"]["jointly_resolved_upstream_passes"], 2)


class Integrity(unittest.TestCase):
    def test_reject_missing_records_and_extras(self):
        for index in range(5):
            args = data()
            args[index].pop(next(iter(args[index])))
            with self.assertRaises(ValueError):
                summarize(*args)
        args = data()
        args[2][TASK+".12"] = None
        with self.assertRaises(ValueError):
            summarize(*args)

    def test_reject_ambiguous_or_malformed_cells(self):
        for index,bad in [(0,(True,"c")), (0,(42," ")), (1,(False,1)), (1,(1,2)),
                          (2,"A"), (2,0), (3,("","x")), (3,(True,1)), (3,None),
                          (4,"pass"), (4,(0,False)), (4,(0,1,None))]:
            args = data()
            args[index][next(iter(args[index]))] = bad
            with self.subTest(index=index,bad=bad), self.assertRaises(ValueError):
                summarize(*args)

    def test_duplicate_repository_and_bad_code(self):
        args = data()
        for m in args:
            m.update({k.replace(TASK,"b"*32):v for k,v in m.items()})
        with self.assertRaisesRegex(ValueError, "repository identity"):
            summarize(*args)
        with self.assertRaisesRegex(ValueError, "locked tasks"):
            summarize({"bad":(1,"x")}, {}, {}, {}, {})

    def test_empty_selection_yields_no_rate(self):
        result = summarize({}, {}, {}, {}, {})
        self.assertEqual(result["tasks"], 0)
        self.assertEqual(result["pairs"], [])
        self.assertIsNone(result["upstream"]["selected"]["rate"])

    def test_frame_ceiling(self):
        records = ({}, {}, {}, {}, {})
        for n in range(1,32):
            t = f"{n:032x}"
            for target, source in zip(records, data()):
                target.update({k.replace(TASK,t):v for k,v in source.items()})
            records[0][t] = (n, "one")
            if n == 30:
                result = summarize(*records)
                self.assertEqual(len(result["pairs"]), 120)
                self.assertEqual(result["upstream"]["physical"]["planned"], 60)
                self.assertEqual(result["axes"]["labels"]["planned"], 60)
        with self.assertRaisesRegex(ValueError, "locked tasks"):
            summarize(*records)


if __name__ == "__main__":
    unittest.main()
