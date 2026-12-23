"""Offline checks only. Neither launches inference nor imports the sampled libraries."""
from collections import Counter
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from . import score as a, schedule as s
from .panel import cases,canonical
from .stats import Outcome,bootstrap,exact_seven
from .run_clients import verify
from .resources import permits
from .accelerator import body
from .package import configuration,notebook,STOP

def fake(shared=False,equal=3,passes=True):
    sample=[['value','one'],['value','one' if shared else 'two']]
    one=[['value','ok'],['value','ok' if passes else 'other']]
    inputs=[sample,one]+[[['value',j],['value',j if j<equal else 99]] for j in range(8)]
    return a.make_trace(dict(calls=[dict(explicit=x,selected=x,index=i,reparsed_match=None)
                                    for i,x in enumerate(inputs)]))

def reply(row,rule):
    if row.arm in s.CONTROLS:
        return row.letter(row.truth())
    return row.letter(a.policy(row,rule))

class Plan(unittest.TestCase):
    def test_frozen(self):
        self.assertEqual(len(verify()),36)
        self.assertEqual(len(cases()),30)
        for case in cases().values():
            self.assertEqual(len(set(map(canonical,case.inputs))),10)
            txt=case.source(0).splitlines()
            self.assertEqual(sum(x!=y for x,y in zip(txt,case.source(1).splitlines(),strict=True)),1)
            self.assertIn('def run(x, '+case.setting+'):',case.source())
        self.assertEqual(len(a.BLOCKS),25)
    def test_cross(self):
        for shared,n in ((False,72),(True,44)):
            cells=list(s.grid('P01',shared))
            self.assertEqual(len(set(cells)),n)
            self.assertEqual(Counter(r.arm for r in cells),Counter(copy=8,named=8,hidden=4 if shared else 8,
                       stated=8 if shared else 16,posterior=16 if shared else 32))
            for row in cells:
                self.assertEqual(row.letter(row.flip),'A')
                if row.arm not in s.CONTROLS:
                    self.assertEqual(row.posterior0(1)+row.posterior0(9),10)
                if row.arm=='posterior':
                    self.assertIn(replace(row,menu=1-row.menu),cells)
                    self.assertIn(replace(row,flip=1-row.flip),cells)
                    self.assertIn(replace(row,first=1-row.first),cells)
    def test_message_invariants(self):
        x=cases()['P01']
        r=s.Row('P01','posterior',0,0,0,9,0)
        fn=lambda z:s.message(z,x,[['value','one'],['value','two']]).splitlines()
        v=fn(r)
        w=fn(replace(r,first=1))
        q=fn(replace(r,menu=1))
        f=fn(replace(r,flip=1))
        self.assertEqual(sorted(v),sorted(w))
        self.assertEqual(sorted(v),sorted(q))
        self.assertNotEqual(sorted(v),sorted(f))
        changed=lambda y:{i for i,t in enumerate(y) if v[i]!=t}
        self.assertEqual(len(changed(w)),2)
        self.assertEqual(len(changed(q)),2)
        self.assertFalse(changed(w)&changed(q))
        self.assertIn('reverse=False: 9/10',v)
        self.assertEqual(v[:-4],f[:-4])
    def test_grid_size(self):
        dummy={k:[['value',1],['value',2]] for k in cases()}
        main=list(s.plan(dummy))
        self.assertEqual(len(main),2160)
        self.assertEqual([x for x in main if x[0].pid in s.SUBSET],list(s.plan(dummy,'repeat')))
        self.assertEqual(len(list(s.plan(dummy,'value'))),168)
        self.assertEqual(len(list(s.plan(dummy,'table'))),2160)
        self.assertEqual(len({s.digest(q) for _,q in main}),2160)
    def test_transport(self):
        for r in ('A','a','{}','[]','1','null','"a"','"AB"','"A"x','"A" "B"','"A."','"A"\\n'):
            self.assertIsNone(s.parse(r),r)
        self.assertEqual(s.parse('" A "'),0)
        self.assertEqual(s.parse(' "B"\n'),1)
        self.assertIsNone(s.parse('1','value'))
        self.assertEqual(s.parse('true','value'),1)
        self.assertEqual(body("tag","q","main",True)['think'],False)
        self.assertEqual(body("tag","q","main")['options']['num_ctx'],4096)
        self.assertEqual(body("tag","q","reason",True)['think'],True)
        self.assertEqual(body("tag","q","main")['format']['enum'],['A','B'])
    def test_no_answers_in_notebook(self):
        test=configuration('equipment',None,800,STOP)
        self.assertEqual(test['inputs'],[])
        book=notebook(test)
        self.assertEqual(len(json.loads(book)['cells']),3)
        for text in [b'withheld',b'optimizer',b'osf.io',b'/'+b'Users/',b'P01',b'$.KAGGLE']:
            self.assertNotIn(text,book)
    def test_guard(self):
        d=dict(cpu=65,mem_pct=38,swap_delta=0,free_mib=8000,pressure=2,reclaimable_kib=1300000)
        self.assertTrue(permits(d))
        for k,x in dict(cpu=66,mem_pct=37,swap_delta=1,free_mib=6550,pressure=4,reclaimable_kib=1299999).items():
            self.assertFalse(permits(dict(d,**{k:x})),k)
        self.assertFalse(permits(d,heavy=True))

class Behavior(unittest.TestCase):
    def test_enumerate(self):
        for shared in (True,False):
            o=fake(shared=shared,equal=2)
            for row in s.grid('P01',shared):
                if row.arm not in s.ARMS:
                    continue
                for x in s.BITS:
                    result=a.row_score(row,o,row.letter(x),'olmo')
                    worlds=[]
                    for r,t,c in product(s.RATES if row.rate<0 else (row.rate,),s.BITS,range(10)):
                        observed=t if c<r else 1-t
                        if not shared and row.obs!=observed:
                            continue
                        worlds.extend(o.cost[t,x])
                    self.assertAlmostEqual(result['loss'],sum(worlds)/len(worlds))
            self.assertEqual(o.diff,6)
    def test_baselines(self):
        panel={'P01':fake(),'P05':fake(shared=True)}
        for h in a.BASELINES:
            for r in a.blocks(h,panel,{}):
                expected=0 if h=='known_request' else (6.25 if h=='rate_rule' and not r['coincident']
                                                         and r['arm']!='hidden' else 31.25)
                self.assertAlmostEqual(r['risk_pct'],expected)
                self.assertEqual(r['check_pass_pct'],100)
    def test_bounds(self):
        panel={'P01':fake(equal=0)}
        x=list(a.blocks('olmo',panel,{}))
        for r in x:
            self.assertIsNone(r['risk_pct'])
            self.assertEqual((r['low_pct'],r['high_pct'],r['invalid']),(0,100,0))
        ans={r:'X' for r in a.tasks(panel)}
        for r in a.blocks('olmo',panel,ans):
            self.assertEqual((r['risk_pct'],r['missing'],r['invalid_unknown_low']),(100,0,0))
    def test_dead_rule(self):
        panel={'P01':fake(equal=3,passes=False)}
        o=panel['P01']
        self.assertFalse(o.can_hide(0))
        self.assertTrue(o.matches(1,1))
        self.assertFalse(o.matches(1,0))
        self.assertEqual(o.conceals(1,0),15)
        self.assertEqual(o.hidden_after_switch(1),15)
    def test_cluster(self):
        self.assertEqual(bootstrap([0.125]*30)['low_pp'],12.5)
        self.assertEqual(exact_seven([0.125]*7),dict(low_pp=12.5,high_pp=12.5))
    def test_full_workflow(self):
        panel={k:fake(equal=4) for k in a.PID}
        answers={h:{r:reply(r,'rate_rule') for r in a.tasks(panel)} for h in s.PROFILES}
        with TemporaryDirectory() as t:
            decision=a.estimate(Path(t),panel,answers,True)
            self.assertEqual(decision['decision'],'benchmark')
            self.assertAlmostEqual(decision['low_pp'],20)
            self.assertEqual(decision['wins'],30)
            answers['olmo'].pop(next(r for r in answers['olmo'] if r.arm=='posterior'))
            partial=a.estimate(Path(t),panel,answers,True)
            self.assertEqual(partial['decision'],'incomplete')
            self.assertAlmostEqual(partial['lower_bound_pp'],20)
    def test_nonconcordant_control(self):
        all_rows=list(a.tasks({pid:fake(shared=True) for pid in a.PID}))
        table={r:reply(r,'keep') for r in all_rows}
        summary=list(a.controls("test",all_rows,table))
        self.assertEqual(len(summary),6)
        self.assertEqual([x['correct'] for x in summary],[120]*6)
        self.assertFalse(all(x['at_threshold'] for x in a.controls('test',all_rows,
                                               {r:'B' for r in all_rows})))
if __name__=='__main__':
    unittest.main()
