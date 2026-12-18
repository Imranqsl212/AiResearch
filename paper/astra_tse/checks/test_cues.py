"""Limits of a four-choice outcome and negative checks on the historical extract."""
from collections import Counter
from hashlib import sha256
from itertools import product
import re
import unittest

from ..analysis import cues
from .cues import decode, schedules


class PresentationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = cues.load()
        cls.python = [r for r in cls.records if r["wave"]=="transfer_t"]
        cls.full = next(r for r in cls.python
                        if r["meta"]["view"]=="posterior" and r["meta"]["n"]==9)

    def test_partition(self):
        counts = Counter(cues.kind("".join(p)) for p in product("01", repeat=4))
        self.assertEqual(counts, dict(optimal=1,opposite=1,constant=2,output=2,rate=2,mixed=8))
        self.assertEqual(cues.kind("1001"), "optimal")
        self.assertEqual(cues.kind("0110"), "opposite")
        with self.assertRaises(ValueError):
            cues.kind("10?1")

    def test_changed_display_or_rate(self):
        suffix = self.full["suffix"]
        altered = suffix.replace("matches out of 10: 9","matches out of 10: 1")
        with self.assertRaisesRegex(ValueError, "visible count"):
            decode(dict(self.full,suffix=altered))
        altered = re.sub(r"A=./10 B=./10","A=5/10 B=5/10",suffix)
        with self.assertRaisesRegex(ValueError, "probability fields"):
            decode(dict(self.full,suffix=altered))

    def test_missing_or_reused_unit(self):
        r = self.full
        with self.assertRaisesRegex(ValueError, "duplicate"):
            cues.analyze([r,r])
        with self.assertRaisesRegex(ValueError,"schedule|roster"):
            schedules("transfer_t",[item for item in self.python if item!=r])

    def test_formatting_alone_cannot_recover_choice(self):
        answer = self.full["response"]
        other = dict(self.full,response=answer+"\n",
                     response_sha256=sha256((answer+"\n").encode()).hexdigest())
        self.assertNotEqual(answer,other["response"])
        self.assertEqual(cues.choose(self.full),cues.choose(other))
        with self.assertRaisesRegex(ValueError,"stored reply"):
            decode(dict(other,response_sha256=self.full["response_sha256"]))

    def test_changed_runner(self):
        suffix = self.full["suffix"]
        other = "Iris" if "Today Opal " in suffix else "Opal"
        altered = re.sub(r"Today (Opal|Iris) ", "Today "+other+" ", suffix)
        with self.assertRaisesRegex(ValueError,"distractor"):
            decode(dict(self.full,suffix=altered))

    def test_unpaired_side(self):
        first = dict(view="raw",low=1,project="U01",task="U01",start=0,decisions="1001")
        later = dict(first,view="posterior",decisions="1000")
        comp = cues.changes([first,later],"raw",1)
        self.assertEqual(comp["units"]["lost"],1)
        self.assertEqual(comp["pairs"]["both"],1)
        self.assertEqual(comp["pairs"]["net"],-1)
