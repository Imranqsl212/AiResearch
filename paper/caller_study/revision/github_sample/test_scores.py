"""Synthetic unit tests of grouping, links, decision weights and file holdout."""
import ast
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import random
import unittest

from . import choices, extract, links, layout as ab, transport_scores as cd
from ..extension import external as old


class LayoutTest(unittest.TestCase):
    def test_unread_archives(self):
        a=dict(split="payload",eligible=True,n=4,C_errors=3,adaptive_errors=1)
        b=dict(a,n=1,C_errors=0,adaptive_errors=0)
        use=[a,b,dict(a,split="file"),dict(a,eligible=False)]
        low,mid,high=ab.attrition(use,2)
        self.assertEqual((low["observed"],low["lower_pp"],low["upper_pp"]),(2,25,25))
        self.assertIsNone(low["break_even_pp"])
        self.assertEqual((mid["break_even_pp"],mid["upper_pp"]),(-50,50))
        self.assertEqual((high["lower_pp"],high["upper_pp"],high["break_even_pp"]),
                         (-37.5,62.5,-25))
        undefined,one=ab.attrition([],1)
        self.assertIsNone(undefined["upper_pp"])
        self.assertEqual((one["lower_pp"],one["upper_pp"]),(-100,100))

    def test_same_as_first(self):
        values=[b'{"a": 1}',b'{"b": 2}',b'{"b":2}',b'{"a":1, "b":2}',b'{"b": 2, "a": 1}',
                b'[]',b'{}',b'[2,3]',b'[0, 2]',b'[2,  3]']
        rng=random.Random(61)
        for _ in range(75):
            selected={b:[1]*rng.randint(1,4) for b in rng.sample(values,rng.randint(0,len(values)))}
            rows,stats=old.score_a(selected)
            observed,ref=ab.grouped({old.sha(b):extract.assertion_features(b) for b in selected},
                                    Counter({old.sha(b):len(v) for b,v in selected.items()}))
            self.assertEqual(rows,[{k:v for k,v in x.items() if k!="training"} for x in observed])
            self.assertEqual(stats,{k:ref[k] for k in stats})

    def test_other_files(self):
        x={"a":dict(L=1,C=0,payload="group"),"b":dict(L=0,C=1,payload="group"),
           "c":dict(L=0,C=1,payload="other")}
        paths={"f":["a","a","c"],"g":["b","c"]}
        rows,stats=ab.files_held_out(x,paths)
        self.assertEqual([r["training"] for r in rows],[1]*4)
        self.assertEqual([r["choice"] for r in rows],["L","L","L","C"])
        self.assertEqual((stats["gained"],stats["lost"],stats["n"]),(2,1,4))
        rows,stats=ab.files_held_out(x,{"f":["a"],"g":["b"]})
        self.assertEqual((len(rows),stats["skipped"]),(0,2))

    def test_empty(self):
        res,drop,global_test=ab.frame_a("E",[])
        self.assertEqual(res["decision"],"inconclusive")
        self.assertTrue(res["sparse"])
        self.assertEqual((drop,global_test),([],[]))
        self.assertIsNone(res["sensitivity"]["file"]["reduction_pp"])

    def test_copy(self):
        groups={"a":dict(payload="1",L=0,C=1),"b":dict(payload="2",L=0,C=1)}
        results=ab.project_a("owner/name",groups,{"f":["a"],"g":["b"]},{"f":"x","g":"y"},{"x"})
        self.assertEqual([x["eligible"] for x,_ in results],[True,False,True])
        self.assertEqual(results[0][0]["reduction_pp"],100)

    def test_rotation(self):
        raw={f"p/r{r}":{old.compact([r,i]) for i in range(5*r)} for r in range(13)}
        first=[(name,old.sha(b)) for name,b in old.select_b(raw)]
        data={name:{old.sha(b):extract.request_features(b) for b in items} for name,items in raw.items()}
        summary,rows,pr=ab.frame_b(data)
        self.assertEqual(first,[(x["repo"],x["fixture"]) for x in rows if x["selected"]])
        self.assertEqual((summary["all"]["n"],summary["rotation"]["n"]),(390,200))
        self.assertEqual(summary["all"]["spaces"],390)
        self.assertEqual(len(pr),26)

    def test_direct(self):
        tree=ast.parse("""
async def example():
    r = await client.post(path, json={"value":2})
    assert r.status_code == 200
    assert r.content == b'{"value":2}'
    self.assertEqual(b'[]',r.get_data())
    r = helper(path)
    assert r.data == "[]"
    assert client.get(path).body == '[]'
    if flag:
        assert r.content == b'{}'
""")
        tags=[links.tag(v) for v in links.contexts(tree).values()]
        self.assertEqual([v[:2] for v in tags],[["assigned","post"],["assigned","post"],["inline","get"]])
        self.assertEqual(tags[0][-1],old.sha(b'{"value":2}'))


class TransportTest(unittest.TestCase):
    def test_settings(self):
        files=[dict(repo=name,path=str(i),true=t,false=f,omitted=o)
            for name,calls in [("r",[(2,0,0),(0,1,0),(0,1,0)]),("s",[(0,2,0),(0,3,0)]),
                               ("q",[(1,0,0),(0,0,1)])] for i,(t,f,o) in enumerate(calls)]
        summary,projects,folds=cd.setting_scores(files,False)
        self.assertEqual((summary["projects"],summary["n"],len(folds)),(2,9,5))
        self.assertEqual((summary["local_pct"],summary["false_pct"]),(50,25))
        self.assertEqual((summary["other_calls_pct"],summary["other_projects_pct"]),(75,75))
        self.assertEqual(cd.setting_scores(files,True)[0]["projects"],3)
        a,b,c=cd.setting_scores(files[:2],False)
        self.assertIsNone(a["other_calls_pct"])
        self.assertEqual(a["local_pct"],100)

    def test_averaging(self):
        api="html.escape"
        projects=[dict(api=api,n=20,sensitive=20,repo="a"),dict(api=api,n=1,sensitive=0,repo="b"),
                  dict(api="json.dumps",n=10,sensitive=0,repo="b")]
        counts={name:dict(screen=True,raw_assigned=16,raw_hits=8,provided_hits=16,
                          provided_assigned=16,raw_unusable=0,provided_unusable=0)
                          for name in (api,"json.dumps")}
        summary,ops,scores,drops,detail=cd.compare({"model":counts},projects)
        self.assertEqual(summary["project_pct"],25)
        self.assertEqual(scores[0]["benefit_pp"],10)
        self.assertEqual(scores[0]["micro_benefit_pp"],ab.pct(F(8,31)))
        self.assertEqual((scores[0]["delete_min_pp"],scores[0]["delete_max_pp"]),(0,20))
        self.assertTrue(scores[0]["any_mix_nonnegative"])
        self.assertIsNone(cd.compare({"model":counts},[])[2][0]["benefit_pp"])

    def test_unusable(self):
        counts=dict(raw_assigned=16,raw_hits=10,raw_unusable=1)
        self.assertEqual(choices.loss(counts,"raw",0),F(1,16))
        self.assertEqual(choices.loss(counts,"raw",1),F(65,160))
        self.assertEqual(sum(choices.old_weights().values()),F(53,4))

if __name__=="__main__":
    unittest.main()
