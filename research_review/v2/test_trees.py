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

    def test_package_and_direct_import_agree(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
        try:
            from research_review.v2 import trees, frame
            self.assertIs(trees.s,frame.s)
            r=x.source()
            maps,objects=manifest(r)
            hashes={k:sha256(v).hexdigest() for k,v in objects.items()}
            c=trees.project(r,maps,objects,hashes)
            self.assertIsInstance(c,frame.s.Candidate)
            inv={k:() for k in frame.FRAME}
            inv[c.repo]=[(c.pr_opened,c.pr)]
            census={k:{} for k in frame.FRAME}
            census[c.repo][c.pr]=c.merge_sha
            row=frame.Disposition(c.repo,c.pr,"eligible","static",x.fingerprint(c.pr),c)
            self.assertEqual(frame.freeze(inv,{},[row],[],integration_census=census)[0],{c.repo:c})
        finally:
            sys.path.pop(0)

    def test_documented_multiple_bases_exclude_only_one_pr(self):
        r=x.source()
        maps,_=manifest(r)
        with self.assertRaises(x.s.Excluded):
            t.plan(dict(r,merge_bases=[r["target"],"b"*40]),maps)
        for bad in ([],["?"],[r["target"]]*2):
            with self.assertRaises(x.s.Gap):
                t.plan(dict(r,merge_bases=bad),maps)

    def test_path_gate_before_blob_retrieval(self):
        for field in ("no_test","no_code","two_changes","forbidden"):
            r=x.source()
            for key in (r["head"],r["merge_sha"]):
                tree=r["trees"][key]
                if field=="no_test":
                    del tree[x.TEST]
                elif field=="no_code":
                    tree[x.PATH]=r["trees"][r["target"]][x.PATH]
                elif field=="two_changes":
                    r["trees"][r["target"]]["other.py"]=x.blob("before")
                    tree["other.py"]=x.blob("after")
                else:
                    tree["requirements.txt"]=x.blob("missing")
            maps,_=manifest(r)
            with self.assertRaises(x.s.Excluded):
                t.plan(r,maps)

    def test_execution_manifest_reverse_and_overlay(self):
        r=x.source()
        trees=r["trees"]
        for k in (r["head"],r["merge_sha"]):
            trees[k]["docs/note.md"]=x.blob("new")
        trees[r["target"]]["docs/removed.md"]=x.blob("old")
        maps,objects=manifest(r)
        hashes={k:sha256(v).hexdigest() for k,v in objects.items()}
        chosen,_=x.p.displays(project(r))
        for which in ("primary","secondary"):
            pin=chosen[which]
            one,two=t.comparison(r,maps,pin,objects,hashes)
            self.assertIn("docs/removed.md",one)
            self.assertNotIn("docs/note.md",one)
            self.assertEqual(set(t.s._delta(one,two)),{x.PATH})
            self.assertEqual(x.TEST in two,which=="primary")
            self.assertEqual(one[pin["path"]],two[pin["path"]])
            for field in ("previous_sha256","merged_sha256","file_sha256"):
                with self.assertRaises(t.s.Gap):
                    t.comparison(r,maps,pin|{field:"f"*64},objects,hashes)

    def test_no_mode_or_non_test_shortcut(self):
        for path in ("tests/test_hidden.py","README.md","extra.py"):
            r=x.source()
            for k in (r["head"],r["merge_sha"]):
                r["trees"][k][path]=("120000",b"target")
            with self.assertRaises(x.s.Excluded):
                project(r)


if __name__=="__main__":
    unittest.main()
