import unittest
from collections import defaultdict
from ..record import build, digest, obj_hash, lines, started, recover, wire, utc
from .plan import cases, make, scalar, NAMES

class DesignTests(unittest.TestCase):
    def test_counterbalance(self):
        rows = list(make(cases('dev')))
        self.assertEqual(len(rows), 40)
        groups = defaultdict(dict)
        for row in rows:
            m = row['meta']
            groups[m['case'],m['flip']][m['arm']] = row['prompt']
            self.assertNotIn('meta', wire(row,'test'))
        for key in groups:
            g = groups[key]
            self.assertEqual(g['keep'][:-1],g['change'][:-1])
            self.assertNotEqual(g['keep'][-1],g['change'][-1])
            self.assertEqual(sum(a!=b for a,b in zip(g['high'],g['low'],strict=True)),8)
            self.assertEqual(g['keep'][-1],groups[key[0],1-key[1]]['change'][-1])
        self.assertEqual(len({(r['meta']['start'],r['meta']['shown']) for r in rows}),4)

    def test_typed(self):
        for wrong in ['True or False','0.0 + 0','import os','f()','...' ,'[0]','1e999','']:
            self.assertIsNone(scalar(wrong))
        self.assertNotEqual(scalar('None'),None)
        self.assertNotEqual(scalar('False'),scalar('0'))
        self.assertNotEqual(scalar('1.0'),scalar('1'))

    def test_uncertain_and_duplicate(self):
        name = NAMES['t'][0]
        h = dict(model=name,manifest='test',ollama='test',count=1,frozen_utc=utc())
        plan = build('test', name, list(make(cases('dev')))[:1])
        a = started(h,plan[0],obj_hash(h))
        b = dict(a,status='received',response='0',response_sha256=digest('0'),reported=name,
                 finish='stop',input_tokens=50,output_tokens=1,seconds=.1,finished_utc=utc())
        self.assertEqual(recover(h,plan,lines([a,b]),True),[b])
        for data in [b'',lines([a]),lines([a,b,a,b]),lines([a,dict(b,response='1')]),lines([a,b])[:-1]]:
            with self.assertRaises(ValueError):
                recover(h,plan,data,True)
