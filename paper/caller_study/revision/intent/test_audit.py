"""Mock input only, never an external check."""
import csv
import io
import json
import unittest

from . import audit as a, schedule as s, score


class AuditTests(unittest.TestCase):
    def test_anonymous_packet(self):
        def fake(shared):
            y = [['value','x'],['value','x' if shared else 'y']]
            return dict(calls=[dict(index=i,selected=y,explicit=y) for i in range(10)])
        data = {pid: fake(pid in ('P05','P10','P25')) for pid in score.PID}
        p = s.PROFILES[0]
        first = next(s.grid('P01',False))
        event = {'raw':'"A"', 'letter':'A'}
        with self.assertRaises(ValueError):
            a.packet(data,{})
        files = a.packet(data,{('main',p): {first:event}})
        self.assertEqual(len(files['outputs.csv'].splitlines()),301)
        self.assertEqual(len(files['responses.jsonl'].splitlines()),6228)
        self.assertTrue(all(k not in ''.join(files.values()).casefold() for k in s.PROFILES))
        rows = [json.loads(v) for v in files['responses.jsonl'].splitlines()]
        seen, = [r for r in rows if r['answer'] is not None]
        self.assertEqual(seen['answer'],'"A"')
        self.assertNotIn('physical',seen)
        for k,n in zip(('blocks','controls','summary'),(270,18,1)):
            forms = list(csv.DictReader(io.StringIO(files[k+'.csv'])))
            self.assertEqual(len(forms),n)
            self.assertFalse(any(r[q] for r in forms for q in a.AIMS[k]))

    def test_form_comparison(self):
        key = {('all',): (0.07,0.01,0.09,22,0,8,0.065,0.081)}
        header = 'set,delta,lower,upper,positive,tied,negative,omit_min,omit_max\n'
        row = 'all,0.07,0.01,0.09,22,0,8,0.065,0.081\n'
        def count(text):
            return sum(r['match'] for r in a.verify_response('summary',header+text,key))
        self.assertEqual(count(row),8)
        self.assertEqual(count(row.replace('0.07','')),7)
        self.assertEqual(count(row.replace('22','21')),7)
        for bad in ('',row+row,row.replace('all','P01'),row.replace('0.07','nan')):
            with self.assertRaises(ValueError):
                count(bad)
