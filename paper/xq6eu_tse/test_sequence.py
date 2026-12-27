"""Exhaustive small examples and checks on all saved sequence witnesses."""
from collections import Counter, defaultdict
import csv
from itertools import combinations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sequence as s


def data(name):
    with (s.HERE/"results"/("sequence_"+name+".csv")).open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))


class Intervals(unittest.TestCase):
    def test_exhaustive(self):
        # All 1,024 families on five time points. Assign every gap a bit.
        universe = list(combinations(range(1,6),2))
        codes = [2**(b-1)-2**(a-1) for a,b in universe]
        for flags in range(1<<len(universe)):
            subset=[j for j in range(len(universe)) if flags>>j&1]
            spans=[universe[j] for j in subset]
            gaps,witness,best=s.cover(spans,1,5)
            options=[(bits.bit_count(),sum(bool(codes[j]&bits) for j in subset)) for bits in range(16)]
            self.assertEqual(len(gaps), min(n for n,k in options if k==len(subset)))
            self.assertEqual(len(witness),len(gaps))
            self.assertEqual([n for n,_ in best],
                             [max(k for n,k in options if n<=budget) for budget in range(3)])

    def test_adjacent(self):
        self.assertEqual(s.stab([(5,6),(6,7)]),([5,6],[(5,6),(6,7)]))
        self.assertEqual(s.stab([(1,5),(2,3),(1,4)])[0],[2])
        self.assertEqual(s.cover([],7,7),([],[],[(0,()),(0,()),(0,())]))

    def test_edges(self):
        for rec in ([(0,2)],[(1,1)],[(3,2)],[(2,4.0)],[(True,2)],[(2,5)]):
            with self.assertRaises(ValueError):
                s.cover(rec,1,4)

    def test_prompt_delta(self):
        a,b="a: 1/10","b: 9/10"
        s.verify_text(a+"\n"+b,b+"\n"+a,True)
        s.verify_text("Its value is r = 1/10.","Its value is r = 9/10.",False)
        for lhs,rhs,flag in ((a,b,True),(a,b,False),(a+"\n"+b,b+"\n"+"x: 1/10",True),
                             (a+"\nX\n"+b,b+"\nX\n"+a,True)):
            with self.assertRaises(ValueError):
                s.verify_text(lhs,rhs,flag)


class Recorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pair=data("pairs")
        cls.cert=data("boundaries")
        cls.summary=data("summary")

    def test_all_saved_certificates(self):
        indexed=defaultdict(list)
        used=set()
        for r in self.pair:
            a,b=map(int,(r["a"],r["b"]))
            self.assertEqual(b-a,int(r["gap"]))
            for idx in (a,b):
                self.assertNotIn((r["profile"],idx),used)
                used.add((r["profile"],idx))
            self.assertEqual(r["file_a"]!=r["file_b"],r["switched"]=="1")
            indexed[r["profile"],r["series"],r["project"]].append(r)
        self.assertEqual(len(self.pair),2052)
        self.assertEqual(len(indexed),180)
        for block in self.cert:
            rows=indexed.pop((block["profile"],block["series"],block["project"]))
            changed={(int(r["a"]),int(r["b"])) for r in rows if r["switched"]=="1"}
            self.assertEqual(len(rows),int(block["pairs"]))
            self.assertEqual(len(changed),int(block["switches"]))
            spans={p:set(range(*p)) for p in changed}
            gaps=set(map(int,block["after"].split()))
            self.assertTrue(all(gaps & points for points in spans.values()))
            witness=[tuple(map(int,pair.split("-"))) for pair in block["witness"].split()]
            self.assertEqual(len(gaps),len(witness))
            self.assertEqual(len(witness),int(block["minimum"]))
            self.assertTrue(set(witness)<=changed)
            for u,v in combinations(witness,2):
                self.assertFalse(spans[u]&spans[v])
            for k in range(3):
                cuts=set(map(int,block[f"cuts_{k}"].split()))
                self.assertLessEqual(len(cuts),k)
                uncovered=sum(not points&cuts for points in spans.values())
                self.assertEqual(uncovered,int(block[f"uncovered_{k}"]))
                self.assertEqual(uncovered*int(block["different_per_switch"]),int(block[f"changed_calls_{k}"]))
        self.assertFalse(indexed)

    def test_documented_orientation_totals(self):
        pick=[r for r in self.summary if r["profile"]=="panel" and r["series"]=="rows"
              and r["early"]!="all"]
        self.assertEqual([(r["early"],r["first"],r["second"]) for r in pick],
                         [("file0","89","33"),("file1","121","28")])

    def test_directions(self):
        for r in self.pair:
            if r["series"]=="rows" and r["switched"]=="1":
                self.assertEqual("file"+r["file_a"]==r["early"],r["kind"]=="first")
        for kind in s.SERIES:
            pick=[r for r in self.summary if r["series"]==kind and r["profile"]=="panel"]
            self.assertEqual(len(pick),3)
            for f in ("pairs","switched","changed_calls","both_pass","first","second","optimal",
                      "reversed","ambiguous"):
                self.assertEqual(int(pick[0][f]),sum(int(r[f]) for r in pick[1:]))

    def test_summary_and_example(self):
        expected={"rows":(1368,271,139,73,15,384,79),"rate_distinct":(648,72,45,9,1,50,6),
                  "rate_shared":(36,8,6,0,0,0,0)}
        for r in self.summary:
            if r["profile"]=="panel" and r["early"]=="all":
                self.assertEqual(tuple(int(r[k]) for k in ("pairs","switched","minimum","uncovered_1",
                    "uncovered_2","changed_calls_1","changed_calls_2")),expected.pop(r["series"]))
        self.assertFalse(expected)
        ex,=[r for r in self.cert if (r["profile"],r["series"],r["project"])==("olmo","rows","P26")]
        self.assertEqual(ex["witness"],"1506-1517 1530-1540 1543-1546 1552-1554")
        self.assertEqual((ex["switches"],ex["hits_1"],ex["hits_2"]),("9","4","7"))
        freq=Counter(int(r["minimum"]) for r in self.cert if r["series"]=="rows")
        self.assertEqual(freq,{0:13,1:30,2:34,3:11,4:2})


if __name__=="__main__":
    unittest.main()
