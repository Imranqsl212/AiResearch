"""Test ordering and upper bounds without opening any actual journal."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import usage as u
from ..disposition.schedule import Journal
from ..pivots.test_usage import stamp, dummy_migrations, trace as earlier
from ..pivots.usage import audit_totals as prior
from ..usage.reader import Receipt,Wave


def trace(n,begin=2001):
    seq = {p:[] for p in "gt"}
    for block,name in u.design.schedule():
        for _ in range(u.design.N):
            if n:
                seq[name[-1]].append(Receipt(u.utc(stamp(begin)),u.utc(stamp(begin+1)),
                                             10**6,10,4,"stop","3.11",None,None,None))
                n -= 1
                begin += 1
    out = {}
    for p,items in seq.items():
        h = dict(wave="identity_"+p,maximum_output_tokens=25984,frozen_utc=stamp(-100))
        full = len(items)==812
        wave = Wave(h,p,None,[None]*812,items,"ab"*32 if full else None)
        out[wave.name] = Journal(wave,b"prefix" if items and not full else b"")
    return out


class Budget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prev = prior(dummy_migrations(),earlier(1920),stamp(2000))

    def test_preflight(self):
        self.assertEqual(u.plans()["assignments"],1624)
        with TemporaryDirectory() as folder:
            path = Path(folder)/"pins"
            path.write_text("changed")
            with patch.object(u,"PINS",path),self.assertRaisesRegex(ValueError,"identity pins"):
                u.roster()

    def test_complete(self):
        report = u.audit_totals(self.prev,trace(1624),stamp(4000))
        self.assertEqual(report["combined"]["assigned"],39038)
        self.assertEqual(report["combined"]["max_output_tokens"],3786112)
        self.assertEqual(report["combined"]["missing"],0)
        self.assertEqual(report["sealed_rosters"],37)
        self.assertEqual(report["identity"]["status"],"complete")
        self.assertEqual(report["identity"]["totals"]["output_tokens"],6496)

    def test_chronology(self):
        with self.assertRaisesRegex(ValueError,"predecessor"):
            u.audit_totals(self.prev,trace(1,100),stamp(10000))
        with self.assertRaisesRegex(ValueError,"deadline"):
            u.audit_totals(self.prev,trace(1,5100),stamp(10000))
        with self.assertRaisesRegex(ValueError,"launch window"):
            u.audit_totals(self.prev,trace(0),stamp(5099))
        self.assertEqual(u.audit_totals(self.prev,trace(0),stamp(5100))["combined"]["missing"],1624)
        prev = prior(dummy_migrations("absent"),earlier(0),stamp(2000))
        self.assertEqual(u.audit_totals(prev,trace(0),stamp(3000))["identity"]["status"],"absent")
        with self.assertRaisesRegex(ValueError,"predecessor"):
            u.audit_totals(prev,trace(1),stamp(10000))

    def test_cutoff(self):
        with self.assertRaisesRegex(ValueError,"delivery window"):
            u.audit_totals(self.prev,trace(323),stamp(8999))
        partial = u.audit_totals(self.prev,trace(323),stamp(9000))
        self.assertEqual(partial["identity"]["status"],"partial")
        self.assertEqual(partial["combined"]["missing"],1301)
        bad = trace(1624)
        bad[u.design.schedule()[-1][1]].wave.receipts.pop()
        with self.assertRaisesRegex(ValueError,"incomplete seal"):
            u.audit_totals(self.prev,bad,stamp(10000))
        alt = dict(self.prev,combined=dict(self.prev["combined"],max_output_tokens=0))
        with self.assertRaisesRegex(ValueError,"identity budget"):
            u.audit_totals(alt,trace(1624),stamp(4000))
