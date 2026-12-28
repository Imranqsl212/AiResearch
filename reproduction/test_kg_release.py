"""Check edition separation on rebuilt, unsigned, offline author kits."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_kg_release as kg
sys.path.pop(0)


class PublicHandoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Run the unmodified builders in a separate interpreter so their
        # same-named modules cannot shadow other test suites in this process.
        builder = """
import sys
sys.path.insert(0,"research_review/scope_proposal")
import proposal as p
for module in (p.kg,p):
    data = module.packet()
    raw = p.old.archive({module.KIT+"/"+k:v for k,v in data.items()})
    sys.stdout.buffer.write(len(raw).to_bytes(4,"big")+raw)
"""
        stream = BytesIO(subprocess.check_output(kg.PYTHON+["-c", builder], cwd=kg.ROOT))
        cls.data, cls.kits = {}, {}
        for name in (kg.KG, kg.SCOPE):
            raw = stream.read(int.from_bytes(stream.read(4),"big"))
            cls.kits[name] = raw
            cls.data[name] = kg.attachments(raw, name)
        if stream.read(1):
            raise ValueError("unexpected author output")

    def test_distinct_indexes_and_exactly_four_shared_archives(self):
        previous, proposed = self.data.values()
        self.assertEqual(len(set(previous.items()).intersection(proposed.items())), 4)
        for name, files in self.data.items():
            checks = kg.public_members(files, name)
            self.assertEqual(len(checks), kg.PINS[name][2]+1)
            self.assertEqual(checks["INDEX.json"], kg.PINS[name][1])

    def test_crossed_or_changed_author_copy(self):
        for first, second in ((kg.KG,kg.SCOPE), (kg.SCOPE,kg.KG)):
            with self.assertRaises(ValueError):
                kg.attachments(self.kits[first], second)
            with self.assertRaises(ValueError):
                kg.attachments(self.kits[first]+b"\n", first)
            with self.assertRaises(ValueError):
                kg.public_members(self.data[first], second)

    def test_missing_extra_changed_and_duplicate_public_file(self):
        before = self.data[kg.KG]
        key = "V204_Measurement.zip"
        proposal = self.data[kg.SCOPE]["KGS_V204_Measurement.zip"]
        other = before["V203_Displays.zip"]
        for broken in ({k:v for k,v in before.items() if k!=key}, before|{"copy.zip": other},
                       before|{key: proposal}, before|{key: other}):
            with self.assertRaises(ValueError):
                kg.public_members(broken, kg.KG)
        forged = BytesIO()
        with ZipFile(BytesIO(before[key])) as z, ZipFile(forged,"w") as f:
            for info in z.infolist():
                content = z.read(info)
                f.writestr(info, content+(b"\n" if info.filename.endswith("oracles.py") else b""))
        with self.assertRaisesRegex(ValueError,"public index"):
            kg.public_members(before|{key: forged.getvalue()}, kg.KG)

    def test_detect_injected_or_mutated_reviewer_files(self):
        with TemporaryDirectory() as path:
            d = Path(path)
            f = d/"delivery"
            f.write_bytes(b"original")
            expected = {f.name:kg.digest(f)}
            kg.check_tree(d, expected)
            f.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                kg.check_tree(d, expected)
            f.write_bytes(b"original")
            (d/"other").write_bytes(b"added")
            with self.assertRaises(ValueError):
                kg.check_tree(d, expected)

    def test_skipped_or_incomplete_public_suite_is_an_error(self):
        with TemporaryDirectory() as path:
            d = Path(path)
            for marker, expected, code in (("", "1", 0), ("", "2", 1),
                                             ("@unittest.skip('intentional')", "1", 1)):
                (d/"toy.py").write_text("import unittest\nclass T(unittest.TestCase):\n"
                                        f"    {marker}\n    def test_example(self): pass\n")
                result = subprocess.run(kg.PYTHON+["-c",kg.PUBLIC_TEST,"toy.py",expected],
                                        cwd=d, capture_output=True)
                self.assertEqual(result.returncode,code)
                if code:
                    self.assertIn(b"public suite incomplete",result.stderr)


if __name__ == "__main__":
    unittest.main()
