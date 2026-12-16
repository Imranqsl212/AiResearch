"""Frame-level checks for packaging sealed evidence before or after all series close."""
from gzip import compress
import json
import unittest
from ..record import dump,digest,obj_hash
from .pack import FOLDER,coverage_note,sealed_members


def example(path="runs/demo"):
    plans = b'{"question":1}\n'
    events = b'{"start":1}\n{"receipt":1}\n'
    h = dict(wave="demo",count=1,plan_sha256=digest(plans))
    seal = dict(freeze=obj_hash(h),events=digest(events),count=1)
    return {FOLDER+"/"+path+"/"+f:s for f,s in {
        "freeze.json":dump(h).encode(), "plan.jsonl.gz":compress(plans),
        "seal.json":dump(seal).encode(), "events.jsonl.gz":compress(events),
    }.items()}


class RosterFiles(unittest.TestCase):
    def test_lanes(self):
        self.assertEqual(sealed_members(example()|example("other/rosters/demo")),2)
        self.assertEqual(sealed_members(example("lab_edit/fixture")),0)

    def test_scope(self):
        rows = example() | example("runs/modules_t") | example("reissue/rosters/demo")
        note = coverage_note(rows,3)
        self.assertIn("1/25 required, 1/2 modules and 1/22 additional",note)
        with self.assertRaisesRegex(ValueError,"scope"):
            coverage_note(rows,1)

    def test_each_dependency(self):
        archive = example()
        for k in archive:
            with self.subTest(missing=k), self.assertRaisesRegex(ValueError,"incomplete"):
                sealed_members({a:b for a,b in archive.items() if a!=k})

    def test_stale(self):
        archive = example()
        for key in archive:
            stale = compress(b"{}\n") if key.endswith(".gz") else json.dumps(dict(
                json.loads(archive[key]),count=2)).encode()
            with self.subTest(changed=key), self.assertRaises(ValueError):
                sealed_members(archive|{key:stale})

    def test_location(self):
        with self.assertRaisesRegex(ValueError,"misplaced"):
            sealed_members(example("runs/another"))
