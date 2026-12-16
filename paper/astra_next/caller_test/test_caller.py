"""Finite controls only. No measured records in this module."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from ..crossed import plan
from . import study as s, threshold as t


class Fits(TestCase):
    def test_classes(self):
        for d,hits in ((2,[2,3,4]),(3,[4,6,7,8]),(4,[8,11,14,15,16])):
            r = t.census(d)
            y = t.target(d)
            for k,want in enumerate(hits):
                b = r["families"][str(k)]
                self.assertEqual(b["maximum"],want)
                self.assertEqual(1<<d,(b["attaining"]^y).bit_count()+want)
                self.assertEqual(sum(b["distribution"]),1<<(1<<d))
                self.assertEqual(b["distribution"][0],b["exact"])
            self.assertEqual(t.groups(d)["omission"][y],1<<(d-1))
            self.assertEqual(t.omission(d)[y],t.omission(d)[y^t.full(d)])
            self.assertEqual(t.distances(d,d-1).count(1),2)

    def test_omitted_coordinate(self):
        # Odd parity on a smaller cube need not force dependence on an added bit.
        m = sum(((i&7).bit_count()%2)<<i for i in t.domain(4))
        self.assertEqual(t.omission(4)[m],0)
        self.assertEqual(t.distances(4,2)[m],2)
        # A threshold on the sum can require every coordinate.
        majority = sum((i.bit_count()>=2)<<i for i in t.domain(4))
        self.assertEqual(t.distances(4,1)[majority],0)
        self.assertGreater(t.omission(4)[majority],0)

    def test_holes(self):
        # Brute force every partial square and compare with explicit Hamming distances.
        candidates = [m for m in range(16) if m not in (6,9)]
        for labels in product((0,1,None),repeat=4):
            counts,dist = s.inspect(dict(enumerate(labels)),2)
            possibilities = [m for m in range(16)
                             if all(y is None or (m>>i)&1==y for i,y in enumerate(labels))]
            self.assertEqual(counts["correct"],int(possibilities==[6]))
            self.assertEqual(counts["possible"],int(6 in possibilities))
            self.assertEqual(counts["opposite"],int(possibilities==[9]))
            self.assertEqual(counts["possible_opposite"],int(9 in possibilities))
            self.assertEqual(dist["1"],{min((m^q).bit_count() for q in candidates) for m in possibilities})

    def test_shared_shift(self):
        self.assertEqual(s.shift_score([(0,1),(0,1),(1,0),(1,0)])["changes"],[2,2])
        for flat in product((0,1,None),repeat=6):
            cases = list(zip(flat[::2],flat[1::2]))
            costs = []
            for choices in product((0,1),repeat=flat.count(None)):
                stream = iter(choices)
                filled = [x if x is not None else next(stream) for x in flat]
                sign = [b-a for a,b in zip(filled[::2],filled[1::2])]
                costs.append(min(sign.count(1),sign.count(-1)))
            self.assertEqual(s.shift_score(cases)["changes"],[min(costs),max(costs)])

    def test_no_early_access(self):
        with TemporaryDirectory() as directory,patch.object(s,"RUNS",Path(directory)), \
                patch.object(s.score,"replay",side_effect=AssertionError):
            fake = Path(directory)/"crossed_t"
            fake.mkdir()
            (fake/"seal.json").touch()
            with self.assertRaisesRegex(ValueError,"both sealed"):
                s.measured()


class Crossing(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = plan.plan("t")

    def test_switches_and_coding(self):
        def strategy(m,a):
            if m["arm"]=="raw":
                return m["producer"]^int(m["iris"]==1)
            return m["producer"]^int(a==1)^int(m["arm"]=="reordered")
        x = s.audit(s.synthetic(self.roster,strategy))
        raw = x["views"]["raw"]
        self.assertEqual(raw["caller"]["net"],0)
        self.assertEqual(raw["conflict"]["2"]["observed"]["target"],256)
        self.assertEqual(raw["conflict"]["4"]["fit"]["omission"]["changes"],[0,0])
        self.assertEqual(x["views"]["reordered"]["conflict"]["3"]["observed"]["opposite"],64)
        self.assertEqual(x["paired"]["probability"],dict(gain=128,loss=0,both=0,neither=0,net=128))
        self.assertEqual(x["views"]["probability"]["correct_including_agreement"],128)

    def test_one_missing_call(self):
        scores = s.synthetic(self.roster,lambda m,a:m["producer"]^int(a==1))
        r = next(x for x in scores if x["arm"]=="raw" and x["iris"]!=x["opal"])
        r.update(match=False,mode=None,follow=None)
        x = s.audit(scores)["views"]["raw"]
        self.assertEqual(x["caller"]["invalid"],1)
        for d in range(1,4):
            group = x["conflict"][str(d+1)]
            n = 512>>(d+1)
            self.assertEqual(group["observed"]["correct"],n-1)
            self.assertEqual(group["observed"]["possible"],n)
            self.assertEqual(group["fit"][str(d)]["changes"],[n-1,n])

    def test_label_damage_and_duplicates(self):
        scores = s.synthetic(self.roster,lambda m,a:0)
        rows = [x for x in scores if x["arm"]=="raw" and x["iris"]!=x["opal"]]
        with self.assertRaisesRegex(ValueError,"repeated"):
            s.design(rows[:-1]+[rows[0]],3)
        rows[0]["match"] = not rows[0]["match"]
        with self.assertRaisesRegex(ValueError,"parity"):
            s.design(rows,4)
