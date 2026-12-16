"""Exercise the information boundary and reassemble recorded outcomes."""
from itertools import permutations
import unittest

from .case_test import CLAUSE, analyze, passes, transform
from .independent import HAND
from .pipeline import report
from .probes import orders, verify
from .public import changes, eligible, decide, offer
from .search import bm25, frequencies, rank, run as ranks, words


class TestControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = verify()
        cls.data = orders("g")

    def ask(self, f, x):
        return self.entries[f.key(x)]["result"]

    def test_hand_values(self):
        reached = set()
        for m, task in self.data.values():
            key = (m["uid"], m["start"])
            reached.add(key)
            actual = [(c.name, self.ask(c.original, task.args)["output"],
                       self.ask(c.proposed, task.args)["output"]) for c in changes(task)]
            self.assertEqual(actual, HAND[key[0]][key[1]])
        self.assertEqual(len(reached), 6)

    def test_no_call_if_keep(self):
        for _, task in self.data.values():
            if not task.change:
                self.assertEqual(offer(task, lambda *a:self.fail("unneeded call")), [])

    def test_ambiguity(self):
        for m, task in self.data.values():
            if m["uid"] == "U07" and task.change:
                choices = offer(task, self.ask)
                self.assertEqual(len(choices), 2)
                for order in permutations(choices):
                    self.assertIsNone(decide(order, "unique"))
                    self.assertNotEqual(decide(order, "first"), decide(order, "last"))
                    self.assertEqual(decide(order, "named", "strip_punc").name, "strip_punc.all")
                self.assertRaises(ValueError, decide, choices, "unique", "strip_punc")
                self.assertRaises(ValueError, decide, choices, "named")

    def test_evidence(self):
        def ok(v):
            return {"status":"ok", "output":v}
        self.assertTrue(eligible(0, ok(False), ok(0)))
        self.assertFalse(eligible(1, ok(False), ok(0)))
        self.assertFalse(eligible(1, ok(1), ok(1)))
        self.assertFalse(eligible(1, ok(1), {"status":"exception"}))
        self.assertIsNone(transform("", ["Text"]))
        self.assertIsNone(transform(CLAUSE, ["Ä"]))
        self.assertIsNone(transform(CLAUSE, ["123"]))
        self.assertEqual(transform(CLAUSE, ["aB!?"]), ["Ab!?"])
        self.assertTrue(passes(ok("wOrd."), ok("WoRD.")))
        self.assertFalse(passes(ok("wOrd."), ok("wOrd.")))
        self.assertFalse(passes(ok(True), ok(True)))

    def test_extra_probe(self):
        d = analyze()
        self.assertEqual(d["overlaps"]["U07"]["matching_calls"], {})
        self.assertEqual(d["calls"], 6)
        self.assertEqual(len(d["eligible"]), 4)
        for item in d["eligible"].values():
            self.assertEqual(item["selected"], "strip_punc.all")
            self.assertEqual(item["retained"], {"strip_punc.all":[True,True],
                                                 "lowerstrip.all":[False,False]})

    def test_ties(self):
        self.assertEqual(words("barTV_21-a4 //D"), ["bar","tv","21","a4","d"])
        docs = {p:frequencies(words(p), ["a"]) for p in ("X","W","Y","a")}
        scores = bm25(docs, ["a"])
        self.assertEqual(scores["Y"], 0)
        self.assertAlmostEqual(scores["a"], 1.203972804326, 11)
        self.assertEqual(rank(scores,"W"), dict(total=4,best=2,worst=4,asc=2,desc=4))
        self.assertRaises(ValueError, bm25, docs, ["a","a"])

    def test_pipeline(self):
        values = report()["routes"]
        self.assertEqual(values["open"]["filtered"]["by_task"], {"U01":0, "U07":4, "U09":4})
        for k, row in values.items():
            for method, c in row.items():
                self.assertLessEqual(c["repair"], row["perfect"]["repair"])
                self.assertEqual(c["guarded_keep"], 12)
                self.assertEqual(c["strict_keep"]*2, c["passed_path"])
        self.assertEqual(values["open"]["last"]["changed_neighbor"], 4)
        self.assertEqual(values["source_asc"], values["source_desc"])
        self.assertEqual(values["source_asc"]["filtered"]["repair"], 4)
        self.assertEqual(values["source_asc"]["perfect"]["repair"], 8)

    def test_rank_sums(self):
        data = ranks()
        for method in data["ranks"]:
            for row in data["ranks"][method].values():
                self.assertEqual(row["best"]+row["worst"],row["asc"]+row["desc"])
                self.assertLessEqual(row["best"], min(row["asc"],row["desc"]))
                self.assertLessEqual(max(row["asc"],row["desc"]),row["worst"])
        totals = [sum(c[key] for c in data["calls"]["source"].values() if c["docs"] > 1)
                  for key in ("docs", "source_bytes")]
        self.assertEqual(totals,[346,5268081])
