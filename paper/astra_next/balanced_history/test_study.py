import unittest
from .study import *

class Cycle(unittest.TestCase):
    def test_construction(self):
        self.assertEqual(design_check(),640)
        self.assertEqual(Counter(n for n,w in schedule()),{0:3,1:3,2:3,3:3})
        for k in panel.PROFILES:
            seen = Counter(r['prompt'] for r in panel.plan(k))
            self.assertEqual(Counter(seen[r['prompt']] for r in plan(k)),{0:640,1:128})

    def test_oracle(self):
        for ix in contexts():
            rows = cycle(*ix)
            def label(r):
                m = r['meta']
                return m['labels'][m['producer']^int(m['matches']==4)]
            good = count([observation(r,dict(response=json.dumps({'answer':label(r)}),finish='stop')) for r in rows])
            bad = count([observation(r,dict(response='...',finish='stop')) for r in rows])
            self.assertEqual(good,dict(n=40,valid=40,follow=20,optimal=40,keep=20,expected_tenths=240))
            self.assertEqual(bad,dict(n=40,valid=0,follow=0,optimal=0,keep=0,expected_tenths=0))

    def test_fixed(self):
        for name in ('A','B'):
            for ix in contexts():
                fixed = [observation(r,dict(response=json.dumps({'answer':name}),finish='stop')) for r in cycle(*ix)]
                self.assertEqual(count(fixed)['optimal'],20)
                self.assertEqual(count(fixed)['expected_tenths'],200)

    def test_date(self):
        self.assertNotEqual(local_date(dict(started_utc='2026-12-15T17:59:59+00:00')),
                            local_date(dict(started_utc='2026-12-15T18:00:00+00:00')))

if __name__=='__main__':
    unittest.main()
