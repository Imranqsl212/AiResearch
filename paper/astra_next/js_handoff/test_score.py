"""No model responses. Use the public design and artificial boundary deliveries."""
from copy import deepcopy
from itertools import product
from unittest import TestCase
from unittest.mock import patch
import gzip

from ..js_transfer.grade import seal

from .tool import plan as editor, run, toggle
from .score import cell, outcomes, report, plan


def synthetic():
    deliveries = []
    for r in plan.plan("t"):
        m = r["meta"]
        if m["mode"]=="one":
            action = m["confirmation"]
            if action is None:
                action = m["producer"]^int(m["n"]==1)
            text = m["labels"][action]
        else:
            action = m["start"]
            text = "KEEP"
        deliveries.append((dict(m,valid=True,finish="stop",joint=action),text))
    return deliveries


class Tool(TestCase):
    def test_toggle(self):
        self.assertEqual(toggle("{ a: true, b: 'no' }"),"{ a: false, b: 'no' }")
        for s in ("{ a: false, b: true }","{ a: 1 }","{ b: trueWord }"):
            self.assertIsNone(toggle(s))
        self.assertEqual(sum(r["reference"] for r in editor().values()),22)

    def test_receipts(self):
        d = run()
        self.assertEqual(len(d["entries"]),207)
        self.assertEqual(len(d["results"]),28)
        self.assertEqual(sum(r["declined"] for r in d["results"].values()),5)
        for key,x in d["results"].items():
            self.assertEqual(x["primary"],x["ninth"])
            self.assertEqual(x["primary"]==int(key[-1]),x["declined"])

    def test_changes_after_resealing(self):
        # Wrong outputs remain detectable even after replacing the envelope digest.
        c = run()
        for key in ("results","entries","manifest"):
            damaged = deepcopy(c)
            if key=="results":
                damaged[key]["C09/1"]["ninth"] = 1
            elif key=="manifest":
                damaged[key]["C09/1"]["reference"] = True
            else:
                damaged[key][next(iter(c[key]))] = dict(status="ok",output={"tampered":True})
            blob = gzip.compress(seal(damaged))
            from pathlib import Path
            read = Path.read_bytes
            def replace(path):
                return blob if path.name=="controls.json.gz" else read(path)
            with patch.object(Path,"read_bytes",replace):
                with self.assertRaisesRegex(ValueError,"outcomes|provenance|authored switch"):
                    run()

    def test_both_arms(self):
        raw = synthetic()
        c = run()["results"]
        z = report(outcomes(raw,c))
        for name in ("raw","posterior"):
            data = z[name]["all"]
            self.assertEqual(data["one"],[504,504])
            self.assertEqual(data["edit"],[560,0])
            self.assertEqual(data["tool"],[514,414])
            self.assertEqual((data["switch_orders"],data["declined"]),(56,10))
            self.assertEqual(data["bound"],dict(pairs=56,same=56,same_finish=56,
                different_delivery=0,text_cap=560,finish_cap=560,gap=368,gap_ninth=368,
                intrinsic=112,ambiguity=448,delivery=0))
            for p,x in z[name]["by_package"].items():
                y = z[name]["leave_out"][p]
                for field in ("one","edit","tool","tool_ninth"):
                    self.assertEqual([a+b for a,b in zip(x[field],y[field])],data[field])
                for field in ("gap","gap_ninth","same","delivery"):
                    self.assertEqual(x["bound"][field]+y["bound"][field],data["bound"][field])
        direct = z["confirmed"]["all"]
        self.assertEqual(direct["one"],[280,280])
        self.assertEqual(direct["tool"],[280,230])
        self.assertEqual(direct["direct"],direct["tool"])
        self.assertNotIn("bound",direct)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            outcomes([*raw,raw[0]],c)
        with self.assertRaisesRegex(ValueError,"unpaired"):
            outcomes(raw[1:],c)
        with self.assertRaisesRegex(ValueError,"assignment"):
            report(outcomes(raw,c)[:-1])

    def test_oracle(self):
        raw = synthetic()
        c = run()["results"]
        a = outcomes(raw,c)
        selected = [r for r in a if r["view"]=="raw" and r["context"]==("C08",0,0)]
        lo,hi = sorted(selected,key=lambda r:r["n"])
        for lo_act,hi_act in product((0,1,None),repeat=2):
            x,y = deepcopy(lo),deepcopy(hi)
            x.update(edit=lo_act,text="KEEP\n")
            y.update(edit=hi_act)
            data = cell([x,y])
            best = max((1 if i==0 else 9)+(9 if j==0 else 1) for i,j in product((0,1),repeat=2))
            self.assertEqual(data["bound"]["text_cap"],best)
            self.assertEqual(sum(data["edit"])+data["bound"]["delivery"],best)
            x.update(text="KEEP")
            if lo_act!=hi_act:
                with self.assertRaisesRegex(ValueError,"different execution"):
                    cell([x,y])
            x.update(finish="length")
            b = cell([x,y])["bound"]
            self.assertEqual((b["text_cap"],b["finish_cap"]),(10,18))
            self.assertEqual(b["delivery"],(10 if lo_act==hi_act else 18)-sum(data["edit"]))
