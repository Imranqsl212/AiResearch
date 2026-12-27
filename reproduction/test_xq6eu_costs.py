"""Separate table reconstruction, exhaustive half-panels and synthetic controls."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import file_digest
from itertools import product
from math import lcm
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_costs as c

PAIR = (0, 1)
AXES = (("hidden", "stated"), ("stated", "posterior"))


def rows(name):
    folder = c.ARTICLE / "results"
    path = folder / (name + ".csv")
    with (c.ARTICLE / "SHA256SUMS").open() as f:
        pins = dict(reversed(line.strip().split("  ")) for line in f)
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != pins["paper/xq6eu_tse/results/" + path.name]:
            raise ValueError("table digest")
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def tabulated(pairs, d, passes_both):
    """Use printed request probabilities, equal prompt mass and a cutoff order statistic."""
    n = len(pairs)
    displayed = []
    a, b, r = Counter(), Counter(), Counter()
    for item in pairs:
        p0 = int(item["p0"])
        h, s, x, y = (int(item["choice_" + col]) for col in ("h", "s", "first0", "first1"))
        prob = (p0, 10 - p0)
        for policy in (x, y):
            displayed.append((prob[policy], x != y, policy))
            for truth in PAIR:
                weighted = Q(d*prob[truth], 8*20*n)
                a[truth] += ((h != truth) - (s != truth))*weighted
                b[truth] += ((s != truth) - (policy != truth))*weighted
    # A distinguishing passed check certifies the selected setting in this design.
    # Only shared checks can contribute mismatch after referral.
    if passes_both:
        scores = sorted(q for q, _, _ in displayed)
        m = sum(switch for _, switch, _ in displayed)
        if m:
            threshold = scores[m-1]
            fraction = Q(m-scores.index(threshold), scores.count(threshold))
            for q, switch, picked in displayed:
                flagged = fraction if q == threshold else int(q < threshold)
                r[1-picked] += (flagged-int(switch))*Q((10-q)*d, 160*n)
    return tuple(tuple(v[t] for t in PAIR) for v in (a,b,r))


def halves(rows):
    """Enumerate each binary half twice in one pass, in integer units.

    For a full vertex the bit chooses the sign of the penalty difference.
    For the sparse problem it chooses presence. If active, the change in
    either desired direction is maximized separately for that coordinate.
    """
    denom = lcm(*(v.denominator for v in rows))
    vals = [int(v*denom) for v in rows]
    max_by_size = {}
    lo = hi = 0
    for bits in product(PAIR, repeat=len(vals)):
        total = 0
        active = 0
        for i, bit in enumerate(bits):
            total += vals[i] if bit else -vals[i]
            if bit:
                active += abs(vals[i])
        lo = min(lo, total)
        hi = max(hi, total)
        k = sum(bits)
        max_by_size[k] = max(max_by_size.get(k, 0), active)
    return Q(lo,denom), Q(hi,denom), {k:Q(v,denom) for k,v in max_by_size.items()}


class Recount(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = c.replay()
        cls.panel = c.aggregate(cls.blocks)

    def test_every_direction_from_tables(self):
        pairs = defaultdict(list)
        for row in rows("sort_links"):
            if row["mode"] == "main":
                pairs[row["project"],row["profile"]].append(row)
        roster = {x["project"]:x for x in rows("roster")}
        joint = {(x["project"],x["profile"],x["left"],x["right"]):x
                 for x in rows("observer_slopes")}
        ledger = {(x["project"],x["profile"]):x for x in rows("review_strata")}
        self.assertEqual((len(pairs),sum(map(len,pairs.values()))), (90,1368))
        for key, block in self.blocks.items():
            d = int(roster[key[0]]["different"])
            self.assertEqual(block.changes,
                             tabulated(pairs[key],d,roster[key[0]]["check_both"]=="1"),key)
            for i,axis in enumerate(AXES):
                j = joint[key+axis]
                self.assertEqual(block.changes[i],
                                 tuple(Q(j["joint"+str(t)])*d/8 for t in PAIR),key)
            row = ledger[key]
            self.assertEqual(block.accepted,Q(row["accepted"]))
            self.assertEqual(sum(block.changes[2]),
                             Q(row["disagree_mismatch"])-Q(row["probability_mismatch"]))

    def test_all_vertices_and_all_support_sizes(self):
        for k, signs in self.panel.items():
            data = c.audit(signs)
            w = [x-y for x,y in signs.values()]
            left,right = halves(w[:15]),halves(w[15:])
            best = defaultdict(int)
            for x,y in product(left[2],right[2]):
                best[x+y] = max(best[x+y],left[2][x]+right[2][y])
            baseline = sum(x+y for x,y in signs.values())
            self.assertEqual(set(best),set(range(31)))
            for cap, item in data["endpoints"].items():
                a = Q(1) if cap=="limit" else 1-Q(2,1+int(cap))
                lo,hi = [baseline+a*(left[i]+right[i]) for i in PAIR]
                self.assertEqual((lo,hi),tuple(map(Q,item["free"])),k)
                uniform = sorted(sum((1+s)*x+(1-s)*y for x,y in signs.values())
                                 for s in (-a,a))
                self.assertEqual(uniform, list(map(Q,item["common"])))
                counts = [n for n,v in best.items() if a*v >= abs(baseline)]
                self.assertEqual(item["minimum_projects"],min(counts,default=None))
                if counts:
                    cases = {p:Q(v) for p,v in item["witness"].items()}
                    self.assertEqual(len(cases),min(counts))
                    self.assertTrue(all(abs(x)<=a for x in cases.values()))
                    total = sum((1+cases.get(p,0))*x+(1-cases.get(p,0))*y
                                for p,(x,y) in signs.items())
                    self.assertEqual(total,0)
                else:
                    self.assertIsNone(item["witness"])
            for prefix,spread in [("common",abs(sum(w))),("free",left[1]+right[1])]:
                zero = data[prefix+"_zero"]
                if zero=="impossible":
                    self.assertGreater(abs(baseline),spread)
                else:
                    self.assertEqual((Q(zero)-1)*spread,(Q(zero)+1)*abs(baseline))

    def test_no_weight_change_or_cherry_picking(self):
        reduced = self.blocks.copy()
        reduced.pop(("P05","rnj"))
        with self.assertRaises(ValueError):
            c.aggregate(reduced)

    def test_reported_thresholds_and_minimal_support(self):
        h,s,r = [c.audit(self.panel[k]) for k in c.KEYS]
        self.assertEqual((h["common_zero"],h["free_zero"]),("611/179","407/263"))
        self.assertEqual([v["minimum_projects"] for v in h["endpoints"].values()],
                         [None,9,4,3,2])
        for item in (s,r):
            self.assertGreater(Q(item["endpoints"]["limit"]["free"][0]),0)
            self.assertEqual(item["free_zero"],"impossible")

    def test_written_ranges_and_witness(self):
        def fmt(v):
            return f"{float(100*Q(v)):+.4f}".replace("-", "−")

        def span(pair):
            a,b = map(fmt,pair)
            return a if a==b else f"[{a}, {b}]"

        doc = Path(__file__).with_name("XQ6EU_COSTS.md").read_text(encoding="utf8")
        h,s,r = [c.audit(self.panel[k]) for k in c.KEYS]
        for cap, v in h["endpoints"].items():
            heading = "One direction may cost zero" if cap=="limit" else cap
            line = " | ".join([heading,span(v["common"]),span(v["free"]),
                                str(v["minimum_projects"] or "Impossible")])
            self.assertEqual(doc.count("| "+line+" |"),1)
        for d in (s,r):
            last = (fmt(d["equal"]),span(d["endpoints"]["2"]["free"]),
                    span(d["endpoints"]["limit"]["free"]))
            self.assertEqual(doc.count("| "+" | ".join(last)+" |"),1)
        witness = h["endpoints"]["2"]["witness"]
        self.assertEqual(witness,{**dict.fromkeys("P01 P04 P05 P10 P12 P15".split(),"-1/3"),
                                  "P07":"1/3","P09":"1/3","P22":"31/240"})
        x,y = self.panel[c.KEYS[0]]["P05"]
        self.assertEqual((x,y),(-Q(1,768), Q(1,768)))
        self.assertEqual(fmt(30*(2*x+4*y)/3),"+2.6042")
        self.assertGreater(self.panel[c.KEYS[0]]["P22"][0],self.panel[c.KEYS[0]]["P22"][1])


def synthetic(shared=False, resolved=False):
    """SYNTHETIC DATA. Only P is allowed to switch under row reversal."""
    calls = [(0,0) if shared else (0,1), (0,1) if resolved else (0,0)] + [(0,1)]*8
    lane = {}
    for flip,menu,obs in product(PAIR,PAIR,(2,) if shared else PAIR):
        def add(arm, val, rate=-1, order=-1):
            lane["demo",arm,flip,menu,obs,rate,order,-1] = (val,len(lane)+1)
        add("hidden",0)
        for rate in (1,9):
            add("stated",1,rate)
            for coin in PAIR:
                add("posterior",coin if menu else 0,rate,coin)
    return calls,lane


class Synthetic(unittest.TestCase):
    def test_directional_cancellation_under_ties(self):
        for shared in (True,False):
            result = c.stratum("demo",*synthetic(shared))
            self.assertEqual(result.changes[0],(-Q(1,2),Q(1,2)))
            self.assertEqual(sum(result.changes[0]),0)
            self.assertEqual(result.accepted,Q(1,2))
        # Tied posteriors hide a directional difference even with an equal-cost tie.
        self.assertEqual(c.stratum("demo",*synthetic(True)).changes[2],(-Q(1,16),Q(1,16)))

    def test_separating_check(self):
        got = c.stratum("demo",*synthetic(False,True))
        self.assertEqual(got.changes[2],(0,0))
        self.assertEqual(got.accepted,Q(1,4))

    def test_uninformative_calls(self):
        rows,lane=synthetic()
        self.assertEqual(c.stratum("demo",rows[:2]+[(1,1)]*8,lane).changes,((0,0),)*3)

    def test_unknown_invalid_and_duplicate_uid(self):
        calls,lane=synthetic()
        key=next(iter(lane))
        for invalid in ("?",None,True):
            with self.assertRaises(ValueError):
                c.stratum("demo",calls,lane | {key:(invalid,1)})
        with self.assertRaises(ValueError):
            c.stratum("demo",calls,lane | {key:(0,2)})
        del lane[key]
        with self.assertRaises(ValueError):
            c.stratum("demo",calls,lane)

    def test_extreme_cost_sets(self):
        self.assertEqual(c.audit({"A":(2,2)})["free_zero"],"impossible")
        self.assertEqual(c.audit({"A":(0,1)})["free_zero"],"limit")
        self.assertEqual(c.audit({"A":(1,-1)})["free_zero"],"1")
        self.assertEqual(c.audit({"A":(3,-1),"B":(-1,3)})["common_zero"],"impossible")
        self.assertEqual(c.audit({"A":(3,-1),"B":(-1,3)})["free_zero"],"3")
        for cap in (True,0,-1,1.2):
            with self.assertRaises(ValueError):
                c.radius(cap)


if __name__ == "__main__":
    unittest.main()
