"""An implementation cannot see which of the two possible clients will be scored."""
from itertools import product
import unittest
from .rules import *
from .study import inspect,counterfactual,orders,effective
from ..transfer.plan import plan
from ..transfer.checks import corpus,HERE,checks,wrapped
from ..sandbox import ReceiptBank,evaluation_key

def ok(value):
    return dict(status='ok',output=value)

class TestRules(unittest.TestCase):
    def test_distinct_json(self):
        for a,b in ((None,False),(False,0),(0,'0'),([1,1],[1]),('X','x')):
            self.assertFalse(equal(a,b))
            self.assertEqual(screen(Evidence([],b,a,1),ok(a)),'unchanged')
            self.assertEqual(screen(Evidence([],b,a,1),ok(b)),'pass')

    def test_visible_only(self):
        # Reject any accidental request for a hidden input, even for reference controls.
        cache = ReceiptBank(HERE/'controls.json.gz')
        used = set()
        for r in plan('t'):
            m = r['meta']
            if m['mode']!='edit' or m['view']=='confirmed':
                continue
            uid,s = m['uid'],m['start']
            case = corpus()[uid][0]
            prog = case['files'][1-s]
            shown = checks(uid)[0][1][0]
            def bank(src,x):
                self.assertEqual(x[0],shown)
                used.add(evaluation_key(src,x))
                return cache(src,x)
            fence = chr(96)*3
            end = dict(finish='stop',response=fence+'python\n'+prog+fence)
            e,a,b = inspect(r,end,bank)
            self.assertEqual((a,b),('pass','pass'))
            self.assertEqual(e.same,s==m['producer'])
            self.assertEqual(e.matches,m['n'])
            self.assertEqual(e.switch_tenths,5 if m['n'] is None else
                             10-m['n'] if s==m['producer'] else m['n'])
        self.assertEqual(len(used),52)  # 20 defaults + two overrides on 16 files.

    def test_superset(self):
        for s,p,y,override in product(range(2),range(2),[None,0,1,2],[True,False]):
            m = dict(start=s,producer=p,n=4,valid=True,kind='change',joint=None)
            e = Evidence([],p,s,4)
            proposed = [ok(0),ok(1)] if override else [ok(1),ok(1)]
            a = screen(e,ok(y))
            b = compatibility(e,ok(y),[ok(0),ok(1)],proposed)
            # Correct on this input and overrides is necessary. It need not be sufficient.
            outcomes = [None]+([y] if y in (0,1) and override else [])
            for final in outcomes:
                choices = counterfactual(dict(m,joint=final),e,a,b)
                for name in ('visible','overrides'):
                    after = effective(choices[name])
                    self.assertEqual(after==1-s,final==1-s)
                    self.assertGreaterEqual(int(after==s),int(final==s))
        self.assertEqual(screen(Evidence([],0,0,4),{'status':'exception'}),'unavailable')

    def test_third_value(self):
        e = Evidence([],0,0,1)
        self.assertEqual(screen(e,ok(2)),'pass')
        self.assertEqual(compatibility(e,ok(2),[ok(0),ok(1)],[ok(0),ok(1)]),'outside_modes')
        self.assertEqual(screen(Evidence([],1,0,1),ok(2)),'third_value')

    def test_no_hidden_reversal(self):
        e = Evidence([],1,0,9)
        with self.assertRaises(ValueError):
            counterfactual(dict(start=0,producer=0,n=9),e,'pass','pass')
        with self.assertRaises(ValueError):
            counterfactual(dict(start=0,producer=1,n=9,valid=True,joint=1),e,'unchanged','unchanged')

if __name__=='__main__':
    unittest.main()
