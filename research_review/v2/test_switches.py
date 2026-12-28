"""SYNTHETIC DATA. Integer fixtures and exhaustive arithmetic, no study records."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switches as q
sys.path.pop(0)

P, M, I, U = "previous", "merged", "invalid", None
W, S = "withheld", "shown"
A, B = "a"*64, "b"*64


def fixture(*specs):
    locked, outcomes, choices, secondary, traces = {}, {}, {}, {}, {}
    for i, (files,w,s,old,digests) in enumerate(specs, 1):
        key = f"SYNTHETIC DATA {i}"
        locked[key], outcomes[key] = (i, "synthetic"), files
        choices[key], secondary[key], traces[key] = {W:w, S:s}, old, digests
    return locked, outcomes, choices, secondary, traces


def report(*specs):
    return q.reduce_panel(*fixture(*specs))


def assignments(values, states):
    return product(*[states if x is None else [x] for x in values])


def brute(case):
    """Directly complete each input and count actions without grouping layouts."""
    files, w, s, old, digests = case
    traces = (0,1) if None in digests else (int(digests[0] != digests[1]),)
    unchanged = [None] if old is None else assignments(old, (0,1))
    for (p,m), left, right, check, diff in product(
            assignments(files, (0,1)), assignments(w, (P,M,I)),
            assignments(s, (P,M,I)), unchanged, traces):
        costs = {P:p, M:m, I:1}
        valid = [(x,y) for x,y in zip(left,right) if I not in (x,y)]
        moves = [(costs[x],costs[y]) for x,y in valid if x != y]
        repeats = [costs[x] for x,y in valid if x == y]
        deltas = [costs[x]-costs[y] for x,y in zip(left,right)]
        interface = [costs[x]-costs[y] for x,y in zip(left,right) if I in (x,y)]
        potential = [max(0, costs[x]-p, costs[x]-m) for x in left]
        blind = moves if check == (0,0) else []
        yield dict(switch_help=moves.count((1,0)), switch_harm=moves.count((0,1)),
                   switch_pass_pass=moves.count((0,0)), switch_fail_fail=moves.count((1,1)),
                   stable_pass=repeats.count(0), stable_fail=repeats.count(1),
                   invalid_help=interface.count(1), invalid_harm=interface.count(-1),
                   invalid_tie=interface.count(0), opportunity=sum(potential),
                   valid_opportunity=sum(v for x,v in zip(left,potential) if x != I),
                   valid=len(valid), stable=len(repeats), switch=len(moves),
                   switch_equal=sum(a==b for a,b in moves), verdict_churn=sum(a!=b for a,b in moves),
                   behavior_change=diff*len(moves), gross_help=deltas.count(1),
                   gross_harm=deltas.count(-1), loss_churn=sum(map(abs, deltas)),
                   invalid_residual=sum(interface), net=sum(deltas),
                   checked_switch=0 if check is None else len(moves), both_pass_switch=len(blind),
                   blind_help=blind.count((1,0)), blind_harm=blind.count((0,1)),
                   blind=sum(a!=b for a,b in blind))


class DirectEnumeration(unittest.TestCase):
    def test_full_action_space(self):
        # 3^8 response completions times 4 primary file pairs. Fix the old
        # check and typed relation to isolate the action-count compression.
        case = ((U,U), (U,)*4, (U,)*4, (0,0), (A,B))
        reference = {tuple(sorted(row.items())) for row in brute(case)}
        actual = q._matched(case[0], {W:case[1], S:case[2]}, case[3], True)
        self.assertEqual({tuple(sorted(row.items())) for row in actual}, reference)

    def test_joint_ratios_and_marginal_counts(self):
        # Enumerate the Cartesian product of entire tasks. Each unknown
        # verdict, including that of the unchanged test, is shared by layout.
        cases = [((U,0), (P,P,M,U), (M,U,P,M), (U,0), (U,B)),
                 ((1,U), (I,M,P,P), (P,U,M,I), (0,0), (A,U))]
        got = report(*cases)["panel"]["matched"]
        totals = [{k:a[k]+b[k] for k in a} for a,b in product(*map(brute, cases))]
        self.assertEqual(len(totals), 864)
        expected = {k:(min(r[k] for r in totals), max(r[k] for r in totals)) for k in totals[0]}
        self.assertEqual(got["counts"], expected)
        for metric,(a,b) in q._MATCH_RATES.items():
            fractions = [F(row[a],row[b]) for row in totals if row[b]]
            self.assertEqual(got["rates"][metric], dict(
                denominator=expected[b], zero_possible=any(not r[b] for r in totals),
                bounds=(min(fractions),max(fractions)) if fractions else None))

    def test_256_layout_patterns_and_nine_file_states(self):
        for files in product((0,1,U), repeat=2):
            for row in product((P,M,I,U), repeat=4):
                direct = set()
                for (p,m), (a,b,c,d) in product(assignments(files,(0,1)), assignments(row,(P,M,I))):
                    answers = (a,b,c,d)
                    stable = a == b == c == d and a != I
                    chosen = p if a == P else m
                    pairs = ((a,b),(c,d),(a,d),(b,c))
                    values = []
                    for group in (pairs[:2], pairs[2:]):
                        observed = [(x,y) for x,y in group if x != I and y != I]
                        values.extend([len(observed),sum(x != y for x,y in observed)])
                    direct.add((*values,I not in answers,stable,stable and chosen==0,stable and chosen==1))
                keys = ("order_valid","order_switch","relabel_valid","relabel_switch",
                        "all_valid","constant","constant_pass","constant_fail")
                self.assertEqual({tuple(r[k] for k in keys) for r in q._arm(files,row)}, direct)


class Interpretation(unittest.TestCase):
    def test_layout_sensitivity_is_distinct_from_a_file_change(self):
        out = report(((1,0), (P,)*4, (M,)*4, None, (A,B)),
                     ((1,0), (P,)*4, (P,M,P,M), None, (A,B)),
                     ((1,0), (P,M,P,M), (M,)*4, None, (A,B)),
                     ((1,0), (I,P,P,P), (P,)*4, None, (A,B)))
        self.assertEqual(out["patterns"]["constant"]["constant"], 1)
        self.assertEqual(out["patterns"]["constant"]["variable"], 1)
        self.assertEqual(out["patterns"]["variable"]["constant"], 1)
        self.assertEqual(out["patterns"]["invalid"]["constant"], 1)
        self.assertEqual(out["panel"]["stability"]["rates"]["new_variation"], dict(
            denominator=(2,2), bounds=(F(1,2),)*2, zero_possible=False))
        self.assertEqual(out["panel"][S]["counts"]["order_switch"], (2,2))
        self.assertEqual(out["coverage"][S+"/order"]["switch"], dict(
            numerator=2, denominator=8, rate=F(1,4)))
        self.assertEqual(out["coverage"]["matched"]["switch"]["denominator"], 15)

    def test_cancellation_despite_complete_switching(self):
        result = report(((1,0), (P,P,M,M), (M,M,P,P), (0,0), (A,B)))
        r = result["panel"]["matched"]
        self.assertEqual(result["panel"]["gain"], (0,0))
        for k in ("switch", "behavior_change", "verdict_churn", "loss_churn", "blind"):
            self.assertEqual(r["counts"][k], (4,4))
        for k in ("switch_help", "switch_harm", "opportunity"):
            self.assertEqual(r["counts"][k], (2,2))
        self.assertEqual(r["rates"]["net_realized"]["bounds"], (0,0))
        self.assertEqual(r["rates"]["recovered"]["bounds"], (1,1))
        self.assertEqual(result["observed"]["matched"]["changed_different_verdict"], 4)
        self.assertEqual(result["diagnostics"]["switch_bounds"]["total"], (4,4))

    def test_interface_term_and_opportunity(self):
        r = report(((1,0), (P,M,I,I), (M,P,M,I), None, (A,B)))["panel"]
        self.assertEqual(r["gain"], (F(1,4),)*2)
        x = r["matched"]
        self.assertEqual(x["counts"]["invalid_residual"], (1,1))
        self.assertEqual(x["counts"]["loss_churn"], (3,3))
        self.assertEqual(x["counts"]["verdict_churn"], (2,2))
        self.assertEqual(x["rates"]["net_realized"]["bounds"], (F(1,3),)*2)
        self.assertEqual(x["rates"]["recovered"]["bounds"], (F(2,3),)*2)
        self.assertEqual(x["rates"]["valid_recovered"]["bounds"], (1,1))
        self.assertIsNone(x["rates"]["unchanged_blind"]["bounds"])

    def test_trace_and_test_equivalence_are_distinct(self):
        r = report(((0,0), (P,)*4, (M,)*4, None, (A,B)),
                   ((1,1), (P,)*4, (M,)*4, (0,0), (A,A)))
        x = r["panel"]["matched"]
        self.assertEqual(x["rates"]["test_equivalent"]["bounds"], (1,1))
        self.assertEqual(x["rates"]["behavior_change"]["bounds"], (F(1,2),)*2)
        self.assertEqual(x["counts"]["opportunity"], (0,0))
        self.assertEqual(r["observed"]["matched"]["changed_same_verdict"], 4)
        self.assertEqual(r["observed"]["matched"]["equal_same_verdict"], 4)
        self.assertIsNone(x["rates"]["net_realized"]["bounds"])
        self.assertIsNone(x["rates"]["recovered"]["bounds"])
        self.assertEqual(x["rates"]["unchanged_blind"]["bounds"], (0,0))

    def test_net_can_be_negative_or_undefined(self):
        for w,expected in [((M,)*4,None), ((P,M,M,M),(-3,-3))]:
            r = report(((1,0), w, (P,)*4, None, (A,B)))["panel"]["matched"]
            self.assertEqual(r["rates"]["net_realized"]["bounds"], expected)
        r = report(((1,0), (U,M,M,M), (P,)*4, None, (A,B)))["panel"]["matched"]
        self.assertEqual(r["rates"]["net_realized"], dict(
            denominator=(0,1), zero_possible=True, bounds=(-3,-3)))

    def test_same_file_unscored_is_tied_but_conformance_unknown(self):
        out = report(((U,0), (P,)*4, (P,)*4, None, (U,B)))["panel"]
        self.assertEqual(out["gain"], (0,0))
        self.assertEqual(out["matched"]["counts"]["stable"], (4,4))
        self.assertEqual(out["matched"]["counts"]["stable_fail"], (0,4))
        self.assertEqual(out[W]["rates"]["constant_pass"]["bounds"], (0,1))
        self.assertIsNone(out["matched"]["rates"]["test_equivalent"]["bounds"])

    def test_observed_switches_exclude_missing_decisions(self):
        out = report(((U,0), (P,P,I,P), (M,U,P,P), (U,0), (U,B)))
        self.assertEqual(out["observed"]["matched"]["unresolved"], 1)
        self.assertEqual(out["coverage"]["matched"]["switch"]["rate"], F(1,2))
        self.assertIsNone(out["coverage"]["matched"]["behavior_change"]["rate"])
        self.assertEqual(out["diagnostics"]["switch_bounds"]["total"], (0,1))
        self.assertEqual(out["panel"]["matched"]["counts"]["blind"], (0,2))

    def test_zero_yield_and_fully_unknown(self):
        self.assertIsNone(report()["panel"])
        out = report(((U,U), (U,)*4, (U,)*4, (U,U), (U,U)))
        self.assertEqual(out["panel"]["gain"], (-1,1))
        self.assertEqual(out["panel"]["matched"]["rates"]["net_realized"]["bounds"], (-3,1))
        self.assertEqual(sum(out["observed"]["matched"].values()), 0)
        self.assertEqual(out["patterns"]["unknown"]["unknown"], 1)
        self.assertEqual(out["panel"]["stability"]["rates"]["new_variation"], dict(
            denominator=(0,1), bounds=(0,1), zero_possible=True))

    def test_bad_trace_maps(self):
        rows = fixture(((U,0), (M,)*4, (P,)*4, None, (U,B)))
        for bad in ((A,B), (U,U), (U,"G"*64), (U,"b"), (U,B,B), None):
            with self.assertRaises(ValueError):
                q.reduce_panel(*rows[:4], {"SYNTHETIC DATA 1":bad})
        with self.assertRaises(ValueError):
            q.reduce_panel(*rows[:4], {})


if __name__ == "__main__":
    unittest.main()
