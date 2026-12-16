from unittest import TestCase
from .lab import export,grade,simple


class ExternalLab(TestCase):
    def test_visible_baseline(self):
        for name in ['literal','switch']:
            data=list(export(name))
            self.assertTrue(all('meta' not in row for row in data))
            result=grade(name,map(simple,data))
            c=result['counts']
            self.assertEqual((c['keep'],c['change'],c['both_labels'],c['reversal']),(120,120,60,60))
            self.assertEqual(result['uncertainty']['accuracy_gain']['estimate'],40)
            self.assertTrue(result['gate'])

    def test_assignment_controls(self):
        rows=list(map(simple,export('literal')))
        for broken in (rows[1:],rows[:-1],rows+[rows[-1]],[dict(rows[0],prompt_sha256='0')]+rows[1:],
                       [dict(rows[0],status='unavailable')]+rows[1:]):
            with self.assertRaises(ValueError):
                grade('literal',broken)
