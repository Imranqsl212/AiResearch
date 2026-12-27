"""Read-only design checks. No model, case content or recorded experimental decisions."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rnj_feasibility as r


def layout():
    """Independent projection of the old seed using Cartesian factors and no prompts."""
    slots = []
    for i in range(1,31):
        pid = "P%02d" % i
        seen = (2,) if i in (5,10,25) else (0,1)
        for arm in ("copy","named","hidden","stated","posterior"):
            control = arm in {"copy","named"}
            obs = (-1,) if control else seen
            rates = (1,9) if arm in ("stated","posterior") else (-1,)
            rows = (0,1) if arm=="posterior" else (-1,)
            target = (0,1) if control else (-1,)
            for extras in product(range(2), range(2), obs, rates, rows, target):
                key = ".".join((pid,arm,*map(str,extras)))
                slots.append((sha256(b"20261222|"+pid.encode()).digest(),
                              sha256(b"20261222|"+key.encode()).digest(), pid, arm))
    return tuple((p,a) for _,_,p,a in sorted(slots))


class ProgressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = layout()
        cls.audit = r.Progress(cls.grid)

    def test_sealed_design_and_order(self):
        self.assertEqual(r.design(), self.grid)
        self.assertEqual(len(self.grid),2076)
        self.assertEqual(Counter(a for _,a in self.grid),
                         {"copy":240,"named":240,"hidden":228,"stated":456,"posterior":912})

    def test_all_8305_prefixes(self):
        count = Counter(self.grid)
        # Each known valid or invalid inference terminal completes a comparison
        # only if it belongs to the later lane of one of the four pairings.
        cross, u, a = F(), F(), F()
        n = 0
        self.assertEqual(self.audit.at(0).identification_width,1)
        for i,key in enumerate(self.grid*4,1):
            if key[1] in {"hidden","stated","posterior"}:
                weight = F(1,30*3*count[key])
                run = (i-1)//2076
                if run in (1,3):
                    cross += weight/2
                    n += 1
                if run == 2:
                    a += weight
                if run == 3:
                    u += weight
            x = self.audit.at(i)
            self.assertEqual((x.known_inference_pairs,x.cross_coverage,x.identification_width,
                              x.within_u_coverage,x.within_a_coverage), (n,cross,1-cross,u,a))
        self.assertEqual((cross,u,a,n),(1,1,1,3192))

    def test_cross_plateau(self):
        self.assertEqual(self.audit.at(2076).cross_coverage,0)
        self.assertEqual(self.audit.at(2077).known_inference_pairs,1)
        self.assertEqual(self.audit.at(4152).cross_coverage,F(1,2))
        self.assertEqual(self.audit.at(6228).cross_coverage,F(1,2))
        self.assertEqual(self.audit.at(6228).within_u_coverage,0)
        self.assertEqual(self.audit.at(6228).within_a_coverage,1)

    def test_first_thresholds(self):
        for percent in range(1,101):
            hit = self.audit.first(percent)
            self.assertGreaterEqual(hit.cross_coverage*100,percent)
            self.assertLess(self.audit.at(hit.known_terminals-1).cross_coverage*100,percent)
        self.assertEqual([self.audit.first(t).known_terminals for t in (10,25,50,75,90,95,99,100)],
                         [2508,3156,4152,7308,7900,8116,8262,8304])

    def test_pooling_bias(self):
        examples = r.summary()["invented_disagreement_only_on"]
        self.assertEqual([examples[arm]["weighted"] for arm in r.ARMS], [F(1,3)]*3)
        self.assertEqual([examples[arm]["pooled"] for arm in r.ARMS], [F(i,7) for i in (1,2,4)])
        self.assertEqual(examples["shared"],dict(weighted=F(1,10),pooled=F(1,19)))

    def test_documented_prefixes(self):
        note = Path(__file__).with_name("RNJ_FEASIBILITY.md").read_text(encoding="utf8")
        rows = [line[1:-1].strip().split(" | ") for line in note.splitlines()
                if line.startswith("| ") and line[2].isdigit()]
        self.assertEqual([int(c[0]) for c in rows], [2076,2077,4152,6228,7200,7900,8116,8303,8304])
        for n,raw,*pct in rows:
            x = self.audit.at(int(n))
            self.assertEqual(x.known_inference_pairs,int(raw))
            values = (x.cross_coverage,x.identification_width,x.within_u_coverage,x.within_a_coverage)
            self.assertEqual(pct,[f"{float(100*t):.3f}" for t in values])
        for overhead in (0,900,1800,3600):
            self.assertIn(f"{float(r.budget(8304,overhead)):.4f}",note)

    def test_corrupt_grid_and_invalid_budget(self):
        with self.assertRaises(ValueError):
            r.Progress(self.grid[:-1])
        with self.assertRaises(ValueError):
            r.Progress(self.grid[:-1]+(("P31","copy"),))
        for i in (-1,8305,True,1.2):
            with self.assertRaises(ValueError):
                self.audit.at(i)
        for x in (0,101,None,True):
            with self.assertRaises(ValueError):
                self.audit.first(x)
        for pair in [(0,0),(1,-1),(8305,0),(8304,21600),(8304,True)]:
            with self.assertRaises(ValueError):
                r.budget(*pair)
        self.assertEqual(r.budget(8304,0),F(450,173))
        self.assertEqual(r.budget(8304,3600),F(375,173))


class StopChecks(unittest.TestCase):
    def test_unknown_envelopes(self):
        for seq in product(r.STATES, repeat=4):
            completions = []
            for w,x,y,z in product(*(r.STATES[:3] if t=="unknown" else (t,) for t in seq)):
                completions.append((F((w!=x)+(y!=z),2), int(w!=z), int(x!=y)))
            self.assertEqual(r.uid(seq), tuple((min(x),max(x)) for x in zip(*completions)))
        self.assertEqual(r.uid(("file0","invalid","file1","unknown"))[0],(F(1,2),1))
        self.assertEqual(r.uid(("invalid",)*4)[0],(0,0))
        with self.assertRaises(ValueError):
            r.uid(("A","B","file0","file1"))

    def test_temporal_counterexamples(self):
        rows = r.classification()
        self.assertEqual(sum(x["patterns"] for x in rows),81)
        self.assertEqual(sum(x["patterns"] for x in rows if x["adjacent_changes"] <= 1),21)
        abba = ("file0","file1","file1","file0")
        self.assertEqual(r.uid(abba),((1,1),(0,0),(0,0)))
        self.assertEqual(r.uid(("file0","file1","file1","file1")),((F(1,2),)*2,(1,1),(0,0)))
        # No role for loader, same ABBA from an outer/inner period response.
        self.assertEqual(tuple("file0" if (2*j-5)**2>1 else "file1" for j in range(1,5)), abba)


if __name__ == "__main__":
    unittest.main()
