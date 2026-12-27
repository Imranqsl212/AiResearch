"""Clean rebuild, packet isolation, signed-scope guards and deliberate integrity failures."""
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
        text=self.data['EVIDENCE_RU.md'].decode()
        self.assertEqual(set(self.blank['evidence']),set(approval.KEYS))
        for key in approval.KEYS:
            self.assertEqual(text.count('| '+key+' |'),1)
        self.assertEqual(set(self.blank['evidence'].values()),{None})

    def test_release_commitments(self):
        expected=c.read((HERE/'release.json').read_bytes())
        self.assertEqual(expected['status'],'UNFILED')
        self.assertEqual(expected['index_sha256'],self.index)
        self.assertEqual(expected['form_sha256'],c.digest(self.data['OSF_A.txt']))
        self.assertEqual(expected['logical_files'],len(self.public))
        self.assertEqual(expected['uploads'],{k:dict(file=n,sha256=c.digest(self.uploads[n]))
                                             for k,n in c.SLOTS.items()})
        outer=build.archive({'OSF-A/'+k:b for k,b in self.data.items()})
        self.assertEqual(expected['author_archive_sha256'],c.digest(outer))

    def test_rebuild(self):
        self.assertEqual(build.archive(self.data),build.archive(build.packet()))

    def test_six_exact_slots_and_no_private_material(self):
        self.assertEqual(len(self.uploads),6)
        self.assertEqual(len(c.read(self.data['field_map.json'])['registration_responses']),29)
        for key,raw in self.public.items():
            self.assertFalse(any(word in key for word in
                ('PRIVATE','approval','field_map','osf_answers','gate_catalog','OSF_A.txt')))
            self.assertNotIn(b'/Users/',raw)
            self.assertNotIn(b'/private/tmp/',raw)
        spec=c.read(self.public[c.BASE+'accelerated/manifest.json'])
        self.assertEqual(len(spec),6)
        self.assertNotIn('required_evidence',spec)
        self.assertNotIn(c.BASE+'registration/protocol.py',self.public)

    def test_changed_or_deleted_upload(self):
        bad=dict(self.uploads)
        first=bad.pop(c.SLOTS['344-42'])
        with self.assertRaises(ValueError):
            c.inspect(bad,self.index)
        with ZipFile(BytesIO(first)) as z:
            files={k:z.read(k) for k in z.namelist()}
        files[c.BASE+'accelerated/RULES.md']+=b'changed'
        bad[c.SLOTS['344-42']]=build.archive(files)
        with self.assertRaises(ValueError):
            c.inspect(bad,self.index)
        with self.assertRaises(ValueError):
            c.inspect(self.uploads,'0'*64)

    def test_unfiled_and_no_proof_from_header(self):
        folder=Path('.')
        self.assertEqual(approval.match(self.blank,self.blank,folder),sorted(approval.KEYS))
        with self.assertRaises(ValueError):
            approval.match(self.blank,dict(self.blank,index_sha256='0'*64),folder)
        trace=c.read(self.public[c.BASE+'filing_a/synthetic.json'])
        with self.assertRaises(ValueError):
            approval.host_check(trace,self.public)

    def test_receipt_drift(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            doc=deepcopy(self.blank)
            key='current_schema_review'
            packet=root/'example.txt'
            packet.write_bytes(b'synthetic')
            doc['evidence'][key]=dict(file=packet.name,sha256=c.digest(packet.read_bytes()),
                                      confirmed_utc='2026-01-01T00:00:00Z')
            self.assertEqual(len(approval.match(self.blank,doc,root)),18)
            packet.write_bytes(b'different')
            with self.assertRaises(ValueError):
                approval.match(self.blank,doc,root)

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
            script=Path('author_review/github/filing_a')
            report=subprocess.run([sys.executable,'-ISB',str(script/'test_public.py'),'-q'],
                                  cwd=root/'public',capture_output=True,text=True)
            self.assertEqual(report.returncode,0,report.stderr)
            self.assertIn('OK',report.stderr)
            (author/'OSF_A.txt').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                approval.audit(author)
            with self.assertRaises(ValueError):
                build.write(author,self.data)
            self.assertEqual((author/'OSF_A.txt').read_bytes(),b'changed')


if __name__=='__main__':
    unittest.main()
