"""Verification fixtures for the S9 receiver check. No internet or external packages."""
import ast
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase

from . import public_inputs as source
from . import public_httpx as hx


class Inputs(TestCase):
    def test_source_is_read_without_side_effects(self):
        # The first line must never be executed.
        code = (b"raise RuntimeError()\n"
                b"x = b'{\"z\": true, \"a\": 1}'\n"
                b"r = client.post('/',json={'z': True, 'a': [2,3]})\n")
        tree = ast.parse(code)
        a, b = tree.body[1].value, tree.body[2].value.keywords[0].value
        key = "A121-" + source.digest(a.value)
        other = "B121-" + source.digest(source.compact(ast.literal_eval(b)))
        targets = [(key,a.lineno,a.col_offset), (other,b.lineno,b.col_offset)]
        values = source.extract(code, targets)
        self.assertEqual(list(values[key]), ["z","a"])
        self.assertEqual(values[other]["a"],[2,3])
        self.assertEqual(source.compact(values[key]),b'{"z":true,"a":1}')
        with self.assertRaises(ValueError):
            source.extract(code,[(other, a.lineno, a.col_offset)])
        with self.assertRaises(ValueError):
            source.extract(code,[(key, a.lineno+1, a.col_offset)])

    def test_type_and_order(self):
        self.assertNotEqual(source.compact([True]),source.compact([1]))
        self.assertNotEqual(source.compact([1.0]),source.compact([1]))
        self.assertNotEqual(source.compact({"b":"λ","a":0}),source.compact({"a":0,"b":"λ"}))
        self.assertEqual(source.compact({"b":"λ","a":0}),
                         source.compact(json.loads(source.raw({"b":"λ","a":0}))))

    def test_missing_files_are_not_substitutes(self):
        with TemporaryDirectory() as d:
            f=Path(d)/("a"*64+".json")
            sample=dict(sha256="a"*64,attempts=[["t",0,"404",22,0,False]],values={})
            f.write_bytes(source.raw(sample))
            docs,values,origin=hx.gathered(Path(d))
            self.assertEqual(len(docs),1)
            self.assertEqual((values,origin),({},{}))
            sample["values"]["id"]=[1]
            f.write_bytes(source.raw(sample))
            with self.assertRaises(ValueError):
                hx.gathered(Path(d))


class Outcomes(TestCase):
    def test_partitions(self):
        self.assertEqual(hx.kind("e","e","e"),"both")
        self.assertEqual(hx.kind("e","y","x"),"neither")
        self.assertEqual(hx.kind("e","e","x"),"older_only")
        self.assertEqual(hx.kind("e","y","e"),"newer_only")

    def test_different_content_required(self):
        a=dict(payload="x",match="both")
        b=dict(payload="y",match="neither")
        c=dict(payload="x",match="older_only")
        self.assertFalse(hx.check_pair([a,b,c]))
        self.assertTrue(hx.check_pair([a,b,c,dict(payload="y",match="newer_only")]))
        self.assertFalse(hx.check_pair([b,c,dict(payload="y",match="newer_only")]))

    def test_project_weight_and_incomplete_inputs(self):
        def record(rank, match, payload):
            return dict(rank=rank,frame="E",panel="A",measured=1,match=match,payload=payload,
                        byte_change=int(match!="both"),read_change=0,s9_error=0,forecast_error=0,
                        repeat_change=0)
        rows=[record(373,"both","x"),record(373,"older_only","y"),record(373,"older_only","z"),
              record(374,"both","x"),record(374,"newer_only","y"),
              dict(rank=374,frame="E",panel="A",measured=0)]
        overall=hx.summarize(rows)
        a=next(x for x in overall if x["scope"]=="E" and x["panel"]=="A")
        self.assertEqual([a[k] for k in ("projects","complete","planned","measured","masked_projects")],
                         [2,1,6,5,1])
        later=next(x for x in overall if x["scope"]=="later_E" and x["panel"]=="A")
        self.assertEqual([later[k] for k in ("projects","complete","measured","masked_projects")],
                         [1,0,2,0])


class LocationSensitivity(TestCase):
    def test_independent_copy_and_shared_path(self):
        from .public_pairs import sensitivity, EMPTY
        rows={"a":dict(rank="1",payload=next(iter(EMPTY)),match="both"),
              "b":dict(rank="1",payload="y",match="newer_only"),
              "c":dict(rank="2",payload="z",match="both"),
              "d":dict(rank="2",payload="w",match="older_only")}
        observations=[dict(uid=i,file_sha256=f,path_sha256=p) for i,f,p in
                      [("a","shared","1"),("b","b-file","2"),("a","b-file","2"),
                       ("c","shared","3"),("d","d-file","4")]]
        result=sensitivity(rows,observations)
        self.assertEqual([(r["projects"],r["paired"],r["same_path"]) for r in result],
                         [(2,2,1),(1,1,1),(1,1,0),(0,0,0)])

    def test_empty_confirmed_from_hash(self):
        from .public_pairs import branches
        r={"ex":dict(payload=source.digest(b"{}"),panel="A",byte_change="0",read_change="0",match="both")}
        info=[dict(uid="ex",container="object",size=0)]
        self.assertEqual(branches(r,info)[0]["shape"],"empty")
        info[0]["size"]=1
        with self.assertRaises(ValueError):
            branches(r,info)
