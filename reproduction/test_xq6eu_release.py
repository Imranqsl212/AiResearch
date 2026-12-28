"""Offline checks for compact Git extraction and disjoint replay stages."""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_xq6eu_release as release


OID = "a"*40


def digest(data):
    return sha256(data).hexdigest()


def blob(data):
    return f"{OID} blob {len(data)}\n".encode() + data + b"\n"


class Batch(TestCase):
    def test_stream_multiblock_binary_and_empty_ending(self):
        content = b"\x00\n\xff"*100000 + b"\n"*2
        class Limited(BytesIO):
            def read(stream, n=-1):
                self.assertTrue(0 <= n <= 256*1024)
                return super().read(n)
        source = Limited(blob(content) + blob(b""))
        with TemporaryDirectory() as tmp:
            for idx,data in enumerate((content,b"")):
                target = Path(tmp) / "результаты" / str(idx)
                release.write_blob(source, OID, target, digest(data))
                self.assertEqual(target.read_bytes(), data)
            self.assertEqual(source.read(1), b"")

    def test_bad_batch_framing_or_contents(self):
        data = blob(b"abc")
        errors = [b"", data[:-1], data[:-3], data.replace(b"abc",b"abd"),
                  data.replace(b"3\n",b"3 "), data.replace(b"blob",b"tree"),
                  data.replace(b"3\n",b"-1\n"), data.replace(OID.encode(),b"b"*40)]
        with TemporaryDirectory() as tmp:
            for i,test in enumerate(errors):
                with self.subTest(i=i), self.assertRaises(ValueError):
                    release.write_blob(BytesIO(test),OID,Path(tmp)/str(i),digest(b"abc"))

    def test_never_overwrite_existing(self):
        with TemporaryDirectory() as tmp:
            payload = Path(tmp)/"original"
            payload.write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                release.write_blob(BytesIO(blob(b"other")),OID,payload,digest(b"other"))
            self.assertEqual(payload.read_bytes(),b"original")

    def test_wrong_manifest_or_blobs_fail_before_transfer(self):
        name = release.DIR+"/bundle.py"
        line = lambda s: (digest(b"x")+"  "+s+"\n").encode()
        listing = lambda m,k,n: (m+" "+k+" "+OID+"\t"+n+"\0").encode()
        end = listing("100644","blob",release.SUMS)
        cases = [
            [line(release.SUMS)],
            [line(name)*2],
            [line(name)+line(name.upper())],
            [line(name)+line(release.SUMS.lower())],
            [line("paper/../file")],
            [line(name),end],
            [line(name),end*2],
            [line(name),listing("120000","blob",name)+end],
            [line(name),listing("160000","commit",name)+end],
        ]
        with TemporaryDirectory() as tmp:
            for i,replies in enumerate(cases):
                with self.subTest(i=i), patch.object(release,"git",side_effect=replies):
                    with self.assertRaises(ValueError):
                        release.export(Path(tmp),"synthetic")
                    self.assertEqual(list(Path(tmp).iterdir()),[])


class Isolation(TestCase):
    def test_independent_pin_comparison(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for name in ("START_HERE.md","SHA256SUMS","data"):
                (folder/name).write_bytes(b"test")
            pins = {"data":digest(b"test")}
            self.assertEqual(len(release.extracted_inventory(folder,pins)),3)
            (folder/"data").write_bytes(b"drift")
            with self.assertRaisesRegex(ValueError,"content differs"):
                release.extracted_inventory(folder,pins)
            (folder/"data").unlink()
            with self.assertRaisesRegex(ValueError,"missing"):
                release.extracted_inventory(folder,pins)
            (folder/"data").symlink_to("START_HERE.md")
            with self.assertRaisesRegex(ValueError,"linked"):
                release.extracted_inventory(folder,pins)

    def exercise(self,fail=None):
        stages=[]
        outputs={}
        data=b"local synthetic transfer"

        def prepare(folder,revision,expected,archive):
            stages.append("build")
            outputs.update(build=folder,archive=archive)
            (folder/"unpacked").write_bytes(b"only during build")
            archive.write_bytes(data if fail!="transport" else b"changed")
            if fail=="build":
                raise ValueError("build")
            return {"data":digest(b"test")}

        def local(work,cwd,cmd,**kwargs):
            self.assertFalse(outputs["build"].exists())
            if cmd[0]=="/usr/bin/unzip":
                stages.append("extract")
                self.assertEqual(outputs["archive"].read_bytes(),data)
                if fail=="extract":
                    raise ValueError("extract")
                root = cwd/Path(release.ARCHIVE).stem
                root.mkdir()
                for name in ("START_HERE.md","SHA256SUMS","data"):
                    (root/name).write_bytes(b"test")
                return
            self.assertFalse(outputs["archive"].parent.exists())
            if cmd[0]=="/usr/bin/shasum":
                stages.append("sums")
                return b"data: OK\nSTART_HERE.md: OK\n"
            self.assertEqual(cmd[3:],
                             ["--portable","--rebuild","--original","--ledger","--viewer"])
            stages.append("replay")
            if fail=="replay":
                (cwd/"data").write_bytes(b"tampered")

        with TemporaryDirectory() as temp, patch.object(release,"macos",side_effect=local), \
                patch.object(release,"prepare",side_effect=prepare), redirect_stdout(StringIO()):
            try:
                release.check(Path(temp),"synthetic",digest(data),True)
            finally:
                self.assertFalse(outputs["build"].exists())
                self.assertFalse(outputs["archive"].parent.exists())
        self.assertEqual(stages,["build","extract","sums","replay","sums"])

    def test_no_sibling_copy_during_replay(self):
        self.exercise()

    def test_cleanup_after_failure_at_each_stage(self):
        for stage in ("build","transport","extract","replay"):
            with self.subTest(stage=stage), self.assertRaises(ValueError):
                self.exercise(stage)


class ReaderSources(TestCase):
    def test_alt_routes_reconcile_with_saved_transport_evidence(self):
        here=Path(__file__).resolve().parent
        paper=here.parent/"paper"/"xq6eu_tse"
        with (paper/"results/doc_links.csv").open(encoding="utf8") as stream:
            head={row["url"]:row for row in csv.DictReader(stream)}
        followup=(paper/"evidence/doc_get.jsonl").read_text(encoding="utf8").splitlines()
        recovered={row["url"] for row in map(json.loads,followup)
                   if row["exit"]==0 and 200<=row["status"]<300}
        unresolved={u for u,row in head.items() if row["result"]=="inconclusive"}-recovered
        book=json.loads((paper/"evidence/publications.json").read_text(encoding="utf8"))
        works={f"https://doi.org/{row['doi']}":row for row in book.values() if row.get('doi')}
        listed=[]
        alternate=set()
        links=re.compile(r"\]\((https://[^)]+)\)")
        for line in (here/"XQ6EU_SOURCES.md").read_text(encoding="utf8").splitlines():
            if not line.startswith("| ") or line.startswith("| Work "):
                continue
            label,failed,suggestion,evidence=map(str.strip,line.strip("|").split("|"))
            paths=links.findall(failed)
            target,=links.findall(suggestion)
            self.assertTrue(paths)
            self.assertNotIn(target,unresolved)
            self.assertEqual(evidence,"Saved 200" if head.get(target,{}).get("http")=="200" else "Reading note")
            for path in paths:
                if path in works:
                    work=works[path]
                    self.assertEqual(label,f"{work['authors'][0][1]} ({work['year']})")
                    if work["source"] not in unresolved:
                        self.assertEqual(target,work["source"])
            listed.extend(paths)
            alternate.add(target)
        self.assertCountEqual(listed,unresolved)
        earlier=(paper/"evidence/doc_links.jsonl").read_bytes().splitlines(keepends=True)[:162]
        self.assertEqual(digest(b"".join(earlier)),
                         "8c634e0174b2950587d9b3be761576748434ee9b3681873c1469f2e8042c5861")
        old={row["url"] for row in map(json.loads,earlier)}
        self.assertEqual((len(old),len(listed),len(alternate)),(162,24,21))
        self.assertEqual({u:head[u]["http"] for u in set(head)-old},{
            "https://neurips.cc/virtual/2026/poster/139459":"200",
            "https://doi.org/10.18653/2026.emnlp-main.157":"200",
            "https://aclanthology.org/2026.emnlp-main.157/":"200"})
        self.assertEqual(len(head),165)


if __name__=="__main__":
    main()
