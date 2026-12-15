"""Bounds, prior evidence and scheduling controls, without any new model replies."""
from itertools import product
import unittest

from .bounds import set_bounds


class Sharp(unittest.TestCase):
    def test_every_missing_pattern(self):
        for row in product([0, 1, None], repeat=3):
            got = set_bounds([row])
            events = [(a-b, c-a, 2*a-b-c) for a,b,c in product(range(2), repeat=3)
                      if all(v is None or v == bit for v, bit in zip(row, (a,b,c)))]
            for i, name in enumerate(("order", "availability", "difference")):
                vs = [r[i] for r in events]
                self.assertEqual(got[name], dict(min=min(vs), max=max(vs)))
            hits = {x > 0 and z > 0 for x, y, z in events}
            self.assertEqual(got["forced"], all(hits))
            self.assertEqual(got["possible"], any(hits))

    def test_full_missing(self):
        full = set_bounds([(None, None, None)] * 160)
        self.assertEqual(full["difference"], dict(min=-320, max=320))
        self.assertEqual(full["order"], dict(min=-160, max=160))
        self.assertTrue(full["possible"])
        self.assertFalse(full["forced"])

    def test_shared_endpoint(self):
        r = set_bounds([(None, 0, 1), (1, 1, 0), (1, 1, 1)])
        self.assertEqual(r["difference"], {"min": 0, "max": 2})
        self.assertTrue(r["possible"])
        self.assertFalse(r["forced"])


class Schedule(unittest.TestCase):
    def test_last_step(self):
        from . import run
        blocks = run.d.schedule()
        self.assertEqual(run.next_block(0), tuple(blocks[0]))
        self.assertEqual(run.next_block(1280), None)
        self.assertEqual(run.next_block(1279), (blocks[-1][0], 639, 640))
        for count in (-1, True, 1281):
            with self.assertRaises(ValueError):
                run.next_block(count)

    def test_prefix(self):
        from . import run
        plans = run.d.plans()
        p = run.d.schedule()[0][0][-1]
        when = "2026-12-16T16:00:00+00:00"
        stamp = dict(started_utc=when, finished_utc=when)
        pairs = {k: [(r, None) for r in rows] for k, rows in plans.items()}
        self.assertEqual(run.chronology(pairs, when), 0)
        pairs[p][1] = (plans[p][1], stamp)
        with self.assertRaisesRegex(ValueError, "delivery order"):
            run.chronology(pairs, when)
        pairs[p][0] = (plans[p][0], stamp)
        self.assertEqual(run.chronology(pairs, when), 2)
        for t in (run.d.START_BEFORE, run.d.STOP):
            pairs[p][0] = (plans[p][0], dict(started_utc=t, finished_utc=t))
            with self.assertRaisesRegex(ValueError, "deadline"):
                run.chronology(pairs, when)

    def test_profile_identity(self):
        from . import run
        self.assertIsNotNone(run.instant(run.d.STOP))
        with self.assertRaisesRegex(ValueError, "UTC"):
            run.instant("2026-12-16T16:00:00-06:00")
