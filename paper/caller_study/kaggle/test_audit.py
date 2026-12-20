"""Network-free equivalence and ledger tests with an in-memory art-only fixture."""
from __future__ import annotations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .. import design as D
from ..transport import encode, payload, sha
from . import audit as A, pack, worker as W


class GpuContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(encode(pack.roster()))

    def test_notebook_recreates_exact_frozen_input(self):
        nb = pack.notebook(self.spec,"# no calls")
        ns = {}
        exec("".join(nb["cells"][1]["source"]),ns)
        self.assertEqual(ns["study"],self.spec)
        self.assertEqual(A.MANIFEST,sha(encode(self.spec)))
        W.check_jobs(self.spec)
        changed = dict(self.spec,jobs=self.spec["jobs"][::-1])
        with self.assertRaisesRegex(ValueError,"schedule mismatch"):
            W.check_jobs(changed)
        self.assertEqual([len(W.selected(self.spec,f)) for f in D.ABC],[5128]*3)

    def test_each_body_matches_except_offload(self):
        total = 0
        for job,line in zip(D.schedule(),self.spec["jobs"],strict=True):
            stage,part,f,uid = line
            name = D.FAMILIES[f]
            self.assertEqual((job.stage,job.part,job.family,job.item.uid),(stage,part,f,uid))
            original = payload(name,job.item.message,job.item.labels,*D.settings(job.stage))
            linux = W.request(dict(reported=name),*self.spec["messages"][uid],self.spec["settings"][stage])
            self.assertEqual(linux["options"].pop("num_gpu"),99)
            self.assertEqual(original["options"].pop("num_gpu"),0)
            self.assertEqual(original,linux)
            total+=1
        self.assertEqual(total,15384)

    def test_art_only_ledger_and_tamper_detection(self):
        tech = self.spec["preflight"]
        e = self.spec["assets"][0]
        p = dict(model=e["tag"],reported=e["tag"],manifest=e["manifest"],device=1,
                 tokenizer="0"*64,template="1"*64,engine=A.ENGINE,version="0.35.0",quant="Q4_K_M",
                 layers={k:v["digest"][7:] for k,v in e["layers"].items()})
        raw = dict(model=e["tag"],reply='"A"',finish="stop",prompt_n=55,generated_n=3,
                   prompt_ns=50,total_ns=100,ms=10,vram_mib=1)
        records = [dict(request=A.request_hash(p["reported"],m,"AB",(1043+i,0 if i%2==0 else .6,16)),
                        result=raw) for i,m in enumerate(tech)]
        head = dict(profile=p,preflight=records,study=A.MANIFEST)
        fixture = dict(jobs=[["release",0,"s","art"]],messages={"art":[tech[0],"AB"]},
                       settings={"release":[20261215,0,24]},assets=[e],preflight=tech)
        a = dict(event="start",key="release.s.art",sequence=1,local=1,part=0,utc="2000-01-01T00:00:00Z",
                 previous=sha(encode(head)),request=A.request_hash(p["reported"],tech[0],"AB",
                                               fixture["settings"]["release"]))
        b = dict(event="end",utc="2000-01-01T00:00:01Z",start=sha(encode(a)),result=raw,reason=None)
        from gzip import compress
        with TemporaryDirectory() as d:
            root=Path(d)
            W.write(root/"s.json",head)
            def check(first,second):
                data = encode(first)+b"\n"+encode(second)+b"\n"
                (root/"s.jsonl.gz").write_bytes(compress(data,mtime=0))
                return list(A.lane(root,"s",fixture,1,A.date(a["utc"]),A.date(b["utc"])))
            self.assertEqual(check(a,b),[(a,b)])
            for bad in [dict(a,sequence=2),dict(a,request="0"*64),dict(a,previous="0"*64)]:
                with self.assertRaises(ValueError):
                    check(bad,dict(b,start=sha(encode(bad))))
            for bad in [dict(b,start="0"*64),dict(b,result=dict(raw,vram_mib=0)),
                        dict(b,result=dict(raw,generated_n=25)),dict(b,utc="1999-01-01T00:00:00Z")]:
                with self.assertRaises(ValueError):
                    check(a,bad)
