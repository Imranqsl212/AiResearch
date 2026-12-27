"""Standalone integrity and methods checks. Synthetic inputs only."""
from datetime import timedelta
from fractions import Fraction as F
from itertools import product
import importlib
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
G=HERE.parent
sys.path[:0]=[str(HERE),str(G/'accelerated'),str(G/'registration'),str(G)]
import protocol as p
import estimands, chronology, timeline, ledger, acquisition, exposure, artifacts
import design
from check_public import digest, read


class Methods(unittest.TestCase):
    def test_version_bindings(self):
        self.assertEqual(Path(p.__file__).resolve(),G/'accelerated/protocol.py')
        self.assertIs(chronology.protocol,p)
        self.assertIs(ledger.p,p)
        self.assertIs(estimands.protocol,p)
        self.assertIs(acquisition.flow.p,p)
        spec=artifacts.config()
        self.assertEqual(len({r['repo_id'] for r in spec['roster']}),30)
        self.assertEqual(len(p.order([f'{i:032x}' for i in range(30)])),120)
        self.assertEqual(spec['ceilings']['candidates_for_review'],60)
        self.assertEqual(spec['request']['options'],p.OPTIONS)
        self.assertEqual(spec['profile_target']['profile']['template'],digest(b'{{ .Prompt }}'))

    def test_dates(self):
        s,e=timeline.window('A')
        self.assertEqual((p.frame(s)[1]-p.frame(s)[0]).days,334)
        self.assertEqual((timeline.window('analysis')[0]-timeline.window('acquire')[0]).days,70)
        with self.assertRaises(ValueError):
            timeline.receipt('A',submitted=s,approved=s,public=s,verified=e)
        for stage in ('A','B'):
            a,b=timeline.window(stage)
            with self.assertRaises(ValueError):
                timeline.receipt(stage,submitted=a,approved=None,public=a,verified=b-timedelta(seconds=1))

    def test_prior_use_requires_more_than_a_roster_match(self):
        index={key:set() for key in exposure.KEYS}
        index['repo_id'].add('23')
        args=dict(pid='P27',repo_id=23,issue=4,pull=8,implementation=['e'*40])
        self.assertEqual(exposure.prior_flags(index,**args),{'repo_id':['23']})
        index['issue'].add('23/4')
        index['project_input'].add('P27/'+digest(b'[1,2]'))
        index['literal'].add(digest(b'copy\0[1, 2]'))
        flags=exposure.prior_flags(index,values=[[1,2]],api_and_repr=[('copy','[1, 2]')],**args)
        self.assertEqual(set(flags),{'repo_id','issue','project_input','literal'})

    def test_early_missing_rank(self):
        rows=design.selection([(1,i,f'{i:040x}') for i in (1,2)])
        v, chosen, states=p.screen((1,),rows,{},issued=[rows[0][-1]])
        self.assertFalse(chosen)
        self.assertEqual(states[1],'unresolved')
        with self.assertRaises(ValueError):
            p.screen((1,),rows,{},issued=[row[-1] for row in rows])

    def test_exhaustive_contrasts(self):
        n=0
        for a,b in product((0,1,None),repeat=2):
            for cs in product((p.P,p.M,p.I,None),repeat=4):
                gain=p.gain_bounds(a,b,cs)
                other={p.P:p.M,p.M:p.P,p.I:p.I,None:None}
                self.assertEqual(gain[p.P],design.task_bounds(a,b,cs))
                self.assertEqual(gain[p.M],design.task_bounds(b,a,[other[v] for v in cs]))
                rows=list(p.contributions(a,b,cs))
                for j,k in enumerate((p.P,'balanced')):
                    totals=[sum(cell[j] for cell in row.values()) for row in rows]
                    self.assertEqual(gain[k],(min(totals),max(totals)))
                n+=1
        self.assertEqual(n,2304)

    def test_constant_letter_gain_and_nonresponse(self):
        task='b'*32
        ids={task:(1,'K')}
        choices={task+'.'+i:p.category('"A"',i,completed=True) for i in p.LAYOUTS}
        result=estimands.reduce_panel(ids,{task:(1,0)},choices)['panel']['gain']
        self.assertEqual(result[p.P],(F(1,2),F(1,2)))
        self.assertEqual(result['uniform'],(0,0))
        unknown=estimands.reduce_panel(ids,{task:(None,None)},dict.fromkeys(choices))
        self.assertEqual(unknown['panel']['gain'][p.P],(-1,1))
        self.assertIsNone(estimands.reduce_panel({},{},{})['panel'])

    def test_parity_fixture_inventory(self):
        import vectors
        rows=read((HERE/'vectors.json').read_bytes())
        self.assertEqual(set(rows),set(vectors.cases())|{'8167','8168','8169'})
        for key in ('8167','8168','8169'):
            self.assertEqual(rows[key]['tokens'],int(key))
        for key,display in read((HERE/'synthetic.json').read_bytes())['displays'].items():
            self.assertEqual(rows[key]['wrapped_sha256'],display['framed_sha256'])
            self.assertEqual(rows[key]['tokens'],display['tokens'])

    def test_wrong_materials_stop(self):
        for check in (artifacts.framing,artifacts.tokenizer):
            with self.assertRaises(ValueError):
                check(b'not supplied')
        report=read((HERE/'synthetic.json').read_bytes())
        self.assertEqual(report['header'],artifacts.HEADER)
        self.assertEqual(report['renderer'],artifacts.RENDERER)
        self.assertEqual(set(report['displays']),set(p.LAYOUTS))
        self.assertEqual({v['tokens'] for v in report['displays'].values()},{151})


def load_tests(loader, suite, pattern):
    for module in ('acquisition','custody','archive_check','masking','design','revision','duplicates',
                   'estimands','ledger','paired','verdicts'):
        suite.addTests(loader.loadTestsFromModule(importlib.import_module('test_'+module)))
    return suite


if __name__=='__main__':
    unittest.main()
