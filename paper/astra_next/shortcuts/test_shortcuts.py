"""Synthetic and input-only tests. No model answers."""
from itertools import product
from random import Random
import unittest

from .. import panel
from ..balanced_history.study import cycle
from .features import fields, folds, vote, fit, partitions, evaluate, code, ALL
from .study import block, extract, bigrams, run_lengths


def artificial(ctx=(0,0,0), matched=False):
    rows = (cycle(*ctx) if matched else
            [panel.render(panel.context(*ctx),'both','raw',row["bits"],5,row["id"]) for row in panel.DECK])
    out = []
    for row in rows:
        m = row["meta"]
        answer = m["labels"][m["producer"] ^ int(m['matches']==4)]
        item = {"response":'{"answer":"'+answer+'"}',"finish":"stop","input_tokens":500}
        out.append(extract(row,item))
    return out


class ShortcutTests(unittest.TestCase):
    def test_real_design_policy(self):
        for matched,n,ceiling in [(False,60,40),(True,40,28)]:
            for ctx in [(0,0,0),(2,1,0),(1,1,1)]:
                data = artificial(ctx, matched)
                summary = block(data,ctx[1]==ctx[2])
                self.assertEqual((summary['n'],summary['valid']),(n,n))
                f = summary['results']
                self.assertEqual(f['positions_4']['policy_ceiling'],ceiling)
                self.assertEqual(f['positions_4']['fit_errors'],n-ceiling)
                self.assertEqual(f['positions_0']['held_errors'],n//2)
                self.assertEqual(f['agreements']['held_errors'],0)
                self.assertEqual(f['histogram_0']['fit_errors'],n//2)
                if matched:
                    for k in range(5):
                        self.assertEqual(f['positions_'+str(k)], f['histogram_'+str(k)])

    def test_reverse_response_and_invalid(self):
        data = [(x,w,not a,t) for x,w,a,t in artificial()]
        b = block(data,True)
        self.assertEqual(b['results']['positions_4']['fit_errors'],20)
        self.assertEqual(b['results']['agreements']['held_errors'],0)
        c = block([(x,w,None,t) for x,w,a,t in data],True)
        self.assertEqual(c['valid'],0)
        self.assertTrue(all(row['held_errors']==0 for row in c['results'].values()))
        self.assertEqual(c['results']['positions_4']['policy_ceiling'],40)

    def test_folds_are_complementary_and_stable(self):
        for mode in (True,False):
            x = [v[0] for v in artificial(matched=mode)]
            def groups(items):
                return [set(v for i,v in enumerate(items) if m>>i&1) for m in folds(items)]
            groups1 = groups(x)
            self.assertEqual(sum(map(len,groups1)),len(x))
            self.assertEqual(set.union(*groups1),set(x))
            self.assertTrue(all(group=={a^ALL for a in group} for group in groups1))
            Random(8).shuffle(x)
            self.assertEqual(groups1,groups(x))
            with self.assertRaises(ValueError):
                folds(x[:-1])

    def test_rules(self):
        self.assertEqual(bigrams('ABABBBAA'),(1,2,2,2))
        self.assertEqual(run_lengths('ABAA'),(('A',1),('A',2),('B',1)))
        self.assertEqual(code('BAABBABBAB'),code('0110010010'))
        cells = fields(4,'aaab')
        self.assertEqual(vote(cells,1,2,True),15)
        self.assertEqual(vote(cells,1,2,False),0)
        self.assertEqual(vote(cells,3,4,False),7)

    def test_corrupt_prompt_and_invalid_answer(self):
        row = panel.render(panel.context(0,0,0),'both','raw','1100110011',5,'test')
        end = dict(response='{"answer":"A"}',finish='length',input_tokens=77)
        self.assertIsNone(extract(row,end)[2])
        row['meta']['matches'] -= 1
        with self.assertRaises(ValueError):
            extract(row,end)

    def test_train_only(self):
        # Perfect fit with one query. Identity cannot be inferred in a held-out,
        # unseen class. Unseen leaves predict the start, costing two errors.
        result = evaluate(partitions([0,1,0,1],[0]*4,1),10,5,False,[5,10])
        self.assertEqual(result,dict(fit_errors=0,held_errors=2,subset=1))

    def test_exhaustive_small(self):
        x = (0,1,2,3)
        for labels in product([None,0,1],repeat=4):
            a = sum(1<<i for i,v in enumerate(labels) if v==1)
            b = sum(1<<i for i,v in enumerate(labels) if v==0)
            e,m,_ = fit(partitions(x,[0]*4,1),a,b)
            direct = min((sum(int(v!=f[j>>k&1]) for j,v in enumerate(labels) if v is not None),1<<k)
                         for f in product((0,1),repeat=2) for k in range(10))
            self.assertEqual((e,m),direct)


if __name__=='__main__':
    unittest.main()
