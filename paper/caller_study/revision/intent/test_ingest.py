"""Tamper, interruption and format tests with a synthetic single-item ledger."""
from pathlib import Path
import gzip
import tempfile
import unittest
from . import ingest as k
from . import schedule as s
from .package import worker

T='2026-12-22T14:31:00.000Z'
AT=k.timestamp(T)
ROW=s.Row('P01','stated',1,0,1,1)
ITEMS=[(ROW,'This is not a study request.')]
PROFILE=dict(reported='fixture',thinking=False,device=0)
META=dict(mode='main',profile=PROFILE,offset=0)

class Checks(unittest.TestCase):
    def ledger(self,*,label='"B"',failure=False,orphan=False,mutate=None):
        msg=k.body(PROFILE['reported'],ITEMS[0][1],'main',False)
        a=dict(i=1,utc=T,request=worker.sha(worker.encode(msg)),previous=worker.sha(worker.encode(META)))
        b=dict(start=worker.sha(worker.encode(a)),utc=T,error='lost' if failure else None,
                result=None if failure else dict(model='fixture',vram_mib=1,prompt_n=10,reply=label,finish='stop'))
        if mutate:
            mutate(a,b)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'fixture.jsonl.gz'
            with gzip.open(path,'wb') as f:
                for item in ([a] if orphan else [a,b]):
                    f.write(worker.encode(item)+b'\n')
            summary=dict(starts=1,ends=int(not orphan),received=int(not orphan and not failure),
                         offset=0,digest=worker.digest(path))
            return dict(k.read_lane(path,META,summary,ITEMS,AT-1,AT+10,AT+100))

    def test_valid(self):
        v=self.ledger()[ROW]
        self.assertEqual(v['letter'],'B')
        self.assertEqual(v['state'],'valid')
        self.assertEqual(k.score.choose(ROW,v['letter']),0)

    def test_invalid_terminal(self):
        for a in ('B','"both"','1','true','{"choice":"B"}',''):
            with self.subTest(v=a):
                self.assertEqual(self.ledger(label=a)[ROW]['state'],'invalid')
        self.assertEqual(self.ledger(label=' " B " ')[ROW]['state'],'valid')

    def test_loss(self):
        self.assertEqual(self.ledger(failure=True)[ROW]['state'],'error')
        self.assertEqual(self.ledger(orphan=True)[ROW]['state'],'no_terminal')
        self.assertEqual(self.ledger(orphan=True)[ROW]['letter'],k.score.MISSING)

    def test_identity(self):
        for fun in (lambda x,y:x.update(i=2), lambda x,y:x.update(previous='0'*64),
                    lambda x,y:x.update(request='0'*64),lambda x,y:y.update(start='unrelated'),
                    lambda x,y:y.update(utc='2026-12-22T14:30:59Z'),
                    lambda x,y:y['result'].update(model='changed'),
                    lambda x,y:y['result'].update(prompt_n=4096),
                    lambda x,y:y['result'].update(vram_mib=0)):
            with self.assertRaises(ValueError):
                self.ledger(mutate=fun)

    def test_duplicate_and_gap(self):
        d,p={},{}
        for offset in (1,2):
            with self.assertRaises(ValueError):
                k.merge(d,p,'main','f',PROFILE,self.ledger(),offset)
        k.merge(d,p,'main','f',PROFILE,self.ledger(orphan=True),0)
        with self.assertRaises(ValueError):
            k.merge(d,p,'main','f',PROFILE,self.ledger(),0)
        with self.assertRaises(ValueError):
            k.merge(d,p,'main','f',{**PROFILE,'reported':'changed'},self.ledger(),1)

    def test_blind(self):
        x=list(k.planned_tables('main',ITEMS,{}))
        self.assertEqual(len(x),3)
        self.assertEqual({t['state'] for t in x},{'unlaunched'})
        self.assertEqual({t['physical'] for t in x},{None})
        for t in x:
            self.assertNotIn('This is not a study request.',str(t))

    def test_boolean(self):
        c=s.cases()
        for pid in s.SUBSET:
            for choice in [0,1]:
                r=s.Row(pid,'hidden',0,0,2)
                b=k.result_value(('true' if c[pid].options[choice] else 'false'),r,'value')
                self.assertEqual(k.score.choose(r,b),choice)
            self.assertEqual(k.result_value('"B"',r,'value'),k.score.INVALID)
