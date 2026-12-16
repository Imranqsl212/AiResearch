import unittest
from .study import *

class Forecast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = plan('t')
        cls.clients = {(r['uid'],r['start'],r['producer'],r['n']):r for r in clients()}

    def synth(self,fn):
        def pairs():
            for i,r in enumerate(self.rows):
                m = r['meta']
                yield dict(r,trial_id=i),dict(response=json.dumps(dict(answer=fn(m))),finish='stop')
        return observations(pairs(),self.clients)

    def test_oracle(self):
        study = compare(self.synth(lambda m:str(probability(m))))
        self.assertEqual(study['pairs'],{'tie':200})
        for v in study['views'].values():
            self.assertEqual(v['all']['expected_Brier'],.182)
            self.assertEqual(v['all']['reliability'],0)
            self.assertEqual(v['all']['exact'],200)
            self.assertEqual(v['all']['same_side'],160)

    def test_uninformative(self):
        v = summarize(self.synth(lambda m:'5'))
        self.assertEqual(v['expected_Brier'],.25)
        self.assertEqual(v['realized_Brier'],.25)
        self.assertEqual(v['resolution'],0)
        self.assertEqual(v['calibration'][0]['n'],400)

    def test_counterexamples(self):
        result = compare(self.synth(lambda m:str(10-probability(m) if m['view']=='raw' else probability(m))))
        self.assertEqual(result['pairs'],{'better':160,'tie':40})
        fails = summarize(self.synth(lambda m:7))
        self.assertIsNone(fails['expected_Brier'])
        self.assertEqual(fails['coverage_penalized'],1)

    def test_grid(self):
        self.assertEqual({r['prompt'] for r in self.rows},{r['prompt'] for r in plan('g')})
        self.assertEqual(len(schedule()),20)
        for r in self.rows:
            self.assertIn('A=?/10 B=?/10',r['prompt'])
            self.assertIn('Client confirmation: ?',r['prompt'])
            self.assertEqual(r['options']['num_ctx'],4096)
            self.assertNotIn('target',r['meta'])
        for a,f in product(range(11),repeat=2):
            test = summarize([dict(p=a,y=0,forecast=f)])
            by_cards = sum((f-10*(i<a))**2 for i in range(10))/1000
            self.assertEqual(test['expected_Brier'],by_cards)

if __name__=='__main__':
    unittest.main()
