"""Boundary tests for the reviewer archive, checksum paths and ordered replay."""
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZipInfo

sys.path.insert(0,str(Path(__file__).resolve().parent))

from bundle import checked_path, checksum_bytes, order, read_sums, safe, store
from inventory import verify_members
from records import sha
from replicate import extract
from verify import generated


class PackageTests(unittest.TestCase):
    def test_roundtrip(self):
        names=["a/b/measurement.csv","b/c/d.txt","file.py"]
        sums={name:sha(name.encode()) for name in names}
        self.assertEqual(read_sums(checksum_bytes(sums)),sums)

    def test_aliases_and_hidden_paths(self):
        for k in ("", "/", "/tmp/item", ".git/config", "a/../b", "records/.key", "x:y", "../",
                  "a//b", "a\\b", "a/\tb", "a//", "./a"):
            with self.assertRaises(ValueError):
                safe(k)
        with self.assertRaises(ValueError):
            order(["A", "a"])
        with self.assertRaises(ValueError):
            order(["b", "a"])

    def test_link_rejected(self):
        with TemporaryDirectory() as root:
            folder=Path(root)
            (folder/"a").write_bytes(b"unchanged")
            (folder/"b").symlink_to("a")
            with self.assertRaises(ValueError):
                checked_path(folder,"b")
            self.assertEqual((folder/"a").read_bytes(),b"unchanged")

    def test_malformed_catalog(self):
        row=checksum_bytes({"a":sha(b"a")})
        for text in (b"",row+row,row[:-1],row.replace(b"  ",b" "),row.upper(),b"typo  data.csv\n"):
            with self.assertRaises(ValueError):
                read_sums(text)

    def test_deterministic_member(self):
        def packet():
            b=io.BytesIO()
            with ZipFile(b,"w") as z:
                store(z,"data.csv",b"a,b\n1,2\n")
                store(z,"document.pdf",b"contents",False)
            return b.getvalue()
        self.assertEqual(packet(),packet())

    def test_inner_integrity(self):
        for extra,expected in ((False,b"1"),(True,b"1"),(False,b"2")):
            file=io.BytesIO()
            with ZipFile(file,"w") as z:
                z.writestr("S5/data",b"1")
                z.writestr("S5/SHA256SUMS",checksum_bytes({"data":sha(expected)}))
                if extra:
                    z.writestr("S5/unexpected",b"2")
            with ZipFile(file) as z:
                if extra or expected!=b"1":
                    with self.assertRaises(ValueError):
                        list(verify_members(z,"S5/SHA256SUMS","S5/"))
                else:
                    self.assertEqual(len(list(verify_members(z,"S5/SHA256SUMS","S5/"))),2)

    def test_no_extraction_on_bad_path_or_type(self):
        for name,mode in (("../outside",0o100644),("/absolute",0o100644),("link",0o120777)):
            file=io.BytesIO()
            with ZipFile(file,"w") as z:
                info=ZipInfo(name)
                info.external_attr=mode<<16
                z.writestr(info,b"nothing")
            with TemporaryDirectory() as tmp, ZipFile(file) as z:
                with self.assertRaises(ValueError):
                    extract(z,Path(tmp))
                self.assertEqual(list(Path(tmp).iterdir()),[])

    def test_only_results_are_rebuilt(self):
        for name in ("results/claims.csv","results/project_rows.tex","figures/projects.csv",
                     "references.bib","RELATED_WORK.md","review/data_manifest.csv"):
            self.assertTrue(generated(name))
        for name in ("figures/projects.pdf","evidence/registration.json","manuscript.tex",
                     "review/comparison.tsv","references_check.py","evidence/upstream.jsonl"):
            self.assertFalse(generated(name))


if __name__=="__main__":
    unittest.main()
