"""A-KG scope proposal. Rehearse local transport, changes and isolation."""
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proposal as p
c = p.c


class Revision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = p.kg.packet()
        cls.new = p.packet()
        cls.reference = c.read((HERE / "proposal.json").read_bytes())

    def test_rebuild_and_replay(self):
        self.assertEqual(self.new, p.packet())
        p.validate(self.new, self.reference)

    def test_explicit_member_diff(self):
        old, new = (c.read(f["INDEX.json"]) for f in (self.base, self.new))
        self.assertEqual(len(old), 52)
        self.assertEqual(new.keys() - old.keys(), {c.BASE+"test_bindings.py"})
        self.assertEqual({name for name in old if old[name] != new[name]},
                         {c.BASE+x for x in ("LOCKS.md","check_public.py","ORACLES.md","oracles.py")})
        for table in (self.base, self.new):
            actual = {}
            for key in table:
                if key.startswith("UPLOAD_ONLY/"):
                    with ZipFile(BytesIO(table[key])) as z:
                        for path in z.namelist():
                            self.assertNotIn(path, actual)
                            actual[path] = c.digest(z.read(path))
            self.assertEqual(actual.pop("INDEX.json"), c.digest(table["INDEX.json"]))
            self.assertEqual(actual, c.read(table["INDEX.json"]))

    def test_two_archive_changes_one_text(self):
        old, new = (c.read(f["field_map.json"]) for f in (self.base, self.new))
        a, b = (doc.pop("registration_responses") for doc in (old,new))
        self.assertEqual(old, new)
        self.assertEqual({k for k in a if a[k] != b[k]}, {"344-42","344-64","344-86"})
        self.assertEqual(len(a), 29)
        self.assertLess(len(b["344-86"]), 2500)
        html = self.new["START.html"].decode()
        for field, name in p.SLOTS.items():
            self.assertEqual(b[field], [name])
            line = name+" "+c.digest(self.new["UPLOAD_ONLY/"+name])
            self.assertIn(line, b["344-86"])
            self.assertIn(line, html)

    def test_no_authorization(self):
        for name in ("gate_catalog.json","clearance.py","CONDITIONS.md","STATISTICAL_JUSTIFICATION.md"):
            self.assertEqual(self.base[name], self.new[name])
        before, after = (c.read(f["approval-blank.json"]) for f in (self.base, self.new))
        self.assertEqual(before["evidence"], after["evidence"])
        self.assertEqual(set(after["evidence"].values()), {None})
        self.assertEqual(len(after["evidence"]), 11)
        self.assertNotEqual(before["index_sha256"], after["index_sha256"])
        self.assertNotEqual(before["transcription_sha256"], after["transcription_sha256"])
        status = c.read(self.new["manifest.json"])
        self.assertEqual(status["authorized"], {"file":False, "acquire":False, "measure":False})
        self.assertEqual(status["status"], "UNFILED")
        self.assertEqual(status["parent_archive_sha256"], p.PARENT)

    def test_mixed_copies_rejected_before_replay(self):
        for key, original in (("INDEX.json", "INDEX.json"), ("field_map.json","field_map.json"),
                              ("approval-blank.json","approval-blank.json"),
                              ("UPLOAD_ONLY/KGS_V204_Measurement.zip", "UPLOAD_ONLY/V204_Measurement.zip")):
            with self.subTest(name=key), self.assertRaisesRegex(ValueError,"differs"):
                p.validate(self.new | {key:self.base[original]}, self.reference)
        with self.assertRaisesRegex(ValueError,"differs"):
            p.validate(self.new | {"OSF_A_V2.txt": self.new["OSF_A_V2.txt"]+b"\n"},self.reference)


if __name__ == "__main__":
    unittest.main()
