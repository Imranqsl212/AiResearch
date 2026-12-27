"""Only local author packets, synthetic receipts and negative controls."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import unescape
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_kg as kg
import clearance as g
import prior_inventory
import check_saved_review as saved

c = kg.c
old = kg.old


class Conditions(unittest.TestCase):
    def setUp(self):
        self.t = g.START + timedelta(minutes=5)
        self.a = g.START - timedelta(seconds=1)
        self.index = 'f'*64
        self.example = {name:dict(index=self.index,time=self.t+timedelta(seconds=i),
                        receipt=sha256(name.encode()).hexdigest(),affirmed=True)
                        for i,name in enumerate(g.CHECKS)}

    def check(self, values, now=None):
        return g.chronology(values, verified_a=self.a, expected_index=self.index,
                            as_of=now or g.END)

    def test_blank_is_not_a_start(self):
        self.assertEqual(self.check(dict.fromkeys(g.CHECKS)), g.CHECKS)
        self.assertEqual(self.check(self.example),())
        self.assertEqual(self.check(dict(self.example,acquisition_permission=None)),
                         ('acquisition_permission',))

    def test_each_prerequisite_is_required(self):
        for name in g.CHECKS[:-1]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.check(self.example | {name:None})

    def test_no_backdating_or_substitution(self):
        for key,val in [('index','a'*64),('time',self.a),('time',g.END),
                        ('time',self.t.replace(tzinfo=None)),('affirmed',False),
                        ('affirmed',1),('receipt','unknown')]:
            bad=deepcopy(self.example)
            bad['privacy_notice'][key]=val
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(bad)
        with self.assertRaises(ValueError):
            self.check(self.example,self.t)
        with self.assertRaises(ValueError):
            self.check(self.example | dict(extra=None))
        self.a=g.START
        with self.assertRaises(ValueError):
            self.check(self.example)

    def test_acquisition_permission_last_and_distinct(self):
        for key in ('time','receipt'):
            bad=deepcopy(self.example)
            bad['acquisition_permission'][key]=bad['resources'][key]
            with self.assertRaises(ValueError):
                self.check(bad)


class HistoricalReferences(unittest.TestCase):
    def test_disclosed_links_and_omitted_content(self):
        seen={}
        data=(b'https://github.com/Example/ABC/pull/15#comment '
              b'https://github.com/example/abc/pull/15 '
              b'https://github.com/example/abc/issues/15 '
              b'https://github.com/example/abc/issues/15abc')
        prior_inventory.collect('synthetic.md',data,{'example/abc':'P01'},seen)
        self.assertEqual(len(seen),2)
        self.assertEqual(sorted(len(r['locations']) for r in seen.values()),[1,2])
        self.assertEqual({r['project'] for r in seen.values()},{'P01'})
        self.assertNotIn('example',str(seen).lower())

    def test_archive_inventory_has_no_clearance_or_urls(self):
        result=prior_inventory.inventory()
        self.assertEqual(result['status'],'UNSIGNED_REFERENCE_INDEX_ONLY')
        self.assertEqual(result['oversize_omitted'],0)
        self.assertEqual(result['distinct_links'],len(result['references']))
        self.assertNotIn('https://',str(result['references']))
        self.assertEqual(result['historical_seed'],c.read(
            old.members()['344-49'][c.BASE+'exposure-summary.json']))


class Packet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new=kg.packet()
        cls.base=old.packet()
        cls.release=kg.release(cls.new)

    def test_saved_review_and_archive_inventory(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            current = root / "current"
            (root / "field_map.json").write_bytes(self.base["field_map.json"])
            for name, data in self.new.items():
                dest = current / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            members, text = saved.check_review(root, current)
            saved.check_minimization(members, text)
            saved.check_earlier_paths(members)
            changed = members.copy()
            path = "research_review/v2/design.json"
            plan = c.read(changed[path])
            plan["roster"][0]["historical_version"] = "incorrect"
            changed[path] = c.canonical(plan)
            with self.assertRaisesRegex(ValueError, "history mismatch"):
                saved.check_earlier_paths(changed)
            with self.assertRaisesRegex(ValueError, "private reference"):
                saved.check_minimization(members, text + b" /Users/example")
            extra = current / "UPLOAD_ONLY/V201_Design.zip"
            extra.write_bytes(self.base["UPLOAD_ONLY/V201_Design.zip"])
            with self.assertRaisesRegex(ValueError, "extra or missing"):
                saved.check_review(root, current)

    def test_saved_review_rejects_extra_selection_and_detects_old_text(self):
        form = c.read(self.new["field_map.json"])
        prev = c.read(self.base["field_map.json"])
        form["registration_responses"]["344-86"] = prev["registration_responses"]["344-86"]
        self.assertNotEqual(saved.review_text(form), saved.CURRENT)
        form["registration_responses"]["344-73"].append(kg.SLOTS["344-42"])
        with self.assertRaisesRegex(ValueError, "344-73"):
            saved.review_text(form)

    def test_old_and_new_archives(self):
        self.assertEqual(old.release(self.base)['author_archive_sha256'],kg.ORIGINAL)
        self.assertEqual(self.release,c.read((HERE/'release.json').read_bytes()))
        self.assertEqual(self.new,kg.packet())
        for data,folder,release in ((self.new,kg.DEFAULT,self.release),
                                    (self.base,old.DEFAULT,old.release(self.base))):
            if folder.exists():
                self.assertEqual({p.relative_to(folder).as_posix():p.read_bytes()
                    for p in folder.rglob('*') if p.is_file()},data)
            if folder.with_suffix('.zip').exists():
                self.assertEqual(c.digest(folder.with_suffix('.zip').read_bytes()),
                                 release['author_archive_sha256'])

    def test_exact_form_diff(self):
        a,b=[c.read(f['field_map.json']) for f in (self.base,self.new)]
        x,y=[v.pop('registration_responses') for v in (a,b)]
        self.assertEqual(a,b)
        self.assertEqual(len(y),29)
        self.assertEqual(set(x),set(y))
        self.assertEqual({k for k in x if x[k]!=y[k]},
            {'344-'+s for s in ['14','42','49','55','68','86']})
        self.assertLess(len(y['344-86']),2500)
        self.assertEqual(len(re.findall(r'\b[0-9a-f]{64}\b',y['344-86'])),7)
        self.assertIn('eligibility unknown',y['344-55'])
        self.assertIn('No ethics exemption',y['344-86'])
        for k,name in kg.SLOTS.items():
            if name==c.SLOTS[k]:
                self.assertEqual(self.new['UPLOAD_ONLY/'+name],self.base['UPLOAD_ONLY/'+name])
            self.assertEqual(y[k],[name])
        html=self.new['START.html'].decode()
        shown=[unescape(v) for v in re.findall(r'<pre lang="en">(.*?)</pre>',html,re.S)]
        self.assertEqual(shown[:3],[a['title'],a['description'],', '.join(a['tags'])])
        fields=c.read((old.R/'schema.json').read_bytes())['fields']
        self.assertEqual(shown[3:],[y[k] if isinstance(y[k],str) else y[k][0] for k in fields])
        self.assertIn('A v2-KG',html)

    def test_roster_and_groups(self):
        a=c.read((kg.V2/'design.json').read_bytes())
        groups,_=kg.materials()
        b=c.read(groups['344-42'][c.BASE+'design.json'])
        self.assertEqual(b.pop('filing_variant'),'A-KG')
        orig=a.pop('roster')
        new=b.pop('roster')
        self.assertEqual(a,b)
        owners=[r.pop('github').split('/')[0].casefold() for r in orig]
        aliases=[r.pop('owner_group') for r in new]
        self.assertEqual(orig,new)
        self.assertEqual(len(orig),30)
        for i in range(30):
            for j in range(30):
                self.assertEqual(owners[i]==owners[j],aliases[i]==aliases[j])
        two=kg.minimize(dict(roster=[{'github':p} for p in ('Foo/x','bar/y','foo/z')]))
        self.assertEqual([r['owner_group'] for r in two['roster']],
                         ['owner-01','owner-02','owner-01'])

    def test_member_changes_and_privacy(self):
        a,b=[c.read(f['INDEX.json']) for f in (self.base,self.new)]
        self.assertEqual({k for k in set(a)|set(b) if a.get(k)!=b.get(k)},
          {c.BASE+n for n in ('design.json','check_public.py','LOCKS.md','STUDY.md',
                              'SOURCES.md','strata.md','CONDITIONS.md','clearance.py')})
        names=[r['github'] for r in c.read((kg.V2/'design.json').read_bytes())['roster']]
        for key,raw in self.new.items():
            if key.startswith('UPLOAD_ONLY/'):
                for name in names:
                    self.assertNotIn(name.encode(),raw)
                for private in (b'/Users/',b'/private/tmp/',b'/registries/drafts/',
                                b'approval-blank.json',b'evidence.json',b'Imran Zakirov'):
                    self.assertNotIn(private,raw)
        keys=c.read(self.new['approval-blank.json'])['evidence']
        self.assertEqual(keys,dict.fromkeys(kg.BEFORE))
        self.assertEqual(len(keys),11)
        self.assertEqual(c.read(self.new['gate_catalog.json'])['required_evidence']
                         ['before_acquisition'],dict.fromkeys(g.CHECKS))
        for key in keys:
            self.assertIn('| '+key+' |',self.new['AUTHOR_DECISIONS.md'].decode())

    def test_offline_extraction_and_rejection(self):
        def run(*args,rc=0):
            p=subprocess.run([sys.executable,'-ISB',*args],cwd=root,
                             capture_output=True,text=True)
            self.assertEqual(p.returncode,rc,p.stdout+p.stderr)
            return p.stdout
        with TemporaryDirectory() as t:
            root=Path(t)
            blob=old.archive({kg.KIT+'/'+k:v for k,v in self.new.items()})
            with ZipFile(BytesIO(blob)) as f:
                self.assertIsNone(f.testzip())
                f.extractall(root)
            folder=root/kg.KIT
            run(folder/'approval.py')
            blank=self.new['approval-blank.json']
            (root/'evidence.json').write_bytes(blank)
            self.assertIn('HOLD',run(folder/'approval.py','--private',root,rc=2))
            (root/'evidence.json').write_bytes(self.base['approval-blank.json'])
            run(folder/'approval.py','--private',root,rc=1)
            uploads=folder/'UPLOAD_ONLY'
            cmd=[folder/'check_public.py',uploads,self.release['index_sha256'],'--schema',
                 HERE.parent/'osf_schema_v4.json']
            run(*cmd)
            dest=root/'combined'
            for name in kg.SLOTS.values():
                with ZipFile(uploads/name) as f:
                    f.extractall(dest)
            run(dest/c.BASE/'test_public.py','-q')
            target=uploads/kg.SLOTS['344-42']
            target.write_bytes(self.base['UPLOAD_ONLY/V201_Design.zip'])
            run(*cmd,rc=1)
            run(folder/'approval.py',rc=1)


if __name__=='__main__':
    unittest.main()
