from unittest import TestCase
from .plan import cases, make
from .score import project, metrics
from .switch import make as structured


class Controls(TestCase):
    def test_exact_policy(self):
        for rows in (list(make(cases('dev'))),list(structured('dev'))):
            for i in range(0,40,10):
                block = []
                for row in rows[i:i+10]:
                    m = row['meta']
                    s,z = m['start'],m['shown']
                    decision = dict(keep=s,change=1-s,high=z,low=1-z,mask=s)[m['arm']]
                    reply = ('"'+'AB'[decision^m['flip']]+'"'
                             if row['schema'] else m['values'][decision])
                    block.append((row,{'response':reply}))
                c = project(block)['counts']
                self.assertEqual([c[k] for k in ('raw_preserve','raw_repair','masked_preserve','masked_repair')],
                                 [18,18,20,0])
                self.assertEqual((c['both_labels'],c['reversal'],c['collision']),(1,1,0))
                self.assertEqual(metrics(c)['accuracy_gain'],40)

    def test_always_keep_and_malformed(self):
        rows = list(make(cases('dev')))[:10]
        m = rows[0]['meta']
        for response in (m['values'][m['start']],'no patch'):
            c = project([(r,{'response':response}) for r in rows])['counts']
            self.assertEqual((c['change'],c['both_labels'],c['collision'],c['reversal']),(0,0,2,0))
            self.assertEqual(c['unmatched'],10 if response=='no patch' else 0)
            self.assertEqual(metrics(c)['accuracy_gain'],0)

    def test_structured_prompt(self):
        for raw,pick in zip(make(cases('dev')),structured('dev'),strict=True):
            self.assertEqual(raw['meta'],pick['meta'])
            self.assertEqual(raw['prompt'].splitlines()[:-2],pick['prompt'].splitlines()[:-2])
            self.assertEqual(raw['prompt'][-1],pick['prompt'][-1])

    def test_structured_failures(self):
        from .crosscheck import destination_text
        choices = ['False','True']
        for raw in ('A','""','"AB"','"C"','false','0','null','[]'):
            self.assertIsNone(destination_text(raw,choices))
        self.assertEqual(destination_text('"B"',choices),'True')
