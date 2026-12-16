"""Certificates and transport checks for common projections."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import fixed,design,study
from ..lab import adapter


class Fixed(unittest.TestCase):
    def test_fixed_and_adaptive(self):
        registry=fixed.summary()
        self.assertEqual(json.loads(fixed.OUT.read_bytes()),registry)
        for balanced in (False,True):
            for d,n in enumerate((3,4,5,6,9,12,16,24),1):
                n+=balanced*(n%2)
                report=design.describe(d,balanced,True,True,True)
                data=registry[report["schedule"]]
                self.assertEqual((report["prompts"],report["fixed_ceiling_mass"],data["fixed_sole"]),(n,n-1,n))
                self.assertEqual(report["adaptive_perfect_depth"],(2,2,3,3,4,4,4,5)[d-1])
                self.assertEqual(report["adaptive_ceiling_mass"],n-(d==1))
                self.assertEqual({s[::-1] for s in data["words"]},
                                 {s for s,w in design.histories(report["schedule"]) if w==1})

    def test_paths(self):
        from .explain import explain
        for d in range(1,9):
            for balanced in (True,False):
                example=explain(d,balanced)
                self.assertEqual(max(len(v["read"]) for v in example["paths"].values()),
                                 example["design"]["adaptive_perfect_depth"])
                collision=example["one_error_example"]
                self.assertEqual({s.count("1") for s in collision["indistinguishable"]},{4,6})
        self.assertEqual(explain(7)["fixed_error_frequencies"],{1:102,2:14,3:4})

    def test_flags(self):
        for opt in (dict(fixed=True),dict(once=True,fixed=1),dict(once=True,fixed=None)):
            with self.assertRaises(ValueError):
                design.describe(5,**opt)
        for d in (True,0,-2,9):
            with self.assertRaises(ValueError):
                fixed.words(d,False)
        with self.assertRaises(ValueError):
            fixed.words(1,0)

    def test_sealed(self):
        with TemporaryDirectory() as root:
            folder=Path(root)/"projection"
            manifest=study.export(folder,7,once=True,fixed=True,producer=1)
            self.assertEqual(manifest["count"],16)
            self.assertNotEqual(manifest["selection_sha256"],
                                study._bundle(7,False,False,"totals",0,1,True)[0]["selection_sha256"])
            study.collect(folder,"keep-v1",adapter.baseline)
            report=study.score(folder)
            scores=report["scores"]["weighted"]
            self.assertEqual(scores["policy_matches"],8)
            self.assertEqual(scores["excess_matches"],-7)
            self.assertEqual(scores["excess_vs_adaptive"],-8)
            self.assertIn("common projection",report["scope"])
            for row in map(json.loads,(folder/"requests.jsonl").read_bytes().splitlines()):
                self.assertEqual(set(row),{"id","prompt","options","schema"})
            bad=manifest.copy()
            bad["selection_sha256"]=study._bundle(7,False,False,"totals",0,1,True)[0]["selection_sha256"]
            (folder/"manifest.json").write_bytes(adapter.encode(bad))
            with self.assertRaisesRegex(ValueError,"changed manifest"):
                study.score(folder)


if __name__=="__main__":
    unittest.main()
