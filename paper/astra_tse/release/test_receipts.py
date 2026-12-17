"""Exercise the current local transcripts and reject misleading scope or failed runs."""
from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import receipts


BASE = receipts.ROOT/"review"/"verification"


@contextmanager
def edited_index(change):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"history").mkdir()
        for path in [*BASE.glob("*.txt"), *(BASE/"history").glob("*")]:
            (folder/path.relative_to(BASE)).write_bytes(path.read_bytes())
        index = json.loads((BASE/"runs.json").read_bytes())
        change(index["exports"]["study"])
        (folder/"runs.json").write_text(json.dumps(index),encoding="utf-8")
        yield folder


class LocalVerification(unittest.TestCase):
    def test_documented_scope(self):
        report = receipts.audit(BASE)
        self.assertEqual(set(report),{"study","study-review"})
        for values in report.values():
            self.assertEqual(values["tests"],114)
            self.assertTrue({"article","records","tests"}<=set(values["stages"]))
            self.assertEqual(set(values["pending"]),set(receipts.GROUPS)-set(values["stages"]))
        if all(not values["pending"] for values in report.values()):
            self.assertEqual(receipts.audit(BASE,require_all=True),report)
        else:
            with self.assertRaisesRegex(ValueError,"incomplete six-stage"):
                receipts.audit(BASE,require_all=True)

    def test_require_all_rejects_partial_coverage(self):
        def omit_article(record):
            parts = record["successful_runs"]
            record["successful_runs"] = [r for r in parts if "article" not in r["stages"]]
            supplied = {k for r in record["successful_runs"] for k in r["stages"]}
            record["not_verified_in_these_runs"] = [k for k in receipts.GROUPS if k not in supplied]
        with edited_index(omit_article) as folder:
            with self.assertRaisesRegex(ValueError,"incomplete six-stage"):
                receipts.audit(folder,require_all=True)

    def test_reject_omitted_work_or_changed_digests(self):
        for field,new,why in [
                ("not_verified_in_these_runs",["tests"],"inaccurate scope"),
                ("sha256","f"*64,"wrong archive"),
                ("manifest_sha256","f"*64,"wrong inner manifest")]:
            with self.subTest(field=field), edited_index(lambda m: m.update({field:new})) as folder:
                with self.assertRaisesRegex(ValueError,why):
                    receipts.audit(folder)

    def test_reject_relabelled_transcript(self):
        for field,new,why in [
                ("exit_code",1,"incomplete run"),
                ("stages",["independent"],"wrong or missing verification"),
                ("sha256","a"*64,"changed transcript"),
                ("transcript","study-review-1.txt","unique and local")]:
            def edit(record):
                record["successful_runs"][0][field] = new
            with self.subTest(field=field),edited_index(edit) as folder:
                with self.assertRaisesRegex(ValueError,why):
                    receipts.audit(folder)

    def test_reject_failure_or_missing_completion(self):
        original = (BASE/"study-3.txt").read_bytes()
        for before,after in ((b"OK\n",b"FAILED\n"),(b"114 tests",b"0 tests"),
                             (b"complete in",b"aborted in"),(b"405 distributed",b"305 distributed")):
            self.assertIn(before,original)
            with self.assertRaises(ValueError):
                receipts.transcript(original.replace(before,after),["tests"],405)


if __name__=="__main__":
    unittest.main()
