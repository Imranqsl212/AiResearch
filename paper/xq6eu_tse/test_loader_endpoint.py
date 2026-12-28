"""Boundary, full enumeration, and witness checks for the post hoc sensitivity."""
from collections import Counter
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_endpoint as other
import loader_endpoint as x
sys.path.pop(0)


def literal_tail(scores):
    return sum(sum(group) >= 0 for group in product(scores, repeat=len(scores)))


class Endpoint(unittest.TestCase):
    def test_rank_boundary_uses_exact_ties(self):
        for m, total, answer in [(250,10000,False),(251,10000,True),(249,10000,False),
                                 (0,1,False),(1,1,True),(1,40,False),(2,40,True)]:
            self.assertEqual(x.cross(m, total), answer)
        for a,b in [(-1,10),(11,10),(0,0)]:
            with self.assertRaises(ValueError):
                x.cross(a,b)

    def test_signed_totals_and_zero(self):
        for n in range(1,5):
            for scores in product((-2,-1,0,1,3), repeat=n):
                oracle = literal_tail(scores)
                self.assertEqual(oracle,x.exact(tuple(sorted(scores))))
                if n % 2 == 0:
                    self.assertEqual(oracle, other.nonnegative(scores))

    def test_many_columns_no_carry_and_no_draw_specific_edit(self):
        values=(-42, -17, 0, 19)
        samples=tuple(bytes(seq) for seq in product(range(4), repeat=4))
        grid=x.Grid(values,samples)
        joint=[]
        for changes in product((0,7,24),repeat=len(values)):
            obs=x.increment(values,changes)
            self.assertEqual(grid.count(changes), literal_tail(obs))
            self.assertEqual(grid.count(changes), x.exact(obs))
            if sum(changes) == 24:
                joint.append([sum(obs[i] for i in sample) >= 0 for sample in samples])
        # Reassigning the same budget within each draw overstates the attainable tail.
        self.assertGreater(sum(map(any,zip(*joint,strict=True))), max(map(sum,joint)))
        for bad in ((-1,0,0,0),(False,0,0,0),(0,0,0),(0,0,0,2**23)):
            with self.assertRaises(ValueError):
                grid.count(bad)
        with self.assertRaises(ValueError):
            x.Grid(values, [(-1,0,1,2)])
        with self.assertRaises(ValueError):
            x.certificate(values, samples, (), (), (0,)*4)

    def test_uid_multiplicity_and_total_denominator(self):
        options = (x.Option(0, "flip", 2, ("a","b","c")),
                   x.Option(0, "invalidate", 4, ("d",)),
                   x.Option(1, "flip", 5, ("e","f")),
                   x.Option(2, "invalidate", 7, ("g",)))
        rows = [(o.project, o.gain) for o in options for _ in o.uids]
        for distinct, k in product((True, False), range(5)):
            freq = Counter()
            for selected in combinations(rows, k):
                if distinct and len({p for p, _ in selected}) < k:
                    continue
                delta = tuple(sum(v for j,v in selected if j == i) for i in range(3))
                freq[delta] += 1
            compressed = Counter()
            for gain, multiplicity, indices in x.allocations(options,k,3,distinct):
                compressed[gain] += multiplicity
                self.assertEqual(len(set(x.ids(options,indices))),k)
            self.assertEqual(compressed,freq)
            self.assertEqual(sum(freq.values()),x.choices((4,2,1),k,distinct))

    def test_small_joint_budget_direct_search_with_nonimproving_edits(self):
        # Four projects with two choices each. A fixed single move must
        # account for all draws. Removing a nonpositive move cannot hurt.
        base=(-2,-2,-2,-2)
        samples=tuple(bytes(seq) for seq in product(range(4), repeat=4))
        grid=x.Grid(base, samples)
        moves=((0,1),(0,-1),(1,1),(1,0),(2,1),(2,-1),(3,3),(3,0))
        seq=[(p,g) for p,g in moves if g>0]
        opts=tuple(x.Option(p,"flip",g,(str(p),)) for p,g in seq)
        for k in range(1, 4):
            result, _=x.scan_level(base,opts,(2,)*4,grid,k,False,False)
            totals=[]
            for group in combinations(moves,k):
                scores=list(base)
                for i,g in group:
                    scores[i]+=g
                totals.append(literal_tail(scores))
            self.assertEqual(result["peak"]["empirical"], max(totals))
            self.assertEqual(result["peak"]["seeded"], max(totals))
            self.assertEqual(result["seeded_sets"],result["empirical_sets"])
            if k == 1:  # At this first crossing, counting just positive edits is exact.
                hits=sum(40*t > len(samples) for t in totals)
                self.assertGreater(hits,0)
                self.assertEqual(result["hits"]["both"],hits)

    def test_archived_state_classes_and_signed_replay(self):
        base, options, caps, repeat=x.inputs()
        self.assertEqual(Counter({kind:sum(len(o.uids) for o in options if o.operation==kind)
                                  for kind in ("flip","invalidate")}),
                         Counter(flip=219,invalidate=228))
        self.assertEqual((sum(base),sum(caps),repeat["h1"],repeat["primary_delta_units"]),
                         (-864,684,132,0))
        self.assertEqual(x.means(base,options)["valid"]["positive_mean"],14)
        self.assertEqual(x.means(base,options)["including_invalid"]["positive_mean"],4)
        self.assertEqual(tuple(base),other.inputs()[0])
        self.assertEqual(sum(repeat["matched"].values()),404)
        self.assertEqual(sum(repeat["changed"].values()),0)

    def test_frozen_scenario_counts_and_attaining_indices(self):
        saved=json.loads((x.PAPER/"results/loader_endpoint.json").read_bytes())
        free,distinct,invalid,invalid_distinct = saved["comparisons"]
        self.assertEqual(saved["indices_sha256"],
                         "79693f7d0a10902e8b3dbdb4a516290a8d4e390c47f1c2670bf269e5196fefdd")
        self.assertEqual(free["levels"][1]["peak"]["seeded"],231)
        self.assertEqual(free["levels"][2]["all_sets"],comb(684,3))
        self.assertEqual(free["levels"][2]["positive_sets"],comb(219,3))
        self.assertEqual(free["levels"][2]["seeded_sets"],21012)
        self.assertEqual(free["levels"][2]["empirical_sets"],27296)
        self.assertEqual(distinct["levels"][2]["seeded_sets"],9936)
        self.assertEqual(invalid["levels"],invalid_distinct["levels"])
        self.assertEqual(invalid["levels"][0]["seeded_sets"],28)
        samples=x.draws(30)
        base,ops=other.inputs()
        for entry in saved["comparisons"]:
            witness=entry["crossings"]["seeded"]["witness"]
            delta=[0]*30
            for op,uid in witness["operations"]:
                i,d=ops[uid][op]
                delta[i]+=d
            scores=x.increment(base,delta)
            draws=sorted(x.sampled(scores,samples))
            self.assertEqual([draws[249],draws[9749]],witness["seeded"])
            self.assertLess(sum(scores),0)
            self.assertGreaterEqual(draws[9749],0)
            self.assertLess(draws[249],0)

    def test_checker_rejects_repeated_and_off_design_edits(self):
        operations={"a":{"flip":(0,1),"invalidate":(0,-1)},"b":{"flip":(0,1)}}
        for pair in ([("flip","a"),("flip","a")],[("flip","a"),("flip","b")],
                     [("invalidate","a")],[("flip","x")]):
            with self.assertRaises(ValueError):
                other.amend(operations,pair,True,False)

    def test_checker_detects_scale_rank_and_example_drift(self):
        for message,mutate in [
            ("scope or scale",lambda d: d.update(total_scale=3840)),
            ("mean threshold",lambda d: d["mean_crossings"]["valid"].update(positive_mean=13)),
            ("original draw",lambda d: d["original"]["seeded"].reverse()),
            ("comparison order",lambda d: d["comparisons"].reverse()),
            ("edit set counts",lambda d: d["comparisons"][0]["levels"][0].update(seeded_sets=1)),
            ("unknown or reused",lambda d: d["comparisons"][0]["levels"][0]["first"].update(
                neither=[["flip","fake.uid"]]))]:
            data=json.loads((x.PAPER/"results/loader_endpoint.json").read_bytes())
            mutate(data)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError,message):
                other.verify(data)


if __name__ == "__main__":
    unittest.main()
