"""Offline tests. Reconstruct all claims from fixture labels and the setting record."""
import unittest
from copy import deepcopy

from . import audit as a
from . import rules


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases,cls.probes,receipt = a.load()
        cls.data = receipt["records"]
        cls.docs = a.report()
        cls.result = cls.docs["results.json"]
        cls.moves = cls.docs["extensions.json"]["substitutions"]

    def test_release(self):
        for name,expected in self.docs.items():
            self.assertTrue(a.same(expected,a.read(a.HERE/name)))
        self.assertEqual((self.result["hidden"],self.result["separating"]),(98,59))
        self.assertEqual(self.result["library_calls_per_order"], 6*2*17*4+2*9*4+9*81)
        self.assertEqual(len(set(map(a.encoded,self.probes.values()))),8)

    def test_separating_options(self):
        for block,missing in zip(("shown","held_out","original"),(21,21,19),strict=True):
            r = self.result["totals"][block]
            self.assertEqual(r["undetected_opposite"],0)
            self.assertEqual(r["undetected_both"],0)
            self.assertEqual((r["active_targets"],r["undetected_sibling_active"]),(26,missing))
            self.assertEqual(r["recoverable_configurations"],52-missing)
        with self.assertRaises(ValueError):
            a.recoverable([[1,1,2,3]],(0,))

    def test_negative_control(self):
        for i in range(9):
            row = self.data["C16"][i]
            self.assertEqual(row[:2], row[2:])
        for uid in set(a.TASKS)-{"C16"}:
            self.assertEqual(len(set(map(a.encoded,self.data[uid][8]))),4)

    def test_visible_disjoint(self):
        for uid,rows in self.data.items():
            self.assertNotEqual(rows[0][0],rows[0][1])
            self.assertEqual(len({a.encoded(e["input"]) for e in self.cases[uid]}),8)
        # C09's displayed input, alone, excludes an additional typing change.
        self.assertEqual(self.result["task"]["C09"]["drift_indices"],[[0],[0]])
        # The nested query is the sole held-out detector of a concomitant dot setting.
        self.assertEqual(self.result["task"]["C23"]["drift_indices"],[[4],[4]])
        # Rightmost coerce is invisible in the supplied prerelease-retaining case.
        self.assertEqual(self.result["task"]["C32"]["drift_indices"],[[],[0,2,3]])

    def test_joint_sets(self):
        groups = self.result["minimum_joint_sets"]
        self.assertEqual([r["size"] for r in groups.values()],[2,1,2,1,2,2])
        self.assertEqual([r["solutions"] for r in groups.values()],[20,5,16,1,16,16])
        for group,info in groups.items():
            ids = group.split("+")
            rows = self.data[ids[0]]
            indices = []
            for label in info["example"]:
                uid,i = label.split("/")
                self.assertIn(int(i),a.HIDDEN)
                indices.append(int(i)+(9 if uid==ids[1] else 0))
            self.assertEqual(a.signatures(rows,indices),4)
            if info["size"]==2:
                self.assertTrue(all(a.signatures(rows,[i])<4 for i in (*a.HIDDEN,*range(10,17))))

    def test_augmented_width_controls(self):
        w = self.result["widths"]
        self.assertEqual(w["original"]["18"],[18,19])
        self.assertEqual(w["original"]["-1"],[-1,*range(46,81)])
        self.assertEqual(w["augmented"],{"18":[18],"-1":[-1]})
        self.assertEqual(w["replace"],w["augmented"])
        self.assertEqual(len(self.probes["C16"]),81)
        self.assertNotEqual(rules.yaml_text(self.probes["C16"],19),
                            rules.yaml_text(self.probes["C16"],18))

    def test_held_out_substitutions(self):
        need = {uid for uid,rows in self.data.items() if a.signatures(rows,a.HIDDEN)<4}
        self.assertEqual(set(self.moves),need)
        self.assertEqual(len(need),12)
        self.assertEqual(sum(m["origin"].startswith("probes/") for m in self.moves.values()),2)
        sep = 0
        adjusted = deepcopy(self.cases)
        for uid,rows in self.data.items():
            hidden = [rows[i] for i in a.HIDDEN]
            if uid in need:
                m = self.moves[uid]
                adjusted[uid][m["remove"]] = m
                self.assertTrue(a.same(*rows[m["remove"]][:2]))
                add = 8 if m["origin"].startswith("probes/") else 10
                self.assertTrue(a.same(m["outputs"],rows[add][:2]))
                hidden[m["remove"]-1] = rows[add]
            self.assertEqual(a.signatures(hidden,range(7)),2 if uid=="C16" else 4)
            sep += sum(not a.same(*r[:2]) for r in hidden)
        self.assertEqual(sep,62)
        for tasks, unique in ((self.cases,98), (adjusted,88)):
            values = {a.encoded(e["input"]) for examples in tasks.values() for e in examples[1:]}
            self.assertEqual(len(values),unique)

    def test_strict_types(self):
        self.assertFalse(a.same(False,0))
        self.assertFalse(a.same([0,1],[1,0]))
        self.assertFalse(a.same(None,"null"))
        self.assertFalse(a.same("x\n","x"))
        self.assertTrue(a.same({"a":1,"b":0},{"b":0,"a":1}))

    def test_reject_tampered_record(self):
        bad = deepcopy(self.data)
        bad["C08"][0][0][0][0] = 0
        with self.assertRaises(ValueError):
            a.validate_task("C08",self.cases["C08"],self.probes["C08"],bad["C08"])
        bad = deepcopy(self.data)
        bad["C31"][10][0] = None
        with self.assertRaises(ValueError):
            a.cross_check(bad,"C31","C32",a.MULTI[-1])
        with self.assertRaises(ValueError):
            a.width_study(self.cases["C16"],self.probes["C16"],{})

    def test_semantics(self):
        self.assertEqual(rules.read_csv('#m\n"yes\n#no",7',True,True),[["yes\n#no",7]])
        self.assertEqual(rules.query({"box":{"tags":["x","y"]}},True,True),
                         "box.tags=x&box.tags=y")
        self.assertEqual(rules.cli(["--grid-size=2","--map.zoom=3"],True,False),
                         {"_":[],"grid-size":2,"gridSize":2,"map.zoom":3})
        self.assertEqual(rules.version("v1.2.3-alpha / 4.5.6-beta",True,True),"4.5.6-beta")
        self.assertEqual(rules.version("v2.4.0-rc.3",True,False),"3.0.0")


if __name__=="__main__":
    unittest.main()
