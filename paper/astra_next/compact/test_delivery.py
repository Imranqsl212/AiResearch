"""No network. Synthetic toy archives and a prefix crossing the two-stage boundary."""
from datetime import datetime,timedelta
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import design as d
from . import run,usage
from .. import collect,record
from ..disposition.schedule import Journal
from ..usage.reader import Wave,Receipt
from ..full_rows.test_usage import earlier,journals,stamp,BASE
from ..full_rows.usage import totals as prior_totals

NOW = "2026-12-16T16:00:00.000000+00:00"
AFTER = "2026-12-16T19:00:00.000000+00:00"
PRIOR = "2026-12-16T15:00:00.000000+00:00"


def trial(h,row,start):
    return dict(start,status="received",response="[]",response_sha256=record.digest("[]"),
                reported=h["model"],finished_utc=NOW,seconds=0.2,python="3.11",
                input_tokens=100,output_tokens=4,finish="stop",
                load_ns=1,prefill_ns=1,decode_ns=1)


def stages(n):
    out = {}
    for key in d.WAVES:
        size = d.TOY_N if key.startswith("toy") else d.N
        h = dict(wave=key,maximum_output_tokens=d.LIMIT*size,frozen_utc=PRIOR)
        out[key] = Journal(Wave(h,key[-1],None,[None]*size,[]))
    then = datetime.fromisoformat(NOW)
    for key,lo,hi in d.schedule():
        record = out[key]
        for i in range(lo,hi):
            if not n:
                break
            t,then = then,then+timedelta(seconds=1)
            n -= 1
            record.wave.receipts.append(Receipt(t,then,10**6,100,20,"stop","3.11",0,0,0))
            if i==len(record.wave.rows)-1:
                record.wave.events_sha256="f"*64
            else:
                record.prefix=b"data"
    return out


class Schedule(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prev = prior_totals(earlier(),journals(4094),stamp(BASE+timedelta(hours=2)))
        cls.plans = d.plans()

    def test_cost_and_partials(self):
        for n in (0,1,8,15,16,17,48,655,656):
            r = usage.totals(self.prev,stages(n),AFTER)
            self.assertEqual(r["combined"]["assigned"],44428)
            self.assertEqual(r["combined"]["max_output_tokens"],4906304)
            self.assertEqual(r["combined"]["missing"],656-n)
            self.assertEqual(r["compact"]["toys"]["received"],min(n,16))
            self.assertEqual(r["compact"]["projects"]["received"],max(0,n-16))
            self.assertEqual(r["compact"]["status"],"complete" if n==656 else "partial" if n else "absent")
        broken = stages(17)
        broken["toy_t"].wave.events_sha256 = None
        with self.assertRaisesRegex(ValueError,"toy seals"):
            usage.totals(self.prev,broken,AFTER)

    def test_resume(self):
        data = {k:[(r,None) for r in v] for k,v in self.plans.items()}
        count = 0
        for name,a,b in d.schedule():
            for i in range(a,b):
                self.assertEqual(run.next_block(count),(name,i,b))
                r = data[name][i][0]
                data[name][i] = r,dict(started_utc=NOW,finished_utc=NOW)
                count += 1
            self.assertEqual(run.chronology(data,PRIOR),count)
        self.assertIsNone(run.next_block(count))
        data["toy_t"][7]=(data["toy_t"][7][0],None)
        with self.assertRaisesRegex(ValueError,"delivery order"):
            run.chronology(data,PRIOR)

    def fixture(self):
        root = Path(self.enterContext(TemporaryDirectory()))/"toy_g"
        root.mkdir()
        plan = self.plans["toy_g"]
        with patch.object(d,"bindings",return_value={}):
            h = dict(d.header("toy_g",plan),frozen_utc=PRIOR)
        (root/"freeze.json").write_text(json.dumps(h))
        (root/"plan.jsonl.gz").write_bytes(gzip.compress(record.lines(plan)))
        self.enterContext(patch.object(collect,"identity"))
        self.enterContext(patch.object(collect,"local",side_effect=AssertionError("network")))
        return root

    def test_stop_between_identity_and_dispatch(self):
        root = self.fixture()
        with patch.object(record,"utc",return_value=d.STOP),patch.object(collect,"send") as send:
            run.deliver(root,8,d.STOP)
            send.assert_not_called()
        self.assertFalse((root/"events.jsonl").exists())

    def test_uncertainty(self):
        root = self.fixture()
        with patch.object(record,"utc",return_value=NOW),patch.object(collect,"send",side_effect=OSError) as send:
            with self.assertRaises(OSError):
                run.deliver(root,8,d.STOP)
            with self.assertRaisesRegex(ValueError,"nonterminal receipt"):
                run.deliver(root,8,d.STOP)
            self.assertEqual(send.call_count,1)

    def test_delivery(self):
        root = self.fixture()
        with patch.object(record,"utc",return_value=NOW),patch.object(collect,"send",side_effect=trial),\
             patch("builtins.print"):
            run.deliver(root,3,d.STOP)
            self.assertTrue((root/"events.jsonl").exists())
            run.deliver(root,5,d.STOP)
        self.assertEqual(len(record.finished(root)[1]),8)
        self.assertFalse((root/"events.jsonl").exists())
