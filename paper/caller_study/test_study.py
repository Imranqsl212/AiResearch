"""Offline contract checks. No model access or new test inputs."""
import csv
from fractions import Fraction as F
from itertools import islice
from pathlib import Path
import tempfile
import unittest

from paper.astra_tse.future import grade as G
from . import design as D, endpoints as E, ledger as L
from .audit.check import reference,check_return,COLUMNS
from .audit.packet import material,ARCHIVE
from .execute import panels
from .guard import hold,critical,short_hold,short_critical
from .lock import verify
from .transport import encode,ENGINE_SHA,WEIGHTS,MANIFESTS,FAMILIES


class Design(unittest.TestCase):
    def test_locked(self):
        self.assertEqual(len(verify(complete=True)),64)

    def test_semantic_vs_synthetic(self):
        release = list(D.releases())
        self.assertEqual(len(release),600)
        oracle = E.release_scores([(x,D.release_target(x.meta)) for x in release])
        o = E.release_decision(oracle,True)
        self.assertTrue(o["passes"])
        self.assertEqual(o["scores"]["inference"],240)
        self.assertFalse(o["supports"])
        constant = E.release_scores([(x,"A") for x in release])
        co = E.release_decision(constant,True)
        self.assertEqual(co["scores"]["orders"],120)
        self.assertEqual(co["scores"]["inference"],120)
        self.assertFalse(co["passes"])
        self.assertEqual(co["scores"]["inference_same"],120)
        selective = E.release_scores([(x,D.release_target(x.meta) if x.arm in ("keep","change")
                                       else "B") for x in release])
        self.assertTrue(E.release_decision(selective,True)["supports"])
        self.assertFalse(E.release_decision(selective,False)["supports"])
        self.assertEqual(E.deletion(E.by_namespace(selective))["estimate"],F(1,2))
        self.assertEqual(len(E.by_namespace(selective)),54)

    def test_missing_is_not_a_letter_or_stability(self):
        any_msg = next(D.releases())
        self.assertEqual(E.reply(any_msg,dict(reply=' "B"\n',finish="stop")),"B")
        for reply,finish in (("A","stop"),('["B"]',"stop"),('"A"',"length"),('"Q"',"stop"),
                             ('"A" because',"stop"),('null',"stop")):
            self.assertIsNone(E.reply(any_msg,dict(reply=reply,finish=finish)))
        missing = {i:None for i in range(120)}
        complete = {i:"A" for i in missing}
        self.assertEqual(E.stability([missing]*3)["unanimous"],0)
        self.assertEqual(E.stability([complete]*3)["pair_same"],360)
        r = E.stability([complete,missing,complete])
        self.assertEqual((r["pair_valid"],r["unanimous"]),(120,0))

    def test_held_output_counterexamples(self):
        msgs = list(D.transfers())
        self.assertEqual(len(msgs),960)
        self.assertEqual(sum(x.meta["first"] for x in msgs),480)
        self.assertEqual(sum(x.meta["first"] and x.meta["order"] for x in msgs),240)
        toy = [(1,2),(0,0),(1,1),(3,4)]
        for x in msgs:
            k = D.c_target(x.meta)
            self.assertEqual(k,D.read_transfer(x.message))
            if x.arm!="order":
                self.assertEqual(E.transfer_loss(x,k,toy)["model"],2)
                self.assertEqual(E.transfer_loss(x,"B" if k=="A" else "A",toy)["model"],18)
                self.assertEqual(E.transfer_loss(x,None,toy)["model"],40)

    def test_old_mapping_and_all_routing_prompts(self):
        with (D.OLD/"results/holdout_calls.csv").open(encoding="utf-8",newline="") as f:
            table = list(csv.DictReader(f))
        self.assertEqual(panels(table),G.tests())
        with self.assertRaises(ValueError):
            panels(table[:-1])
        controls,blocks = E.routing_blocks([(x,E.classify(x,None)[0][0]) for x in D.routing(True)])
        self.assertEqual(set(controls.values()),{112})
        self.assertEqual(blocks,{"falcon":{"both":32},"msgpack":{"both":16},"simplejson":{"both":16}})

    def test_packet_only_contains_inputs_and_local_crosscheck(self):
        self.assertEqual(material(),ARCHIVE.read_bytes())
        ref = reference()
        self.assertEqual(ref["overall","all"],(F(1,4),F(3,20),F(7,20)))
        with tempfile.TemporaryDirectory() as d:
            file = Path(d)/"fixture.csv"
            with file.open("w") as f:
                w = csv.writer(f)
                w.writerow(COLUMNS)
                for k,r in ref.items():
                    w.writerow(k+r)
            self.assertFalse(check_return(file,ref))
            text = file.read_text()
            file.write_text(text.replace("overall,all,1/4","overall,all,0.1"))
            self.assertEqual(check_return(file,ref),[("overall","all","fixed")])
            file.write_text(text.replace("overall,all,1/4","overall,all,=1/4"))
            with self.assertRaises(ValueError):
                check_return(file,ref)


class Provenance(unittest.TestCase):
    def test_cpu_pause_only_without_model(self):
        from .guard import single_capacity
        from .transport import Local,Guarded
        class Solo:
            singles = True
        with self.assertRaisesRegex(ValueError,"no model"):
            Local(Solo())
        s = dict(ac=True,battery=100,thermal=1,pressure=1,available_pct=48,
                 free_inactive_mib=1700,out_mib_s=0,busy_pct=64.9,other_max_core_pct=120,
                 own_rss_mib=0,disk_free_mib=18*1024)
        self.assertEqual(short_hold(s),["cpu"])
        self.assertTrue(single_capacity(s,short_hold(s)))
        self.assertFalse(single_capacity(s,["cpu","stale"]))
        for k,v in dict(ac=False,battery=29,thermal=2,pressure=2,available_pct=47,
                        free_inactive_mib=1699,out_mib_s=.01,busy_pct=65,other_max_core_pct=150,
                        own_rss_mib=1,disk_free_mib=18*1024-1).items():
            r = {**s,k:v}
            self.assertFalse(single_capacity(r,short_hold(r)))
        from unittest.mock import Mock,patch
        mock_guard = Mock()
        mock_guard.wait_green.return_value = True
        with patch("time.monotonic",return_value=12):
            self.assertTrue(Guarded.before_worker(mock_guard,10))
        mock_guard.rest.assert_called_once_with(4)

    def test_extra_reserve(self):
        from .transport import COLD_FLOOR,room
        for f,(mib,pct) in COLD_FLOOR.items():
            s = dict(free_inactive_mib=mib,available_pct=pct,pressure=1,out_mib_s=0)
            samples = [(t,(),s) for t in range(3)]
            self.assertTrue(room(samples,f,-1))
            self.assertFalse(room(samples,f,0))
            self.assertFalse(room(samples[:2],f,-1))
            self.assertFalse(room([*samples[:2],(2,("cpu",),s)],f,-1))
            for k,v in (("free_inactive_mib",mib-1),("available_pct",pct-1),("pressure",2),
                        ("out_mib_s",0.01)):
                self.assertFalse(room([*samples[:2],(2,(),{**s,k:v})],f,-1))
        self.assertTrue(room(samples,"s",-1))
        self.assertFalse(room([(t,(),dict(s,free_inactive_mib=2010)) for t in range(3)],"g",-1))

    def test_fake_rows_detect_drift(self):
        job,other = islice(D.schedule(),2)
        f = job.family
        profile = dict(model=FAMILIES[f],reported=FAMILIES[f],manifest=MANIFESTS[f],
                       engine=ENGINE_SHA,layers=dict(model=WEIGHTS[f]),version="0.35.0",
                       quant="test",tokenizer="c"*64,template="a"*64)
        a = L.start_event(L.initial(),job,profile,"2026-12-20T05:11:00.022Z",1)
        b = L.terminal(a,"2026-12-20T05:11:01.033Z",reason="interrupted")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"test.jsonl"
            def trace(rows):
                src.write_bytes(b"".join(encode(row)+b"\n" for row in rows))
                return list(L.audit(src,[job,other]))
            self.assertEqual(len(trace([a,b])),1)
            for rows in ([a],[a,b,a,b],[{**a,"request":"0"*64},b],[a,{**b,"start":"1"*64}],
                         [a,{**b,"utc":"2026-12-20T00:00:00Z"}],[a,{**b,"reason":"made-up"}]):
                with self.assertRaises(ValueError):
                    trace(rows)

    def test_pause_and_emergency(self):
        green = dict(ac=True,battery=80,thermal=0,pressure=1,available_pct=60,
                     out_mib_s=0,busy_pct=20,other_max_core_pct=32,own_rss_mib=400,disk_free_mib=20000)
        self.assertFalse(hold(green))
        self.assertFalse(critical(green))
        for flag,value in dict(ac=False,battery=29,thermal=1,pressure=2,available_pct=32,
                               out_mib_s=0.51,busy_pct=45,other_max_core_pct=150,
                               own_rss_mib=1850,disk_free_mib=10239).items():
            self.assertTrue(hold({**green,flag:value}))
        for flag,value in dict(thermal=2,pressure=4,available_pct=17,out_mib_s=20.1,
                               own_rss_mib=2100,disk_free_mib=8191).items():
            self.assertTrue(critical({**green,flag:value}))

    def test_bounded_mode_tightens_memory(self):
        ok = dict(ac=True,battery=82,thermal=1,pressure=1,available_pct=52,
                  free_inactive_mib=1820,out_mib_s=0,busy_pct=30,other_max_core_pct=80,
                  own_rss_mib=500,disk_free_mib=20000)
        self.assertEqual(hold(ok),["thermal"])
        self.assertFalse(short_hold(ok))
        for key,value in dict(thermal=2,pressure=2,available_pct=39,free_inactive_mib=1399,
                              disk_free_mib=14000,own_rss_mib=1750,out_mib_s=0.01,busy_pct=45).items():
            self.assertTrue(short_hold({**ok,key:value}))
        for key,value in dict(thermal=2,pressure=4,available_pct=24,free_inactive_mib=849,
                              disk_free_mib=12000,own_rss_mib=1900,out_mib_s=8.1).items():
            self.assertTrue(short_critical({**ok,key:value}))


if __name__=="__main__":
    unittest.main()
