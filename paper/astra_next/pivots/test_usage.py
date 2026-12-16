"""Finite temporal fixtures and wrong-accounting tests. No event files."""
from datetime import datetime,timedelta,timezone
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from unittest.mock import patch

from . import usage as u
from ..disposition.schedule import Journal
from ..migration_usage.test_migration_usage import previous
from ..usage.reader import Receipt,Wave


def stamp(i):
    return (datetime(2026,12,16,6,0,tzinfo=timezone.utc)+timedelta(seconds=i)).isoformat(timespec="microseconds")


def dummy_migrations(status="complete"):
    earlier=previous()
    delta=0 if status=="complete" else 384
    for p in "gt":
        values=earlier["combined_by_profile"][p]
        values["assigned"]+=384
        values["max_output_tokens"]+=155648
        values["received"]+=384-delta
        values["missing"]+=delta
        values["no_record"]+=delta
    old=earlier["combined_by_profile"]
    earlier["combined"]={k:sum(a[k] for a in old.values()) for k in old["q"]}
    earlier.update(as_of_utc=stamp(0),sealed_rosters=33 if not delta else 31,
                   migrations=dict(status=status,profiles={"migrate_"+p:dict(last_record=stamp(-1))
                                                           for p in "gt"}))
    return earlier


def trace(n,begin=1):
    t=0
    seq={p:[] for p in "gt"}
    for block,name in u.design.schedule():
        for _ in range(96):
            if t<n:
                seq[name[-1]].append(Receipt(u.utc(stamp(begin+t)),u.utc(stamp(begin+t+1)),
                                     10**6,20,4,"stop","3.11",None,None,None))
                t+=1
    result={}
    for p,items in seq.items():
        h=dict(wave="pivot_"+p,maximum_output_tokens=30720,frozen_utc=stamp(-100))
        full=len(items)==960
        wave=Wave(h,p,None,[None]*960,items,"ab"*32 if full else None)
        result[wave.name]=Journal(wave,b"prefix" if items and not full else b"")
    return result


class Budget(unittest.TestCase):
    def test_preflight(self):
        self.assertEqual(u.plans()["assignments"],1920)
        with TemporaryDirectory() as folder:
            pins=Path(folder)/"pins"
            pins.write_text("changed")
            with patch.object(u,"PINS",pins),self.assertRaisesRegex(ValueError,"cube pins"):
                u.roster()

    def test_complete(self):
        report=u.audit_totals(dummy_migrations(),trace(1920),stamp(2100))
        self.assertEqual(report["combined"]["assigned"],37414)
        self.assertEqual(report["sealed_rosters"],35)
        self.assertEqual(report["combined"]["missing"],0)
        self.assertEqual(report["pivots"]["totals"]["output_tokens"],7680)
        self.assertEqual(report["pivots"]["status"],"complete")

    def test_unavailable(self):
        for status in ("partial","absent"):
            prev=dummy_migrations(status)
            self.assertEqual(u.audit_totals(prev,trace(0),stamp(500))["pivots"]["status"],"absent")
            with self.assertRaisesRegex(ValueError,"predecessor"):
                u.audit_totals(prev,trace(1),stamp(10000))
        with self.assertRaisesRegex(ValueError,"launch window"):
            u.audit_totals(dummy_migrations(),trace(0),stamp(2999))
        self.assertEqual(u.audit_totals(dummy_migrations(),trace(0),stamp(3000))["combined"]["missing"],1920)

    def test_cutoff(self):
        prev=dummy_migrations()
        with self.assertRaisesRegex(ValueError,"deadline"):
            u.audit_totals(prev,trace(1,3000),stamp(10000))
        with self.assertRaisesRegex(ValueError,"delivery window"):
            u.audit_totals(prev,trace(222),stamp(9299))
        partial=u.audit_totals(prev,trace(222),stamp(9300))
        self.assertEqual(partial["pivots"]["status"],"partial")
        self.assertEqual(partial["combined"]["missing"],1698)
        bad=trace(1920)
        bad[u.design.schedule()[-1][1]].wave.receipts.pop()
        with self.assertRaisesRegex(ValueError,"incomplete seal"):
            u.audit_totals(prev,bad,stamp(10000))
        bad=trace(1920)
        gap=bad[u.design.schedule()[-2][1]]
        gap.wave.receipts.pop()
        gap.wave.events_sha256=None
        with self.assertRaisesRegex(ValueError,"non-prefix"):
            u.audit_totals(prev,bad,stamp(10000))
        prev["combined"]["max_output_tokens"]+=1
        with self.assertRaisesRegex(ValueError,"cube budget"):
            u.audit_totals(prev,trace(1920),stamp(2100))
