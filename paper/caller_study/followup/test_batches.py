"""Exercise the quota boundary, non-overlap, and transitions without remote writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from unittest import TestCase
from types import SimpleNamespace
from datetime import timedelta
import json

from . import batches as b, queue_gpu as q


class Budget(TestCase):
    def test_allows_exactly_two_slots(self):
        self.assertIsNone(q.limits(88560,[16800,16800],19000))
        self.assertEqual(q.limits(88560,[16800],19000),(18700,19000))
        self.assertIsNone(q.limits(18000,[14000],9000))
        self.assertIsNone(q.limits(4000,[],9000))

    def test_dynamic_limit(self):
        for balance in range(0,88561,79):
            for caps in ([],[8400],[11200,16800]):
                x=q.limits(balance,caps,30500)
                if x:
                    internal,external=x
                    self.assertGreater(internal,0)
                    self.assertLess(internal,external)
                    self.assertLessEqual(external,30500)
                    self.assertGreaterEqual(balance-sum(caps)-external,3600+q.SLOP)
                    self.assertLess(len(caps),2)

    def test_jobs(self):
        seen={}
        for key,(profiles,kind,lo,hi,cap) in b.JOBS.items():
            self.assertGreater(cap,hi-lo if kind!="extended" and kind!="prior" else 1000)
            for profile in profiles:
                self.assertIn(profile,b.pack.catalog())
                uses=seen.setdefault((kind,profile),set())
                self.assertFalse(uses.intersection(range(lo,hi)))
                uses.update(range(lo,hi))
        for (kind,profile),indices in seen.items():
            if kind!="extended":
                self.assertEqual(indices,set(range(9600 if kind=="prior" else 5760)))

    def test_low_disk_stops_before_contacting_kaggle(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            api=Mock(spec=["kernels_status","kernels_push"])
            reset=q.now()+timedelta(days=2)
            with patch.object(q.shutil,"disk_usage",return_value=SimpleNamespace(free=7*2**30)), \
                 self.assertRaisesRegex(ValueError,"low disk"):
                q.process(api,path,"testuser",reset)
            self.assertEqual(api.mock_calls,[])
            self.assertFalse((path/"submissions").exists())

    def test_dry_run(self):
        # Simulate two completed jobs, then a last partial budget without a real push.
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            user="testuser"
            reset=q.now()+timedelta(days=2)
            v=SimpleNamespace(status="COMPLETE")
            api=SimpleNamespace(kernels_status=lambda ref:v,
                kernels_push=lambda *a,**kw: SimpleNamespace(error=None))
            with patch.object(q,"retrieve",return_value=("SAVED",1,1)), \
                 patch.object(q,"quota",side_effect=[6300,3800]), \
                 patch.object(q.shutil,"disk_usage",return_value=SimpleNamespace(free=7*2**30+1)), \
                 patch.object(q.time,"sleep"), patch.object(q,"report"), \
                 patch.dict(b.JOBS,{"prior-seven":b.JOBS["prior-seven"]},clear=True):
                q.process(api,path,user,reset)
            jobs=json.loads((path/"queue.json").read_text())["jobs"]
            self.assertEqual(jobs["prior-seven"]["limit"],2600)
            self.assertEqual(jobs["prior-seven"]["status"],"SAVED")
            self.assertEqual(len(jobs),3)
