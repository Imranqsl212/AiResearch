"""Synthetic settlement with the same short final round and two-profile order."""
from datetime import datetime, timedelta, timezone
from unittest import TestCase

from ..disposition.schedule import Journal
from ..usage.reader import Receipt, Wave
from . import design as d
from .usage import totals

BASE = datetime(2026, 12, 16, 11, tzinfo=timezone.utc)


def stamp(time):
    return time.isoformat(timespec="microseconds")


def earlier():
    def blank(n, tokens):
        return dict(assigned=n, max_output_tokens=tokens, received=n, unresolved=0,
                    no_record=0, missing=0, input_tokens=0, output_tokens=0, client_us=0)
    return dict(assigned_rosters=39, as_of_utc=stamp(BASE), sealed_rosters=39,
                combined=blank(39678, 4523392),
                combined_by_profile=dict(g=blank(17586, 2250000), t=blank(17516, 2126960),
                                         q=blank(4576, 146432)))


def journals(cap=0, start=BASE):
    end = start
    both = {}
    for p in "gt":
        name = "rows_"+p
        h = dict(wave=name, maximum_output_tokens=65504, frozen_utc=stamp(BASE-timedelta(days=1)))
        both[name] = Journal(Wave(h, p, None, [None]*d.N, []))
    for name, lo, hi in d.schedule():
        j = both[name]
        for i in range(lo, hi):
            if cap == 0:
                break
            cap -= 1
            start, end = end, end+timedelta(seconds=1)
            j.wave.receipts.append(Receipt(start,end,10**6,100,10,"stop","3.11",None,None,None))
            j.prefix = b"test"
            if i == d.N-1:
                j.wave.events_sha256 = "0"*64
                j.prefix = b""
    return both


class TestSettlement(TestCase):
    def test_all_assigned(self):
        both = journals(4094)
        r = totals(earlier(), both, stamp(BASE+timedelta(hours=2)))
        self.assertEqual(r["full_rows"]["status"],"complete")
        self.assertEqual((r["assigned_rosters"],r["sealed_rosters"]), (41,41))
        self.assertEqual(r["combined"]["max_output_tokens"], 4654400)
        self.assertEqual(r["combined"]["received"],43772)
        self.assertEqual(r["combined"]["output_tokens"],40940)

    def test_final_round(self):
        end = stamp(BASE+timedelta(hours=7))
        for size in (0,1,128,256,3967,4093):
            j = journals(size)
            r = totals(earlier(),j,end)
            self.assertEqual(r["full_rows"]["status"], "partial" if size else "absent")
            self.assertEqual(r["combined"]["missing"],4094-size)
            with self.assertRaises(ValueError):
                totals(earlier(),j,stamp(BASE+timedelta(hours=2)))

    def test_serial_gate(self):
        earlier_wrong = earlier()
        earlier_wrong["combined"]["unresolved"] = 1
        with self.assertRaises(ValueError):
            totals(earlier_wrong,journals(1),stamp(BASE+timedelta(hours=7)))
        first, second = d.schedule()[:2]
        data = journals(129)
        data[first[0]].wave.receipts.pop()
        self.assertTrue(data[second[0]].received)
        with self.assertRaisesRegex(ValueError,"non-prefix"):
            totals(earlier(),data,stamp(BASE+timedelta(hours=7)))
        with self.assertRaisesRegex(ValueError,"deadline"):
            totals(earlier(),journals(1, datetime.fromisoformat(d.START_BEFORE)),
                   stamp(BASE+timedelta(hours=7)))

    def test_budget(self):
        old = earlier()
        old["assigned_rosters"] += 1
        with self.assertRaises(ValueError):
            totals(old,journals(),stamp(BASE+timedelta(hours=7)))
        data = journals(4094)
        data["rows_g"].wave.header["maximum_output_tokens"] += 1
        with self.assertRaisesRegex(ValueError,"budget"):
            totals(earlier(),data,stamp(BASE+timedelta(hours=7)))
