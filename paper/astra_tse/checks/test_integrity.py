"""Falsification checks for assignment, target separation, transport and arithmetic."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from paper.astra_next.binding import lab
from ..analysis import pairs
from ..distribution.packing import inventory,safe
from ..verify import check_package


class Integrity(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = list(lab.export("switch"))
        cls.replies = [lab.simple(row) for row in cls.plan]

    def test_target_separation(self):
        for prompts in (self.plan,list(lab.export("literal"))):
            self.assertEqual(len(prompts),600)
            self.assertEqual(len({x["trial_id"] for x in prompts}),600)
            for r in prompts:
                self.assertEqual(set(r),{"trial_id","prompt","prompt_sha256","options","schema"})
                self.assertEqual(sha256(r["prompt"].encode()).hexdigest(),r["prompt_sha256"])
                self.assertEqual(set(r["options"]),{"seed","num_ctx","num_predict","temperature"})
                self.assertFalse(set(r) & {"meta","correct","arm","target","decision"})

    def test_reject_swaps_and_repeats(self):
        a,b,*rest = self.replies
        with patch.object(lab,"intervals",side_effect=AssertionError("reached scoring")):
            for sequence in ([b,a,*rest],[a,a,*rest],[dict(a,prompt_sha256=b["prompt_sha256"]),b,*rest],
                             [dict(a,model="other"),b,*rest],[dict(a,target="A"),b,*rest],
                             self.replies[:-1],self.replies+[a]):
                with self.assertRaises(ValueError):
                    lab.grade("switch",sequence)

    def test_duplicate_answer_field(self):
        with TemporaryDirectory() as d:
            p = Path(d)/"replies"
            p.write_text('{"response":"A","response":"B"}\n',encoding="utf-8")
            with self.assertRaises(ValueError):
                list(lab.read_rows(p))

    def test_wrong_pair_denominator(self):
        incomplete = Counter(projects=1,pairs=1,both=1)
        with self.assertRaisesRegex(ValueError,"pair partition"):
            pairs.summarize([incomplete],"direct")
        extra = Counter(projects=1,pairs=2,both=1,opposite=1,same=1)
        with self.assertRaisesRegex(ValueError,"pair partition"):
            pairs.summarize([extra],"evidence")

    def test_root_manifest_content_and_paths(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            name = "paper/astra_tse/verify.py"
            (root/name).parent.mkdir(parents=True)
            (root/name).write_bytes(b"first")
            text = inventory({name:b"first"})
            index = root/"SHA256SUMS"
            index.write_bytes(text)
            check_package(root)
            (root/name).write_bytes(b"second")
            with self.assertRaisesRegex(ValueError,"Manifest mismatch"):
                check_package(root)
            (root/name).write_bytes(b"first")
            index.write_bytes(text+text)
            with self.assertRaisesRegex(ValueError,"Manifest mismatch"):
                check_package(root)
            with self.assertRaises(ValueError):
                inventory({"one":b"a","ONE":b"b"})
            for path in ("../result","doc/../result","/result","C:/result","a\\file","a//file"):
                with self.assertRaises(ValueError):
                    safe(path)

    def test_archive_manifest_cannot_silently_shrink(self):
        import json
        with TemporaryDirectory() as folder:
            root = Path(folder)
            meta = "paper/astra_tse/text/metadata.json"
            files = {meta:b"", "paper/astra_tse/verify.py":b"check", "data":b"input"}
            names = "".join(name+"\n" for name in sorted(files)).encode()
            files[meta] = json.dumps(dict(distributed_edition="review",
                member_list_sha256=sha256(names).hexdigest())).encode()
            for name,raw in files.items():
                (root/name).parent.mkdir(parents=True,exist_ok=True)
                (root/name).write_bytes(raw)
            with self.assertRaisesRegex(ValueError,"missing SHA256SUMS"):
                check_package(root)
            index = root/"SHA256SUMS"
            index.write_bytes(inventory(files))
            check_package(root)
            del files["data"]
            index.write_bytes(inventory(files))
            with self.assertRaisesRegex(ValueError,"member list"):
                check_package(root)

    def test_declared_edition(self):
        from ..text.measures import editions
        named = {"authors":["Sample"],"repository":"example"}
        blank = {"authors":[],"repository":""}
        self.assertEqual(editions(named),("article","review"))
        for name,valid,invalid in (("article",named,blank),("review",blank,named)):
            self.assertEqual(editions(dict(valid,distributed_edition=name)),(name,))
            with self.assertRaises(ValueError):
                editions(dict(invalid,distributed_edition=name))
        for malformed in (blank,dict(named,distributed_edition="wrong"),
                          dict(blank,repository="example",distributed_edition="review")):
            with self.assertRaises(ValueError):
                editions(malformed)

    def test_present_files_agree_with_edition(self):
        import json
        from ..text.measures import HERE,ROOT,editions
        meta = json.loads((HERE/"metadata.json").read_bytes())
        expected = set(editions(meta))
        self.assertEqual("distributed_edition" in meta,(ROOT.parents[1]/"SHA256SUMS").is_file())
        for name,supplement in (("article","supplement"),("review","supplement-review")):
            for file in (HERE/(name+".md"),HERE/(name+".tex"),
                         ROOT/"output"/(name+".pdf"),ROOT/"output"/(supplement+".pdf")):
                self.assertEqual(file.is_file(),name in expected,str(file))
