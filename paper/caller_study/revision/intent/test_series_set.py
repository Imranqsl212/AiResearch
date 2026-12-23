"""Test orchestration with no installed models, replies, external calls or GPUs."""
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from .series_set import generate,MODES

class SupplementTests(TestCase):
    def test_isolated_outputs_and_new_service(self):
        for adapter in (False,True):
            with self.subTest(adapter=adapter),tempfile.TemporaryDirectory() as d:
                root=Path(d)
                profiles=["rnj"] if adapter else ["gemma","olmo"]
                options=dict(loader="rnj-full-attention-v1") if adapter else {}
                data=[dict(mode=m,engine={},binary="unittest",assets=[{"key":k} for k in profiles],
                           offsets={k:0 for k in profiles},seconds=360,stop=4_000_000_000,inputs=[],**options)
                      for m in MODES]
                book=json.loads(generate(dict(variants=data,**options)))
                ns={}
                for cell in book["cells"][:2]:
                    exec("".join(cell["source"]),ns)
                self.assertEqual(ns["study"]["variants"],data)
                where=[]
                called=[]
                final=[]
                class Stub:
                    def __init__(self,r,*args):
                        where.append(r.name)
                    def start(self): pass
                    def stop(self): pass
                ns.update(Path=lambda p:root if p=="/kaggle/working" else Path(p),Machine=Stub,install=lambda *x:None,
                          install_panel=lambda *x:None,digest=lambda f:"unittest",
                          devices=lambda:{0:{},1:{}},platform=type("Host",(),dict(machine=lambda:"x86_64",system=lambda:"Linux")),
                          report=lambda *a:print(*a) if "issue" in a[0].lower() else None,write=lambda *a:None,
                          prepare_rnj=lambda *a:(None,root/"marker"),
                          series=lambda s,p,h,n,e,d:called.append((s["mode"],e["key"],p)),
                          finish=lambda s,p,t,e:final.append((s["mode"],e)))
                exec("".join(book["cells"][-1]["source"]),ns)
                self.assertEqual(final,[(m,{}) for m in MODES])
                self.assertCountEqual(where,[m for m in MODES for k in profiles])
                self.assertCountEqual(called,[(m,k,root/m/"panel") for m in MODES for k in profiles])
