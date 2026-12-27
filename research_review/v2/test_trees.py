"""SYNTHETIC DATA. Equivalent source projections, including prior-test vetoes."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import trees as t
import synthetic as x
sys.path.pop(0)


def manifest(r):
    raw = r["trees"]
    objects = {t.blob_id(data):data for tree in raw.values() for mode,data in tree.values()}
    maps = {k:{p:(m,t.blob_id(d)) for p,(m,d) in tree.items()} for k,tree in raw.items()}
    return maps,objects


def project(r):
    maps,objects=manifest(r)
    chosen={h:objects[h] for h in t.plan(r,maps)}
    hashes={k:sha256(v).hexdigest() for k,v in chosen.items()}
    return t.project(r,maps,chosen,hashes)


class Projection(unittest.TestCase):
    def test_all_eligible_and_both_test_inventories(self):
        for i in range(30):
            r=x.source(i)
            for tree in r["trees"].values():
                tree["docs/padding.txt"]=x.blob("unrelated"*400)
                tree["tests/test_copy.py"]=x.blob("def test_base():\n    assert True\n")
            maps,objects=manifest(r)
            todo=t.plan(r,maps)
            self.assertNotIn(t.blob_id(("unrelated"*400).encode()),todo)
            self.assertEqual(len(objects)-len(todo),1)
            self.assertEqual(project(r),x.s.validate(r))
            self.assertIn("tests/test_copy.py", project(r).base_tests)

    def test_distinct_merge_base_and_path_deletion(self):
        r=x.source()
        base="b"*40
        trees=r["trees"]
        trees[base]=deepcopy(trees[r["target"]])
        r["merge_bases"]=[base]
        for k in (base,r["head"]):
            trees[k][x.OLD]=x.blob("different source branch")
        for k in (base,r["target"]):
            trees[k]["tests/test_removed.py"]=x.blob("gone")
        self.assertEqual(project(r),x.s.validate(r))
        trees[r["head"]]["docs/hidden.rst"]=x.blob("extra")
        with self.assertRaises(x.s.Excluded):
            project(r)

    def test_unverified_manifests_or_bytes(self):
        r=x.source()
        maps,objects=manifest(r)
        hashes={k:sha256(v).hexdigest() for k,v in objects.items()}
        h=next(iter(objects))
        for data,proof in [(dict(objects,**{h:b"changed"}),hashes),
                           (objects,hashes|{h:"0"*64}),
                           ({k:v for k,v in objects.items() if k!=h},hashes)]:
            with self.assertRaises(x.s.Gap):
                t.project(r,maps,data,proof)
        del maps[r["head"]]
        with self.assertRaises(x.s.Gap):
            t.plan(r,maps)

    def test_no_mode_or_non_test_shortcut(self):
        for path in ("tests/test_hidden.py","README.md","extra.py"):
            r=x.source()
            for k in (r["head"],r["merge_sha"]):
                r["trees"][k][path]=("120000",b"target")
            with self.assertRaises(x.s.Excluded):
                project(r)


if __name__=="__main__":
    unittest.main()
