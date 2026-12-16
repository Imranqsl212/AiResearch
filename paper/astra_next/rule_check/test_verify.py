"""Small artificial histories, arithmetic checks and fail-closed comparisons."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from ..recount_other.design import CY_REQUEST, cycle_words
from .verify import archive, compare, summarize, verify
from .votes import Decision, block, deal, holdout


def sample():
    req = "AB"*5
    rows = []
    for first in range(10):
        for invert in (False, True):
            # Four consecutive agreements on a circle, then the complement.
            executed = "".join(c if (((j-first)%10 < 4) != invert) else ("B" if c=="A" else "A")
                               for j,c in enumerate(req))
            v = (0,-1,-1,-1,1,1,-1)[len(rows)%7]
            rows.append(Decision(req,executed,v,100+first))
    return rows


class Verify(TestCase):
    def test_folds(self):
        words = [x.pattern for x in sample()]
        self.assertEqual(deal(words),[f for f in (3,4,2,1,0,2,0,3,1,4) for _ in range(2)])
        with self.assertRaisesRegex(ValueError,"duplicate history"):
            deal(words[:-1]+[words[0]])
        with self.assertRaisesRegex(ValueError,"absent complement"):
            deal(words[:-1]+["0101010101"])

    def test_imitation_and_policy(self):
        data = sample()
        p = block(data, True)
        self.assertEqual([p[k] for k in ("n","valid","min_tokens","max_tokens")],[20,17,100,109])
        self.assertEqual(block(data[::-1],True),p)
        z = p["results"]
        self.assertEqual(z["positions_2"],dict(fit_errors=4,held_errors=13,subset=40,policy_ceiling=12))
        for k in range(5):
            self.assertEqual(z[f"positions_{k}"],z[f"histogram_{k}"])
        opposite = [replace(r,vote=5-r.pattern.count("1")) for r in data]
        self.assertEqual(block(opposite,False)["results"]["agreements"],
                         dict(policy_ceiling=20,fit_errors=0,held_errors=0,subset=0))

    def test_ties_and_absences(self):
        # Train on equal votes in cell x when scoring the first decision.
        # The lone vote in y lands in a previously unseen cell.
        observations = [(1,-1,0),(1,1,1),(-1,-1,2),(-1,-1,3),(1,0,4)]
        self.assertEqual(holdout(["xxxyz"]*5,observations,-1),1)
        self.assertEqual(holdout(["xxxyz"]*5,observations,1),4)
        for invalid in (False,True):
            rows = [replace(x,vote=int(not invalid)) for x in sample()]
            out = block(rows,False)
            self.assertEqual(out["valid"],0 if invalid else 20)
            for k in range(5):
                fit = out["results"][f"positions_{k}"]
                self.assertEqual(fit["subset"],2**k-1)
                self.assertEqual(fit["fit_errors"],0)

    def test_balanced_design_with_simulated_choices(self):
        # Only the generated words. No input files or observed answers.
        examples = [Decision(CY_REQUEST, w, 0, 100) for w in cycle_words()]
        ideal = [replace(r,vote=r.pattern.count("1")-5) for r in examples]
        scores = block(ideal,True)["results"]
        for k in (3,4):
            model = scores[f"positions_{k}"]
            self.assertEqual(model,scores[f"histogram_{k}"])
            self.assertEqual((model["policy_ceiling"],model["fit_errors"]),(28,12))
        self.assertEqual(scores["agreements"]["policy_ceiling"],40)
        self.assertEqual(scores["agreements"]["held_errors"],0)

    def test_wrong_context(self):
        rows = sample()
        with self.assertRaisesRegex(ValueError,"coverage"):
            summarize({"single":rows},20)
        rows[0] = replace(rows[0],request="BA"*5)
        with self.assertRaisesRegex(ValueError,"request changed"):
            block(rows,True)

    def test_report_drift(self):
        expected = {"block":{"valid":1,"subset":0}}
        for item in (dict(valid=True,subset=0),dict(valid=1,subset=1),dict(valid=2,subset=0),
                     dict(valid=1),dict(valid=1,subset=0,extra=0)):
            with self.assertRaisesRegex(ValueError,"report/block"):
                compare(expected,{"block":item})

    def test_closed_before_reading(self):
        with patch.object(archive,"check_closed",side_effect=ValueError("pending")) as closed, \
             patch.object(archive,"plan") as plans, patch.object(archive,"events") as events:
            with self.assertRaisesRegex(ValueError,"pending"):
                verify("cycle")
            self.assertEqual(set(closed.call_args.args[1]), {"cycle_q","cycle_g","cycle_t"})
            plans.assert_not_called()
            events.assert_not_called()
