"""Clean rebuild, packet isolation, signed-scope guards and deliberate integrity failures."""
from collections import Counter
import csv
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import approval
import build
import check_public as c


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=build.packet()
        cls.index=c.digest(cls.data['INDEX.json'])
        cls.uploads={name:cls.data['UPLOAD_ONLY/'+name] for name in c.SLOTS.values()}
        cls.blank=c.read(cls.data['approval-blank.json'])
        cls.public=c.inspect(cls.uploads,cls.index)

    def test_approval_coverage(self):
        text=self.data['AUTHOR_DECISIONS.md'].decode()
        self.assertEqual(set(self.blank['evidence']),set(approval.KEYS))
        for key in approval.KEYS:
            self.assertEqual(text.count('| '+key+' |'),1)
        self.assertEqual(set(self.blank['evidence'].values()),{None})

    def test_release_commitments(self):
        expected=c.read((HERE/'release.json').read_bytes())
        self.assertEqual(expected['status'],'UNFILED')
        self.assertEqual(expected['index_sha256'],self.index)
        self.assertEqual(expected['form_sha256'],c.digest(self.data['OSF_A_V2.txt']))
        self.assertEqual(expected['logical_files'],len(self.public))
        self.assertEqual(expected['uploads'],{k:dict(file=n,sha256=c.digest(self.uploads[n]))
                                             for k,n in c.SLOTS.items()})
        outer=build.archive({'OSF-A-Executable-v2-20261227/'+k:b for k,b in self.data.items()})
        self.assertEqual(expected['author_archive_sha256'],c.digest(outer))

    def test_rebuild(self):
        self.assertEqual(build.archive(self.data),build.archive(build.packet()))

    def test_six_exact_slots_and_no_private_material(self):
        self.assertEqual(len(self.uploads),6)
        self.assertEqual(len(c.read(self.data['field_map.json'])['registration_responses']),29)
        for key,raw in self.public.items():
            self.assertFalse(any(word in key for word in
                ('PRIVATE','approval','field_map','osf_answers','gate_catalog','OSF_A_V2.txt')))
            self.assertNotIn(b'/Users/',raw)
            self.assertNotIn(b'/private/tmp/',raw)
        spec=c.read(self.public[c.BASE+'design.json'])
        self.assertEqual(spec['ceilings']['participant_hours'],0)
        self.assertEqual(spec['design'],'issue-contrast-v2')
        self.assertNotIn('required_evidence',spec)
        self.assertNotIn(c.BASE+'registration/protocol.py',self.public)

    def test_changed_or_deleted_upload(self):
        bad=dict(self.uploads)
        first=bad.pop(c.SLOTS['344-42'])
        with self.assertRaises(ValueError):
            c.inspect(bad,self.index)
        with ZipFile(BytesIO(first)) as z:
            files={k:z.read(k) for k in z.namelist()}
        files[c.BASE+'STUDY.md']+=b'changed'
        bad[c.SLOTS['344-42']]=build.archive(files)
        with self.assertRaises(ValueError):
            c.inspect(bad,self.index)
        with self.assertRaises(ValueError):
            c.inspect(self.uploads,'0'*64)

    def test_unfiled_and_no_approval(self):
        folder=Path('.')
        self.assertEqual(approval.match(self.blank,self.blank,folder),sorted(approval.KEYS))
        with self.assertRaises(ValueError):
            approval.match(self.blank,dict(self.blank,index_sha256='0'*64),folder)
    def test_receipt_drift(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            doc=deepcopy(self.blank)
            key='current_schema_review'
            packet=root/'example.txt'
            packet.write_bytes(b'synthetic')
            doc['evidence'][key]=dict(file=packet.name,sha256=c.digest(packet.read_bytes()),
                                      confirmed_utc='2026-01-01T00:00:00Z')
            self.assertEqual(len(approval.match(self.blank,doc,root)),len(approval.KEYS)-1)
            packet.write_bytes(b'different')
            with self.assertRaises(ValueError):
                approval.match(self.blank,doc,root)

    def test_schema_source_and_drift(self):
        raw=(HERE.parent/"osf_schema_v4.json").read_bytes()
        projection=c.read(self.public[c.BASE+"schema.json"])
        self.assertEqual(c.schema_check(raw,projection),projection["raw_sha256"])
        fields=projection["fields"]
        self.assertEqual(Counter(x["type"] for x in fields.values()),
                         {"long-text-input":19,"single-select-input":1,
                          "multi-select-input":3,"file-input":6})
        self.assertEqual({int(k.split("-")[1]) for k,v in fields.items() if v["required"]},
                         {2,4,17,32,40,47,51,55,58,62,66,71,75,77,79,81})
        self.assertEqual({k for k,v in fields.items() if v["type"]=="file-input"},set(c.SLOTS))
        for index,field,value in [(4,"required",False),(11,"display_text","changed"),
                                 (71,"block_type","file-input")]:
            obj=c.read(raw)
            obj["data"]["attributes"]["schema"]["blocks"][index][field]=value
            with self.assertRaises(ValueError):
                c.schema_check(c.canonical(obj),projection)
        with self.assertRaises(ValueError):
            c.schema_check(raw+b" ",projection)
        with self.assertRaises(ValueError):
            c.read(b'{"status":1,"status":0}')

    def test_attachments_and_rationale(self):
        docs=self.data["REGISTRATION_CHECKLIST.md"].decode()
        spec=c.read(self.public[c.BASE+"design.json"])
        earlier=c.read((build.V1/"manifest.json").read_bytes())
        original=earlier["dates_utc_exclusive_ends"]
        self.assertEqual(original["A"],["2027-01-01","2027-01-18"])
        self.assertEqual(spec["dates_utc_exclusive_ends"],
                         original | {"A":["2026-12-27",original["A"][1]]})
        for field in ("ceilings","request","profile_target","roster"):
            self.assertEqual(spec[field],earlier[field])
        for key,name in c.SLOTS.items():
            self.assertIn("| "+key+" | "+name+" |",docs)
        self.assertIn(b'with_name("design.json")',self.public[c.BASE+"tokens.py"])
        self.assertEqual(self.public[c.BASE+"tokens.py"].replace(b'with_name("design.json")',
                         b'with_name("manifest.json")'),(build.V1/"tokens.py").read_bytes())
        rows=list(csv.DictReader(self.public["research_review/POWER_RESULTS.csv"].decode().splitlines()))
        table=self.data["STATISTICAL_JUSTIFICATION.md"].decode()
        text=self.data["OSF_A_V2.txt"].decode()
        for row in rows:
            if row["scenario"]!="reference" or row["n"]!="30":
                continue
            d=float(row["delta_pp"])
            if d>=0 or d==-20:
                label=(f"{d:+g}" if d else "0").replace("-", "−")
                rate=f"{100*float(row['paired_t_reject']):.2f}%"
                self.assertIn(f"| {label} | {rate} |",table)
                if d in (5,10,20):
                    self.assertIn(rate,text)
        self.assertIn("0–30",self.data["README_RU.md"].decode())
        self.assertEqual(self.public[c.BASE+"contrast.py"],(build.V1/"contrast.py").read_bytes())

    def test_swap_form_fields_even_with_rebuilt_local_checksums(self):
        data=dict(self.data)
        obj=c.read(data["field_map.json"])
        r=obj["registration_responses"]
        r["344-75"],r["344-77"]=r["344-77"],r["344-75"]
        data["field_map.json"]=build.pretty(obj)
        del data["SHA256SUMS"]
        data["SHA256SUMS"]="".join(c.digest(b)+"  "+k+"\n" for k,b in sorted(data.items())).encode()
        with TemporaryDirectory() as d:
            with ZipFile(BytesIO(build.archive(data))) as z:
                z.extractall(d)
            with self.assertRaisesRegex(ValueError,"transcription mismatch"):
                approval.audit(Path(d))

    def test_scope_and_untrusted_receipts(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            path=root/"sample.txt"
            path.write_text("synthetic")
            for stamp in ("2025-01-01T00:00:00","2026-01-01T00:00:00+06:00",
                          "2027-01-18T00:00:00Z","2999-01-01T00:00:00Z"):
                doc=deepcopy(self.blank)
                doc["evidence"]["current_schema_review"]=dict(file=path.name,
                    sha256=c.digest(path.read_bytes()),confirmed_utc=stamp)
                with self.assertRaises(ValueError):
                    approval.match(self.blank,doc,root)

    def test_local_guide_matches_exact_answers(self):
        from html import unescape
        import re
        doc=c.read(self.data['field_map.json'])
        schema=c.read(self.public[c.BASE+"schema.json"])
        html=self.data["START.html"].decode()
        answers=[doc['title'],doc['description'],", ".join(doc['tags'])]
        for key in schema["fields"]:
            value=doc["registration_responses"][key]
            answers.append(value if isinstance(value,str) else value[0])
        rendered=[unescape(val) for val in re.findall('<pre lang="en">(.*?)</pre>',html,re.S)]
        self.assertEqual(rendered,answers)
        self.assertEqual(html.count('<button '),21)
        self.assertEqual(html.count('<article class="file-input">'),6)
        self.assertFalse(any(k.endswith(".html") for k in self.public))
        self.assertIn("[2026-12-27, 2027-01-18)",doc["registration_responses"]["344-55"])
        self.assertNotIn("2027-01-01",self.data["OSF_A_V2.txt"].decode())
        self.assertIn(b'2026-12-27',self.public[c.BASE+"LOCKS.md"])
        self.assertIn(b'2026-12-27',self.public[c.BASE+"timeline.py"])

    def test_clean_tree(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            author=root/'author'
            with ZipFile(BytesIO(build.archive(self.data))) as z:
                z.extractall(author)
            approval.audit(author)
            for blob in self.uploads.values():
                with ZipFile(BytesIO(blob)) as z:
                    z.extractall(root/'public')
            script=Path('research_review/v2')
            report=subprocess.run([sys.executable,'-ISB',str(script/'test_public.py'),'-q'],
                                  cwd=root/'public',capture_output=True,text=True)
            self.assertEqual(report.returncode,0,report.stderr)
            self.assertIn('OK',report.stderr)
            (author/'OSF_A_V2.txt').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                approval.audit(author)
            with self.assertRaises(ValueError):
                build.write(author,self.data)
            self.assertEqual((author/'OSF_A_V2.txt').read_bytes(),b'changed')


if __name__=='__main__':
    unittest.main()
