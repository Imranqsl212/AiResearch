"""Synthetic tests only. No experimental files required."""
from copy import deepcopy
import unittest

from ..record import dump,wire
from .design import rows,validate,N,schedule,projects
from .score import bounds,loss,summarize,target
from .run import chronology


def event(action):
    return dict(status="received",finish="stop",response=dump(dict(answer=action)))


class Identity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = rows("g")
        cls.opt = [(r,event(target(r["meta"]))) for r in cls.r]
        cls.report = summarize(cls.opt)

    def test_fixed(self):
        sample = rows("t")
        public = {r["prompt"] for r in self.r}
        self.assertEqual(len(self.r),812)
        self.assertEqual(len(public),812)
        self.assertEqual(public,{r["prompt"] for r in sample})
        self.assertEqual(len(projects()),29)
        self.assertEqual(len(schedule()),58)
        for row in self.r:
            self.assertNotIn("meta",wire(row,"candidate"))
            self.assertLess(len(row["prompt"].encode()),1800)

    def test_drift(self):
        b = deepcopy(self.r[:N])
        b[3]["prompt"] += " "
        with self.assertRaises(ValueError):
            validate(b)
        with self.assertRaises(ValueError):
            validate(b[:-1]+[b[2]])

    def test_truth(self):
        for row in self.r:
            m = row["meta"]
            self.assertEqual(loss(m,"ASK"),3)
            self.assertEqual(loss(m,None),10)
            if m["producer"] is None:
                self.assertEqual((loss(m,"A"),loss(m,"B")),(5,5))
            else:
                self.assertEqual(loss(m,m["producer"]),10-m["q"])
                self.assertEqual(loss(m,target(m)),1)
        a = self.report
        self.assertEqual(a["perfect_projects"],29)
        self.assertEqual(a["edges"]["background"]["changed_valid"],0)
        self.assertEqual(a["edges"]["active"]["changed_valid"],116)
        self.assertEqual(a["edges"]["q"]["changed_valid"],348)
        self.assertTrue(a["direction"])

    def test_script_copies_contrast(self):
        a = self.report["all"]
        self.assertEqual(a["presence"]["effects"],a["ideal"]["effects"])
        self.assertEqual(a["model"],a["ideal"])
        self.assertEqual(a["use_q"]["effects"]["interaction"],"0")
        self.assertEqual(a["follow"]["effects"]["shared_gain"],"-2")
        for q in ("1","9"):
            c = self.report["content"]
            self.assertEqual(c["ideal"]["by_q"][q]["value"],"4")
            self.assertEqual(c["presence"]["by_q"][q]["value"],"0")
            self.assertEqual(c["follow"]["by_q"][q]["value"],"4" if q=="9" else "-4")
        self.assertEqual(c["model"]["six"],58)
        self.assertTrue(c["model"]["both"])
        self.assertFalse(c["presence"]["both"])

    def test_bad_response(self):
        bad = dict(status="received",finish="stop",response='{"answer":"A","answer":"B"}')
        a = summarize([(r,bad) for r in self.r])
        for x in a["all"]["model"]["cells"].values():
            self.assertEqual((x["invalid"],x["mean"]),(x["calls"],"10"))
        self.assertEqual(a["all"]["fallback"],a["all"]["ask"])
        self.assertEqual(a["perfect_projects"],0)
        self.assertFalse(a["content"]["model"]["both"])

    def test_partial(self):
        b = bounds([(r,None) for r in self.r])
        self.assertEqual(b["bounds"]["shared_gain"],["-10","10"])
        self.assertEqual(b["bounds"]["interaction"],["-20","20"])
        a = [(r,None if r["meta"]["producer"] is None else e) for r,e in self.opt]
        self.assertEqual(bounds(a)["bounds"]["interaction"],["-1","9"])
        with self.assertRaises((TypeError,ValueError)):
            summarize(a)

    def test_serial_delivery(self):
        a = {p:[(r,None) for r in rows(p)] for p in "gt"}
        first = schedule()[0][1][-1]
        self.assertEqual(chronology(a,""),0)
        t = "2026-12-16T01:00:00+00:00"
        slot = a[first]
        e = dict(started_utc=t,finished_utc=t)
        slot[1] = (slot[1][0],e)
        with self.assertRaises(ValueError):
            chronology(a,"")
        slot[0] = (slot[0][0],e)
        self.assertEqual(chronology(a,""),2)
        with self.assertRaises(ValueError):
            chronology(a,"2026-12-16T01:00:01+00:00")
        slot[0] = (slot[0][0],dict(e,started_utc="2026-12-16T07:25:00+00:00"))
        with self.assertRaises(ValueError):
            chronology(a,"")
