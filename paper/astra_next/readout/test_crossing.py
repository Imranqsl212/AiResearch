"""Render using planted decisions. Never open a reply archive."""
import unittest

from ..caller_test.study import audit
from ..crossed import plan,score
from ..crossed.test_crossed import oracle
from ..layout_vote.study import summary
from ..layout_vote.test_study import sample
from .crossing import output, validate


def published(a,b):
    items = plan.plan("t")
    data,groups,votes = {},{},{}
    for key,policy in (("t",a),("g",b)):
        rows = sample(items,policy)
        data[key] = score.summary(rows)
        groups[key] = audit([r for r in rows if r["arm"] in plan.ARMS])
        votes[key] = summary(rows)
    return data,groups,votes


class Publishing(unittest.TestCase):
    def test_physical_reversal(self):
        rows = published(oracle,lambda m:oracle(m)^1)
        a,b,c = output(*rows).values()
        self.assertIn("| Qwen3 | Raw | 256 | 0 | 0 | 256 | 256 | 0 | 0 |",a)
        self.assertIn("| Granite | Raw | 0 | 256 | 0 | -256 | -256 | 0 | 0 |",a)
        self.assertIn("| Qwen3 | Raw | 256 | 128 | 128 | 0 | 0 | 128 |",b)
        self.assertIn("| Granite | Raw | 0 | 0 | 32 | 0 | 0 | 0 | 0 |",c)
        self.assertIn("It missed that condition.",c)
        rows[1]["g"]["views"]["raw"]["caller"]["net"] = 1
        with self.assertRaises(ValueError):
            validate(*rows)

    def test_labels_and_partial_votes(self):
        rows = published(lambda m:m["swap"],lambda m:None if m["swap"] else oracle(m))
        a,b,c = output(*rows).values()
        self.assertIn("| Qwen3 | Raw | 32.0 | 32 |",c)
        self.assertIn("| Granite | Raw | 48.0 | 64 |",c)
        self.assertIn("| Granite | Raw | 128 | 64 | 64 to 128 | 0 | 0 to 64 | 64 |",b)
        self.assertIn("| Granite | Raw | 128 | 0 | 128 | 128 | 0 to 256 | 0 | 128 |",a)


if __name__=="__main__":
    unittest.main()
