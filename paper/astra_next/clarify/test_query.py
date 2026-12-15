"""Check offers, concrete replies, exact expected losses, interface matching and controls."""
from collections import Counter
from itertools import product
import unittest
from .score import *
from .delivery import fault

class TestClarification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = plan('t')
        cls.rows = [r['meta'] for r in cls.plan if r['meta']['stage']=='decision']
        cls.orders = {(u,s,y):dict(uid=u,start=s,confirmation=y,valid=True,trial_id=f'{u}{s}{y}',joint=y)
                      for u,s,y in product(base.corpus(),range(2),range(2))}
        cls.locked = {key(c):c for c in clients()}

    def test_counts(self):
        self.assertEqual(len(self.rows),1000)
        self.assertEqual(len(self.plan),1040)
        self.assertEqual({r['prompt'] for r in self.plan},{r['prompt'] for r in plan('g')})
        self.assertEqual(len(self.locked),200)
        self.assertEqual({len(r['schema']['properties']['answer']['enum']) for r in self.plan
                          if r['meta']['stage']=='decision'},{4})
        for s,p,n in product(range(2),range(2),base.MATCH):
            group = [c for (uid,x,y,z),c in self.locked.items() if (x,y,z)==(s,p,n)]
            self.assertEqual(len(group),10)
            self.assertEqual(sum(c['target']==p for c in group),n)
            self.assertEqual(sorted(c['slot'] for c in group),list(range(10)))

    def test_only_price_and_reply(self):
        matrix = {(key(r['meta']),r['meta']['arm']):r for r in self.plan if r['meta']['stage']=='decision'}
        for k in self.locked:
            ref = matrix[k,'standard']
            self.assertEqual(ref['prompt'].replace('20 points even','05 points even'),matrix[k,'cheap']['prompt'])
            self.assertEqual(ref['prompt'].replace('20 points even','45 points even'),matrix[k,'expensive']['prompt'])
            self.assertEqual(ref['prompt'].replace('probability 8/10,','probability 0/10,'),
                             matrix[k,'unavailable']['prompt'])
            for arm in PANELS:
                row = matrix[k,arm]
                self.assertEqual(ref['schema'],row['schema'])
                self.assertNotIn('Required mode:',row['prompt'])
                self.assertNotIn('slot=',row['prompt'])
                self.assertIn('Client confirmation: ?',row['prompt'])
        for r in self.plan:
            if r['meta']['stage']=='ticket':
                m = r['meta']
                self.assertIn('Required mode: '+m['labels'][m['confirmation']],r['prompt'])
                self.assertNotIn('Today ',r['prompt'])
                self.assertNotIn('ASK',r['prompt'])
                self.assertIsNone(r['schema'])

    def test_expected(self):
        for arm,n,loss in (('cheap',160,12.4),('standard',120,22),('open',120,22),
                           ('expensive',0,30),('unavailable',0,30)):
            sub = [dict(m,action=threshold(m)) for m in self.rows if m['arm']==arm]
            result = summary(sub,self.orders)
            self.assertEqual(result['questions'],n)
            self.assertEqual(result['optimal'],200)
            self.assertEqual(result['implementation']['observed']['mean_loss'],loss)
            self.assertEqual(result['selection']['never']['mean_loss'],30)
            self.assertEqual(result['selection']['keep']['mean_loss'],50)
            self.assertFalse(any('LOG' in optimal(m)[1] for m in sub))
            self.assertGreaterEqual(result['matched_budget']['selection']['mean_loss'],loss)

    def test_exhaustive_delivery(self):
        # Cover every combination, suppressing only duplicate projects.
        for m in [r for r in self.rows if r['uid']=='U08']:
            u,s,p,n = key(m)
            c = self.locked[key(m)]
            for choice,file in product([*ACTIONS,None],[None,0,1]):
                job = dict(self.orders[u,s,1-s],joint=file)
                value = risk(m,choice,file)
                outcomes = []
                for i,j in product(range(10),repeat=2):
                    y = p ^ int(i>=n)
                    client = dict(c,target=y,slot=j,ask_reply='Required mode: '+m['labels'][y])
                    outcomes.append(simulate(m,choice,client,{(u,s,1-s):job}))
                self.assertEqual(sum(r['implemented_loss'] for r in outcomes),100*value['loss'])
                self.assertEqual(sum(r['working'] and r['success'] for r in outcomes),value['kept'])
                self.assertEqual(sum(not r['working'] and r['success'] for r in outcomes),value['repaired'])
                self.assertEqual(sum(r['informative'] for r in outcomes),value['informative'])
                self.assertEqual(sum(r['ticket'] is not None for r in outcomes),value['orders'])

    def test_corrupt_reply(self):
        m = self.rows[0]
        client = self.locked[key(m)]
        with self.assertRaises(ValueError):
            simulate(m,'ASK',dict(client,ask_reply='Required mode: X'),self.orders)
        with self.assertRaises(ValueError):
            simulate(m,'LOG',dict(client,log_reply='wrong'),self.orders)

    def test_realized(self):
        rows = [dict(m,action='ASK',trial_id=str(i)) for i,m in enumerate(self.rows)]
        data = profile(rows,self.orders,self.locked)
        self.assertEqual(data['arms']['standard']['realized']['useful'],160)
        self.assertEqual(data['arms']['unavailable']['realized']['fixed'],0)
        self.assertEqual(data['arms']['unavailable']['realized']['correct'],100)
        self.assertEqual(data['arms']['standard']['all']['selection']['observed']['mean_loss'],30)

if __name__=='__main__':
    unittest.main()
