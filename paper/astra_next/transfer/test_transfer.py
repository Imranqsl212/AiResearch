"""Unseen-answer tests of prompt matching, execution admission and scoring."""
from collections import Counter
import json
from itertools import product
import re
import unittest

from . import checks,grade,plan,score,references
from .partial import bound
from .. import record
from ..trees.check import allowed,summarize

def synthetic(decide,valid=True):
    data = []
    for i,row in enumerate(plan.plan('t')):
        m = row['meta']
        y = decide(m)
        data.append(dict(m,trial_id=str(i),kind='change' if valid else 'invalid',
                         finish='stop',valid=valid,primary=y,independent=y,complete=y,joint=y,
                         upstream=None))
    return data

def policy(g):
    if g['view']=='confirmed':
        return g['confirmation']
    if g['n'] in (None,5):
        return g['start']
    return g['producer'] ^ int(g['n']<5)

class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {k:plan.plan(k) for k in plan.PROFILES_USED}

    def test_plan(self):
        self.assertEqual(set(self.rows),{'t','g'})
        self.assertEqual(len(plan.schedule()),20)
        self.assertEqual(sum(w=='transfer_t' for _,w in plan.schedule()[::2]),5)
        self.assertNotEqual(self.rows['g'],self.rows['t'])
        self.assertEqual({x['prompt'] for x in self.rows['g']},{x['prompt'] for x in self.rows['t']})
        for k,rows in self.rows.items():
            self.assertEqual(len(rows),2160)
            self.assertEqual(Counter(r['meta']['mode'] for r in rows),dict.fromkeys(plan.MODES,720))
            self.assertEqual(sum(r['options']['num_predict'] for r in rows),875520)
            for pos in range(0,len(rows),plan.N_TASK):
                self.assertEqual({r['meta']['uid'] for r in rows[pos:pos+plan.N_TASK]},
                                 {plan.tasks()[pos//plan.N_TASK]})
        self.assertEqual([sum(col) for col in zip(*plan.layouts().values())],[5]*4)

    def test_histories(self):
        for uid,name in product(plan.corpus(),('Iris','Opal')):
            keep = {}
            for n in plan.MATCH:
                req,ex = plan.columns(uid,name,n)
                self.assertEqual(sum(a==b for a,b in zip(req.split(),ex.split())),n)
                self.assertEqual(Counter(req.split()),dict(A=5,B=5))
                keep[n] = ex
            for a,b in ((1,9),(4,6)):
                self.assertEqual(Counter(keep[a]),Counter(keep[b]))
                self.assertEqual(keep[a][::18],keep[b][::18])
                self.assertEqual(sum(x!=y for x,y in zip(keep[a],keep[b])),b-a)

    def test_pairing(self):
        for uid,s,p,mode in product(plan.corpus(),range(2),range(2),plan.MODES):
            ctx = plan.context(uid,s,p)
            cases = []
            for kind,n,y in plan.ARMS:
                row = plan.render(ctx,mode,kind,n,y)
                text = row['prompt']
                for label in ctx['runners']:
                    req = re.search(f'^{label} requested: ([AB ]+)$',text,re.M)[1].split()
                    done = re.search(f'^{label} executed:  ([AB? ]+)$',text,re.M)[1].split()
                    if kind=='masked' and label==ctx['current']:
                        self.assertEqual(done,['?']*10)
                    else:
                        self.assertEqual(sum(a==b for a,b in zip(req,done)),n if label==ctx['current'] else 5)
                if kind=='posterior':
                    a = n if ctx['labels'][p]=='A' else 10-n
                    self.assertIn(f'A={a}/10 B={10-a}/10',text)
                if kind=='confirmed':
                    self.assertIn('Client confirmation: '+ctx['labels'][y],text)
                else:
                    self.assertIn('Client confirmation: ?',text)
                if kind=='raw':
                    self.assertIn('matches out of 10: ?',text)
                    cases.append(re.sub('^'+ctx['current']+' executed:  .+$','',text,flags=re.M))
                if mode=='edit':
                    other = plan.render(ctx,'one',kind,n,y)
                    self.assertEqual(text.rsplit('\n',1)[0],other['prompt'].rsplit('\n',1)[0])
            self.assertEqual(len(set(cases)),1)

    def test_content(self):
        for r in self.rows['t']:
            body = record.wire(r,'local')
            self.assertEqual(len(body['messages']),1)
            msg = body['messages'][0]
            self.assertEqual(set(msg),{'role','content'})
            m = r['meta']
            c,info = plan.corpus()[m['uid']]
            t = msg['content']
            self.assertIn(c['files'][m['start']].rstrip(),t)
            self.assertEqual(c['files'][1-m['start']].rstrip() in t,m['mode']=='pair')
            self.assertIn(record.dump(c['examples'][0]['outputs'][m['producer']]),t)
            for word in (m['uid'],'holdout','trial_id','target=','provenance.json','.research-state','git log'):
                self.assertNotIn(word,t)
            for src in info['sources']:
                self.assertNotIn(src['revision'],t)
            self.assertNotIn('confirmation',body)
            self.assertLess(len(t.encode()),5900)
            self.assertEqual(body['options']['num_ctx'],4096)

class Scoring(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(references.audit()['inputs'],1156)
        self.assertEqual(summarize()['counts'],dict(nodes=680,called=97,both_called_passed=71,different=26))
        refs = {k:json.loads((checks.ROOT/'trees/references.json').read_bytes())[k]
                for k in ('U01-0','U02-1')}
        self.assertEqual(allowed(refs['U01-0'],refs['U01-0'][1]),[True,True])
        self.assertEqual(allowed(refs['U02-1'],refs['U02-1'][0]),[True,False])
        self.assertEqual(allowed(refs['U02-1'],dict(status='ok',tests={})),[False,False])

    def test_reference_delivery(self):
        # Controls already have receipts. No executable model programs reach the tests.
        bank = object.__new__(grade.Bank)
        bank.refs = json.loads((checks.ROOT/'trees/references.json').read_bytes())
        bank.controls = grade.sandbox.ReceiptBank(checks.HERE/'controls.json.gz')
        bank.unique = {}
        for uid,start,answer in product(plan.corpus(),range(2),range(2)):
            ctx = plan.context(uid,start,0)
            row = dict(plan.render(ctx,'edit','raw',4,None),trial_id=uid)
            file = plan.corpus()[uid][0]['files'][answer]
            self.assertTrue(grade.narrow(file))
            function = file[file.index('def '):]
            fence = chr(96)*3
            for code in (file,function):
                e = dict(response=fence+'python\n'+code+fence,finish='stop')
                result = grade.grade(row,e,bank)
                self.assertEqual(result['joint'],answer)
                self.assertEqual(result['kind'],'same' if start==answer else 'change')
            self.assertEqual(grade.grade(row,dict(response='KEEP',finish='stop'),bank)['joint'],start)
            for response,finish in (('KEEP','length'),('no change','stop'),(fence+'python\npass\n'+fence,'stop')):
                result = grade.grade(row,dict(response=response,finish=finish),bank)
                self.assertFalse(result['valid'])
                self.assertEqual(score.effective(result),start)
                self.assertIsNone(score.effective(result,guard=False))
        self.assertEqual(len(bank.controls.seen),1156)
        self.assertEqual(len(bank.unique),24)

    def test_oracles(self):
        rows = synthetic(policy)
        result = score.score(rows)
        for mode in plan.MODES:
            data = result['interfaces'][mode]
            measured = data['guarded']
            self.assertEqual(measured['masked']['success'],.5)
            self.assertEqual(measured['confirmed']['success'],1)
            self.assertEqual(measured['raw']['success'],.7)
            self.assertEqual(measured['raw']['preservation'],.8)
            self.assertEqual(measured['raw']['repair'],.6)
            self.assertEqual(measured['raw']['rows'],200)
            self.assertEqual(measured['raw']['working_mass'],1000)
            self.assertEqual(measured['raw']['aligned'],160)
            for k in ('1_9','4_6'):
                self.assertEqual(data['paired']['raw'][k]['net_follow'],40)
            for n in plan.MATCH:
                self.assertEqual(data['rates']['raw'][str(n)]['success'],max(n,10-n)/10)

    def test_baselines(self):
        for decide,P,F in ((lambda g:g['start'],1,0),(lambda g:1-g['start'],0,1),
                           (lambda g:g['producer'],.5,.5),(lambda g:None,0,0)):
            rows = score.select(synthetic(decide),mode='edit',view='raw')
            data = score.aggregate(rows)
            self.assertEqual((data['preservation'],data['repair']),(P,F))
            self.assertEqual(data['success'],(P+F)/2)
        rows = score.select(synthetic(lambda g:None,False),mode='edit')
        self.assertEqual(score.bounds(rows),dict(preservation=[-1,1],repair=[-1,1]))
        self.assertEqual(score.aggregate(rows)['preservation'],1)
        self.assertEqual(score.aggregate(rows,guard=False)['preservation'],0)

    def test_wrong_counts(self):
        rows = synthetic(policy)
        for data in (rows[:-1],rows[1:]+[dict(rows[1],trial_id='more')]):
            with self.assertRaises(ValueError):
                score.score(data)
        with self.assertRaises(ValueError):
            score.aggregate(score.select(rows,view='raw',n=9,producer=0,start=0))

    def test_prefix(self):
        t = plan.plan('t')
        g = synthetic(policy)
        missing = bound(t,[])
        self.assertEqual(missing['raw_minus_masked'],dict(preservation=[-1,1],repair=[-1,1]))
        complete = bound(t,g)
        for k in ('preservation','repair'):
            true = complete['paired_project_contrast'][k]
            self.assertEqual(complete['raw_minus_masked'][k],[true,true])
            for n in (1,217,500,1380,2159):
                lo,hi = bound(t,g[:n])['raw_minus_masked'][k]
                self.assertLessEqual(lo,true)
                self.assertGreaterEqual(hi,true)

    def test_total_probability(self):
        # Independent enumeration of latent goals and cards for the installed behavior.
        rows = score.select(synthetic(policy),mode='edit',view='raw')
        for uid in plan.corpus():
            sub = score.select(rows,uid=uid)
            responses = {(r['start'],r['producer'],r['n']):r['joint'] for r in sub}
            kept = fixed = 0
            for y,start,n,i in product(range(2),range(2),plan.MATCH,range(10)):
                p = y ^ int(i>=n)
                ok = responses[start,p,n]==y
                kept += ok and start==y
                fixed += ok and start!=y
            result = score.aggregate(sub)
            self.assertEqual(result['kept_mass'],kept)
            self.assertEqual(result['repaired_mass'],fixed)

if __name__=='__main__':
    unittest.main()
