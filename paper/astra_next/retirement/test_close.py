"""Check the release-specific decision, order and absence rules on synthetic data."""
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import patch

from . import close
from ..disposition.schedule import Journal
from ..usage.reader import Receipt, Wave


class StopTests(TestCase):
    def samples(self):
        decision = close.order()
        base = decision-timedelta(seconds=273)
        ready = base-timedelta(seconds=1)
        groups = {}
        for p in "gt":
            header = dict(wave="wording_"+p, frozen_utc=(base-timedelta(seconds=2)).isoformat(
                timespec="microseconds"),maximum_output_tokens=320*1152)
            w = Wave(header,p,None,[None]*320,[])
            groups[w.name] = Journal(w,b"fixture")
        k = 0
        for i,name in close.plan.schedule()[:10]:
            for _ in range(32):
                start = base+timedelta(seconds=k)
                groups[name].wave.receipts.append(Receipt(start,start,0,1,1,"stop","fixture",0,0,0))
                k += 1
        end = (base+timedelta(seconds=k)).isoformat(timespec="microseconds")
        return groups,decision,ready,end

    def test_omissions_are_unknown(self):
        out = close.exact_prefix(*self.samples())
        self.assertEqual(out["status"],"partial")
        self.assertEqual(out["totals"]["missing"],320)
        self.assertEqual(out["totals"]["received"],320)

    def test_cannot_move_or_reorder(self):
        j,d,b,e = self.samples()
        with self.assertRaisesRegex(ValueError,"fifth project"):
            close.exact_prefix(j,d+timedelta(seconds=20),b,e)
        r = j["wording_g"].received
        r[12],r[13] = r[13],r[12]
        with self.assertRaisesRegex(ValueError,"chronology"):
            close.exact_prefix(j,d,b,e)
        r.pop()
        with self.assertRaisesRegex(ValueError,"prefix"):
            close.exact_prefix(j,d,b,e)

    def test_late_delivery(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root/"rosters/demo"
            folder.mkdir(parents=True)
            for part in ("freeze.json","plan.jsonl.gz"):
                (folder/part).touch()
            wave = Wave(dict(wave="demo",frozen_utc="2026-12-15T18:00:00.000000+00:00"),
                        "t",None,[])
            fake = NS(PINS=root/"rosters.sha256",roster=lambda:{"demo":wave})
            self.assertIn("demo",close.unused(fake,close.order()))
            (folder/"events.jsonl").touch()
            with self.assertRaisesRegex(ValueError,"dispatch"):
                close.unused(fake,close.order())

    def test_edited_decision(self):
        with patch.object(close,"PIN","0"*64):
            with self.assertRaisesRegex(ValueError,"decision"):
                close.order()
