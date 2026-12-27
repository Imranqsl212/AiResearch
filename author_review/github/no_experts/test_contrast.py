"""Synthetic checks of binary arithmetic. No case, model or test fixture is loaded."""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrast as c
sys.path.pop(0)

P, M, I, U = "previous", "merged", "invalid", None
ALL = (P, M, I, U)


def arms(w, s):
    return {"withheld": tuple(w), "shown": tuple(s)}


def independent_totals(row, p, m):
    """Enumerate actual decisions, including each possible invalid outcome."""
    scores = {P: p, M: m, I: 1}
    return {sum(scores[x] for x in scenario)
            for scenario in product(*[(z,) if z is not None else (P, M, I) for z in row])}


def independent_verdicts(pair):
    return [(p, m) for p, m in product((0, 1), repeat=2)
            if pair[0] in (None, p) and pair[1] in (None, m)]


class Bounds(unittest.TestCase):
    def test_all_count_orbits_against_raw_completions(self):
        # Totals are invariant to layout permutations. 35 arm multisets span all 4**4 rows.
        rows = list(combinations_with_replacement(ALL, 4))
        self.assertEqual(len(rows), 35)
        totals = {(row,p,m): independent_totals(row,p,m)
                  for row in rows for p,m in product((0,1), repeat=2)}
        n = 0
        for pair in product((0,1,None), repeat=2):
            permitted = independent_verdicts(pair)
            for left, right in product(rows, repeat=2):
                attainable = set()
                for p, m in permitted:
                    for w, s in product(totals[left,p,m], totals[right,p,m]):
                        attainable.add((w-s, p*4-s, m*4-s, (p+m)*2-s, w, s, p*4, m*4, 2*(p+m)))
                self.assertEqual(set(c._possibilities(pair, arms(left,right))), attainable)
                n += 1
        self.assertEqual(n, 11025)

    def test_known_mixed_and_invalid(self):
        result = c.task((1,0), arms([P,P,M,I], [M,I,M,M]))
        self.assertEqual(result["bounds"]["withheld_loss"], (F(3,4),)*2)
        self.assertEqual(result["bounds"]["shown_loss"], (F(1,4),)*2)
        self.assertEqual(result["bounds"][c.PRIMARY], (F(1,2),)*2)
        self.assertEqual(result["bounds"]["previous_minus_shown"], (F(3,4),)*2)
        self.assertEqual(result["bounds"]["merged_minus_shown"], (-F(1,4),)*2)
        self.assertEqual(result["bounds"]["uniform_minus_shown"], (F(1,4),)*2)
        row = result["counts"]["matched"]
        self.assertEqual((row["switch"], row["switch_help"], row["invalid_involved"]), (1,1,2))
        self.assertEqual((row["help"], row["tie"], row["harm"]), (2,2,0))

    def test_invalid_without_any_physical_switch(self):
        row = c.task((0,0), arms([P]*4,[I]*4))
        self.assertEqual(row["bounds"][c.PRIMARY], (-1,-1))
        self.assertEqual(row["counts"]["matched"]["switch"], 0)
        self.assertEqual(row["counts"]["matched"]["harm"], 4)
        self.assertEqual(row["counts"]["shown"]["all_valid"], 0)

    def test_unknown_physical_verdict_cancels(self):
        paired = c.task((U,U), arms([P]*4,[P]*4))
        self.assertEqual(paired["bounds"][c.PRIMARY], (0,0))
        self.assertEqual(paired["bounds"]["previous_minus_shown"], (0,0))
        self.assertEqual(paired["bounds"]["shown_loss"], (0,1))
        self.assertEqual(paired["counts"]["matched"]["tie"], 4)
        self.assertEqual(paired["signs"], (0,))
        flipped = c.task((U,U), arms([P,P,M,M],[M,M,P,P]))
        self.assertEqual(flipped["bounds"][c.PRIMARY], (0,0))
        self.assertEqual(flipped["counts"]["matched"]["switch_unknown"], 4)

    def test_missing_positions_can_still_imply_ties(self):
        all_missing = arms([U]*4,[U]*4)
        row = c.task((1,1),all_missing)
        self.assertEqual(row["bounds"][c.PRIMARY],(0,0))
        self.assertEqual(row["counts"]["matched"]["unknown_decision"],4)
        self.assertEqual(row["counts"]["matched"]["tie"],4)
        self.assertEqual(c.bounds((U,U),all_missing)[c.PRIMARY],(-1,1))
        self.assertEqual(c.bounds((0,0),all_missing)["uniform_minus_shown"],(-1,0))

    def test_all_matched_action_and_verdict_states(self):
        for pair in product((0,1,None), repeat=2):
            for a,b in product(ALL,repeat=2):
                counts = c.task(pair,arms([a]*4,[b]*4))["counts"]["matched"]
                changes = set()
                for p,m in independent_verdicts(pair):
                    changes.update(x-y for x in independent_totals([a],p,m)
                                   for y in independent_totals([b],p,m))
                result = {(1,):"help", (0,):"tie", (-1,):"harm"}.get(tuple(changes),"loss_unknown")
                self.assertEqual(counts[result], 4)
                self.assertEqual(counts["same_file"], sum(counts[k] for k in
                                 ("same_passing","same_failing","same_unknown")))
                self.assertEqual(counts["switch"], sum(counts[k] for k in
                                 ("switch_help","switch_harm","switch_tie","switch_unknown")))
                self.assertEqual(counts["planned"], sum(counts[k] for k in
                                 ("unknown_decision","invalid_involved","both_valid")))

    def test_layout_permutations_do_not_move_risk(self):
        a, b = [P,M,P,M], [M,P,M,P]
        swapped = c.task((1,0),arms(a,b))
        unaltered = c.task((1,0),arms(a,a))
        self.assertEqual(swapped["bounds"], unaltered["bounds"])
        self.assertEqual(unaltered["counts"]["matched"]["switch"], 0)
        self.assertEqual(swapped["counts"]["matched"]["switch_help"], 2)
        self.assertEqual(swapped["counts"]["matched"]["switch_harm"], 2)

    def test_every_layout_row_and_edge_directly(self):
        # Actual A/B lists by order, expressed as (label, file).
        layouts = [(("A",P),("B",M)), (("B",M),("A",P)),
                   (("A",M),("B",P)), (("B",P),("A",M))]
        for row in product(ALL, repeat=4):
            result = c.task((1,0), arms(row,row))["counts"]
            for axis, edges in [("relabel",[(0,3),(1,2)]), ("order",[(0,1),(2,3)])]:
                observed = result["shown/"+axis]
                switches = letters = positions = valid = 0
                for u,v in edges:
                    if row[u] not in (P,M) or row[v] not in (P,M):
                        continue
                    valid += 1
                    switches += row[u] != row[v]
                    lookup = lambda k: next((j,label) for j,(label,x) in enumerate(layouts[k]) if x == row[k])
                    pu,lu = lookup(u)
                    pv,lv = lookup(v)
                    letters += lu != lv
                    positions += pu != pv
                self.assertEqual(observed["both_valid"],valid)
                self.assertEqual(observed["switch"],switches)
                self.assertEqual(observed["letter_change"],letters)
                self.assertEqual(observed["position_change"],positions)
                self.assertEqual(sum(observed[k] for k in ("help","harm","tie","loss_unknown")),2)

    def test_bad_values(self):
        for x in [True, -1, "1", .0]:
            with self.assertRaises(ValueError):
                c.task((x,0),arms([P]*4,[P]*4))
        for x in ["A","?",0,False]:
            with self.assertRaises(ValueError):
                c.task((0,0),arms([P]*4,[x]*4))
        for x in [arms([P]*3,[U]*4), {"shown":[M]*4}, arms([P]*4,[M]*5)]:
            with self.assertRaises(ValueError):
                c.task((0,0),x)


class Panel(unittest.TestCase):
    def test_leave_out_and_partition(self):
        locked = {"a":(10,"x"), "b":(20,"x"), "c":(30,"y")}
        choice = {k: arms([P]*4,[M]*4) for k in locked}
        r = c.reduce_panel(locked,{"a":(1,0),"b":(1,0),"c":(0,1)},choice)
        self.assertEqual(r["panel"][c.PRIMARY], (F(1,3),)*2)
        self.assertEqual(r["equal_components"][c.PRIMARY], (0,0))
        self.assertEqual(r["omit_repo"][20][c.PRIMARY], (0,0))
        self.assertEqual(r["omit_component"]["x"][c.PRIMARY], (-1,-1))
        self.assertEqual(r["file_cells"]["fail_pass"], 2)
        self.assertEqual(r["feasible_win_tie_loss"], ((2,0,1),))

    def test_empty_and_unknown_panel(self):
        r = c.reduce_panel({},{},{})
        self.assertIsNone(r["panel"])
        self.assertIsNone(r["equal_components"])
        self.assertEqual(r["counts"]["matched"]["planned"], 0)
        locked = {str(i):(i,"linked") for i in range(1,31)}
        r = c.reduce_panel(locked,{k:(U,U) for k in locked},
                           {k:arms([U]*4,[U]*4) for k in locked})
        self.assertEqual(r["counts"]["matched"]["planned"],120)
        self.assertEqual(r["panel"][c.PRIMARY],(-1,1))
        self.assertIsNone(r["omit_component"]["linked"])
        self.assertEqual(len(r["feasible_win_tie_loss"]),496)
        self.assertEqual(r["file_cells"]["unknown"],30)

    def test_ledger_loss_and_repeats(self):
        for locked in [{"a":(1,"x"),"b":(1,"y")}, {"a":(False,"x")}, {"a":(1,"")},
                       {str(i):(i,"x") for i in range(1,32)}]:
            with self.assertRaises(ValueError):
                c.reduce_panel(locked,{k:(0,1) for k in locked},
                               {k:arms([P]*4,[M]*4) for k in locked})
        with self.assertRaises(ValueError):
            c.reduce_panel({"a":(1,"x")},{"a":(1,0)},{})


if __name__ == "__main__":
    unittest.main()
