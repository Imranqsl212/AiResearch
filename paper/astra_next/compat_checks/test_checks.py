"""No releases, prompts, model records or external packages are required."""
import io
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
from unicodedata import normalize
import unittest

from .rules import normalized, numeric
from .verify import HERE, labels, scan, verify


class HoldoutChecks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE/"holdout.json").read_bytes())

    def test_totals(self):
        counts = verify()
        self.assertEqual([sum(x[i] for x in counts.values()) for i in range(3)],[96,60,36])

    def test_hand_transcription(self):
        for item in self.data["M01"]:
            s, = item["args"]
            option = item["kwargs"].get("allow_unicode",False)
            text = normalize("NFKC" if option else "NFKD",s)
            if not option:
                text = text.encode("ascii","ignore").decode("ascii")
            self.assertEqual(normalized(s,option),text)

    def test_numeric_limits(self):
        self.assertEqual(numeric("9_1e696"),[False,False])
        self.assertEqual(numeric("9,1e696"),[True,False])
        self.assertEqual(numeric("0_9.e-128"),[True,True])
        self.assertEqual(numeric("1_2_.4"),[False,False])
        with self.assertRaises(ValueError):
            numeric("1.79e308")

    def test_duplicate_under_other_flags(self):
        self.data["M01"][-1]["args"] = self.data["M01"][1]["args"]
        with self.assertRaisesRegex(ValueError,"reused"):
            labels(self.data)

    def test_exposed_example_rejected(self):
        self.data["M04"][0].update(args=["1,234.56"],outputs=[True,False])
        with self.assertRaisesRegex(ValueError,"reused"):
            labels(self.data)

    def test_distinguish_boolean_from_integer(self):
        self.data["M04"][0]["outputs"][0] = 1
        with self.assertRaisesRegex(ValueError,"output domain"):
            labels(self.data)
        self.data["M01"][-1]["kwargs"]["allow_unicode"] = 1
        with self.assertRaisesRegex(ValueError,"options"):
            labels(self.data)

    def test_changed_label_rejected(self):
        self.data["M03"][0]["outputs"].reverse()
        with self.assertRaisesRegex(ValueError,"disagreement"):
            labels(self.data)

    def test_static_screen(self):
        project = dict(path="module.py",test="test/sample.py",entry="sample")
        rev = "b"*40
        with TemporaryDirectory() as dest:
            root = Path(dest)
            with tarfile.open(root/(rev+".tar.gz"),"w:gz") as t:
                for name,body in [
                    ("module.py", b'def sample(x):\n    """\n    >>> sample("q41")\n    """\n    raise AssertionError\n'),
                    ("test/sample.py", b'assert sample("q42") == 7\n'),
                ]:
                    member = tarfile.TarInfo("project-"+rev+"/"+name)
                    member.size = len(body)
                    t.addfile(member,io.BytesIO(body))
            def exercise(arg):
                return scan(root,project,rev,[dict(args=[arg])])
            for x in ("q41","q42"):
                with self.assertRaisesRegex(ValueError,"overlap"):
                    exercise(x)
            self.assertEqual(exercise("q43")["paths"],2)
