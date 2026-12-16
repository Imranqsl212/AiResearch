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

    def schedules(self):
        from ..record import ROOT
        rows = {}
        for path in ROOT.rglob("freeze.json"):
            stem = FOLDER+"/"+path.parent.relative_to(ROOT).as_posix()+"/"
            rows[stem+"freeze.json"] = path.read_bytes()
            rows[stem+"plan.jsonl.gz"] = b""
        for lane in ("runs/modules_t", "runs/transfer_t", "reissue/rosters/reissue_g"):
            rows[FOLDER+"/"+lane+"/seal.json"] = b""
        return rows

    def test_scope(self):
        rows = self.schedules() | example("lab_edit/fixture")
        note = coverage_note(rows,3)
        self.assertIn("1/25 required, 1/2 modules and 1/24 additional",note)
        self.assertIn("51 scheduled rosters",note)
        self.assertIn("50,060 assignments",note)
        with self.assertRaisesRegex(ValueError,"scope"):
            coverage_note(rows,1)
        without = {k:v for k,v in rows.items() if "/three_cards/rosters/" not in k}
        with self.assertRaisesRegex(ValueError,"scope"):
            coverage_note(without,3)

    def test_cover_is_bound_to_the_file_inventory(self):
        rows = self.schedules()
        name = FOLDER+"/runs/modules_t/freeze.json"
        header = json.loads(rows[name])
        with self.assertRaisesRegex(ValueError,"reservations"):
            coverage_note(rows|{name:dump(dict(header,count=105)).encode()},3)
        note = dict(assigned_rosters=51, sealed_rosters=3, combined=dict(
            assigned=50060, max_output_tokens=5086528, received=4500, no_record=45559, unresolved=1))
        key = FOLDER+"/three_cards/final.json"
        message = coverage_note(rows|{key:dump(note).encode()},3,final=True)
        self.assertIn("4,500 replies",message)
        note["combined"]["no_record"] += 1
        with self.assertRaisesRegex(ValueError,"terminal"):
            coverage_note(rows|{key:dump(note).encode()},3,final=True)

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
