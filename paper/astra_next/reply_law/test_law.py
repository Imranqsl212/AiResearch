"""Reconstruct fixed decoders and sample distributions without using the generating reader."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
from itertools import product
import json
from math import prod
from pathlib import Path
from unittest import TestCase

from .law import optimum, verify

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = json.loads((ROOT/"reply_law/results.json").read_bytes())


def load_profile(k):
    root = ROOT/"runs"/("transfer_"+k)
    def read(filename):
        with gzip.open(root/filename) as f:
            yield from map(json.loads,f)
    receipts = {r["trial_id"]:r["response"] for r in read("events.jsonl.gz")
                if r["status"]=="received"}
    controls = json.loads((ROOT/"mechanical/controls.json").read_bytes())["rows"]
    cases = defaultdict(dict)
    for item in read("plan.jsonl.gz"):
        m = item["meta"]
        if m["view"]!="confirmed" or m["mode"]=="pair":
            continue
        uid,s,p = m["uid"],m["start"],m["producer"]
        key = f"{uid}/{s}/{p}"
        ask = int(m["confirmation"]!=s)
        text = receipts[item["trial_id"]]
        r = cases[key]
        if m["mode"]=="edit":
            r["edit",ask] = text
        else:
            c, = [a for a in controls if (a["uid"],a["start"])==(uid,s)]
            index = c["display"][str(p)]["choices"]["one"]
            proposed = m["labels"].index(json.loads(text)["answer"])
            actual = s if proposed==s or index is None else c["alternatives"][index]["joint"]
            r["correct",ask] = actual==m["confirmation"]
            r["declined"] = index is None
    return cases


def tail(n,p,t):
    v = [F(1)]+[F(0)]*n
    for j in range(n):
        for i in range(j+1,0,-1):
            v[i] = v[i-1]*p+v[i]*(1-p)
        v[0] *= 1-p
    return sum(v[t:])


class Repeat(TestCase):
    def test_constructed_laws(self):
        table = {}
        for k in "tg":
            rows = load_profile(k)
            self.assertEqual(len(rows),40)
            d = PRODUCT["profiles"][k]
            a = d["context_witness"]
            r = F(a["alternative"])
            law = defaultdict(Counter)
            one = F()
            prob = F(1)
            table[k] = {}
            for key,b in rows.items():
                self.assertEqual(len(b),5)
                w = r if key in a["contexts"] else F(0)
                prob *= 1-w
                score = sum(b["correct",i] for i in (0,1))
                same = b["edit",0]==b["edit",1]
                table[k][key] = score+int(same)-int(b["declined"])
                if w:
                    self.assertTrue(same and score==2 and not b["declined"])
                for i in (0,1):
                    law[key,b["edit",i]][i] += 1-w
                    # Two strings absent from this context. Each identifies one order.
                    self.assertNotIn("fresh-"+str(i),[b["edit",h] for h in (0,1)])
                    law[key,"fresh-"+str(i)][i] += w
                    one += b["correct",i]*(1-w)  # on a changed context both orders fail
            self.assertEqual(sum(sum(v.values()) for v in law.values()),80)
            decode = {key:max(values,key=values.get) for key,values in law.items()}
            self.assertEqual(sum(v[decode[key]] for key,v in law.items()),one)
            self.assertEqual(F(a["each_mean"]),one)
            self.assertEqual(prob,F(a["mass"]))
            self.assertGreater(prob,F(1,20))
            self.assertEqual(prob,F(d["partitions"]["context"]["mass"]))
            i = d["independent_actions"]
            self.assertEqual(tail(60,F(i["success"]),i["target"]),F(i["tail"]))
        self.assertEqual(set(table["t"]),set(table["g"]))
        counts = Counter(str(x)+str(table["g"][k]) for k,x in table["t"].items())
        self.assertEqual(counts,PRODUCT["joint_weights"])

    def test_joint(self):
        a = PRODUCT["shared"]
        x,y,z = [F(a[k]) for k in ("x","y","z")]
        self.assertEqual(21*x+8*y+3*z,26)
        self.assertEqual(14*x+12*y+3*z,24)
        f = lambda u: 24*u*u-17*u-4
        self.assertLess(f(y),0)
        self.assertGreater(f(y+F(1,10**10)),0)
        self.assertLess(F(a["lower"],a["scale"]),x**7*y**4*z)
        self.assertGreaterEqual(F(a["upper"],a["scale"]),x**7*y**4*z)
        self.assertEqual(F(PRODUCT["both_independent"]["nondecreasing"]),tail(30,F(2,3),22)**2)
        self.assertEqual(F(PRODUCT["both_independent"]["repeat"]),F(27,2048))

    def test_optimality(self):
        # Fixed and free blocks, including a zero weight. Use a separate finite grid.
        for b in product(range(4),repeat=3):
            for room in range(1,sum(b)):
                p = optimum(b,room)
                verify(b,room,p)
                for q in product([F(i,4) for i in range(5)],repeat=3):
                    if sum(v*w for v,w in zip(b,q))<=room:
                        self.assertLessEqual(prod(q),prod(p))
        with self.assertRaisesRegex(ValueError,"different interior"):
            verify([1,2],1,[F(1,3),F(1,3)])
        with self.assertRaisesRegex(ValueError,"threshold"):
            verify([2,1],F(5,2),[1,F(1,2)])

    def test_paper(self):
        from ..article.test_diagnostics import editions, numeric
        w = PRODUCT["profiles"]["t"]["context_witness"]
        x = 1-F(w["alternative"])
        count = len(w["contexts"])
        self.assertEqual(count, 8)
        mass = x**count
        self.assertEqual(mass, F(w["mass"]))
        self.assertGreater(mass, F(1,10))
        for f in editions():
            text = (ROOT/"article"/f).read_text()
            numeric(text, "These bounds describe saved texts.",
                    [x.numerator, x.denominator, "0.10"],
                    ["stochastic service", "eight favorable quartets independently",
                     "tie the tool in expectation", "probability above 0.10"])

        # The shorter paper puts the expected score and full reply count in the supplement.
        notes = (ROOT/"supplement/notes.md").read_text()
        numeric(notes, "**Hits per 80. Mean for either method.", [80, 160],
                ["Repeat covers all 160 replies"])
        mean = float(F(w["each_mean"]))
        row = (f'| Qwen3 | 50 | 44 | {count} | {w["alternative"]} | '
               f'{mean:.2f} | {float(mass):.2%} |')
        self.assertEqual(notes.splitlines().count(row), 1)
