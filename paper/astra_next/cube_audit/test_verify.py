"""Standalone checks, including a local optimality equation at every nonzero distance."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

spec = spec_from_file_location("cube_audit_verify", Path(__file__).with_name("verify.py"))
verify = module_from_spec(spec)
spec.loader.exec_module(verify)


class CubeAudit(unittest.TestCase):
    def test_certificate_checks(self):
        # AND has Walsh weights (-1, -1, -1). XOR has a four-row dependence.
        terms = [0, 1, 2]
        check = verify.valid_certificate
        self.assertTrue(check(4, 8, terms, True, (-1, -1, -1)))
        self.assertFalse(check(4, 8, terms, True, (0, -1, -1)))  # ties
        self.assertTrue(check(4, 6, terms, False, (1, 1, 1, 1)))
        self.assertFalse(check(4, 6, terms, False, (0, 0, 0, 0)))
        self.assertFalse(check(4, 6, terms, False, (-1, -1, -1, -1)))
        self.assertFalse(check(4, 6, terms, False, (1, 1, 1, 2)))

    def test_all_distances(self):
        for d, class_count in [(2, 4), (3, 14), (4, 222)]:
            n = 1 << d
            classes = list(verify.orbits(d))
            self.assertEqual(len(classes), class_count)
            bits = [1 << i for i in range(n)]
            parity = sum(b for i, b in enumerate(bits) if i.bit_count() % 2)
            prev = bytes([n]) * (1 << n)
            for k in range(d + 1):
                with self.subTest(d=d, k=k):
                    dist = verify.distances(d, k, classes)
                    self.assertEqual(len(dist), 1 << n)
                    self.assertEqual(dist, dist[::-1])
                    self.assertTrue(all(a <= b for a, b in zip(dist, prev)))
                    self.assertTrue(all(len({dist[m] for m in group}) == 1 for group in classes))
                    self.assertTrue(all(v == 1 + min(dist[m ^ b] for b in bits)
                                        for m, v in enumerate(dist) if v))
                    if k == 0:
                        self.assertEqual(dist, bytes(min(m.bit_count(), n - m.bit_count())
                                                     for m in range(1 << n)))
                    if k == d - 1:
                        self.assertEqual(dist.count(0), (1 << n) - 2)
                        self.assertEqual(dist[parity], 1)
                    if k == d:
                        self.assertEqual(dist, bytes(1 << n))
                    if (d, k) == (4, 2):
                        self.assertEqual(sha256(dist).hexdigest(),
                                         "45903807430ba8ab513c40a0804c4c9d01fb3c526c1799fb0af259c957458f3c")
                    prev = dist


if __name__ == "__main__":
    unittest.main()
