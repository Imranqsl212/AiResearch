"""The one-error mode has different block objectives but shares the transport."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import compact, design, study
from ..lab import adapter


class Compact(unittest.TestCase):
    def test_known_depths(self):
        for balanced,sizes in ((False,[3,4,7,10,19,30,50,98]),(True,[4,6,8,10,20,30,50,98])):
            for d,n in enumerate(sizes,1):
                info=design.describe(d,balanced,False,True)
                self.assertEqual(info["prompts"],n)
                self.assertEqual(info["adaptive_ceiling_mass"],n-1)
                if balanced:
                    self.assertEqual(info["high_mass"],info["low_mass"])
                path=json.loads(compact.BLOCKS.read_bytes())[info["schedule"]]
                self.assertEqual((path["size"],path["adaptive_sole"],path["adaptive"][d]),(n,n,1))
                self.assertEqual({x[::-1] for x in path["words"]},
                                 {b for b,w in design.histories(info["schedule"]) if w==1})

    def test_invalid_requests(self):
        for d in (-1,True,0,9):
            with self.assertRaises(ValueError):
                design.describe(d,once=True)
        with self.assertRaises(ValueError):
            design.describe(5,once="flag")
        with self.assertRaises(ValueError):
            compact.words(5,1)

    def test_local_demo(self):
        with TemporaryDirectory() as temp:
            for balance,size in [(False,19),(True,20)]:
                path=Path(temp)/str(size)
                manifest=study.export(path,5,once=True,balanced=balance,task="C35",producer=1)
                self.assertEqual(manifest["count"],size)
                study.collect(path,"script-always-keep",adapter.baseline)
                result=study.score(path)
                self.assertEqual(result["design"]["adaptive_ceiling_mass"],size-1)
                scores=result["scores"]["weighted"]
                self.assertEqual(scores["policy_matches"],size//2 if balance else 6)
                rows=list(map(json.loads,(path/"requests.jsonl").read_bytes().splitlines()))
                for row in rows:
                    self.assertEqual(set(row),{"id","prompt","schema","options"})
                path.joinpath("requests.jsonl").write_bytes(b"")
                with self.assertRaisesRegex(ValueError,"changed requests"):
                    study.score(path)

    def test_old_format(self):
        # The old tuple still verifies without an added default field.
        original=study._bundle(4,True,False,"C07",0,1)
        self.assertEqual(original[0]["selection_sha256"],
                         adapter.sha(adapter.encode((4,True,False,"C07",0,1))))
        self.assertEqual(original[0]["count"],60)
        short=study._bundle(4,True,False,"C07",0,1,True)
        self.assertNotEqual(short[0]["selection_sha256"],original[0]["selection_sha256"])
        self.assertEqual(short[0]["count"],10)
