"""Synthetic checks. Do not load or evaluate submitted files here."""
import unittest

from .bounds import extrema, reweight, rule_sets
from .examples import assess, calls, file_counts
from .impact import mass
from .material import check_grid, relation


class AdditionalChecks(unittest.TestCase):
    def test_source_differences(self):
        s = 'def fn(x):\n    """Keep."""\n    return x\n'
        self.assertEqual(relation(s,s,"fn"),"exact")
        self.assertEqual(relation(s,s+"\n","fn"),"same_syntax")
        self.assertEqual(relation(s,s.replace("Keep","Leave"),"fn"),"docstring")
        self.assertEqual(relation(s,s.replace("return x","return not x"),"fn"),"other_syntax")

    def test_only_alone_confirms(self):
        # A bad batch yields two independent rechecks. A single changed sign
        # of zero survives. A transient exception in the batch does not.
        expected = [[[0.0],None],[[1.0],None]]
        grid = [[[[0.0]],{}],[[[1.0]],{}]]
        for reverse in (False,True):
            keys = []
            def bank(program,inputs):
                keys.append(inputs)
                if len(keys)==1:
                    return {"status":"exception"}
                x = inputs[0][0][0]
                return {"status":"ok","output":[-0.0 if not x else x]}
            result = check_grid("# test","U10",0,grid,expected,bank,reverse)
            self.assertEqual([r["index"] for r in result["differences"]],[0])
            self.assertEqual(len(keys),3)
            self.assertEqual(keys[0],keys[1:])

    def test_malformed_prompt_and_wrong_callee(self):
        s = '''def rgb2hex(rgb):
    """
    >>> rgb2hex other(0)
    "a"
    >>> wrong(0)
    "a"
    >>> rgb2hex((0.0, 0.0, 0.0))
    """
    return rgb
'''
        self.assertEqual([r["kind"] for r in calls(s,"U08")],["syntax","wrong_expression","missing_output"])

    def test_typed_output_and_representation(self):
        s = '''def is_sorted(values):
    """
    >>> is_sorted([1, -1, 2], strict=False)
    True
    """
    return False
'''
        def run(answer):
            rows = assess(s,"U04",lambda *_:dict(status="ok", output=answer))
            self.assertEqual(rows[0]["input"],[[[1,-1,2]],dict(strict=False)])
            return file_counts(rows)
        self.assertEqual(run(False)["call_errors"],1)
        self.assertEqual(run(1)["call_errors"],1)
        self.assertEqual(run(True)["affected"],0)

    def test_common_file(self):
        # A shared file loses 4 in one view and 4 in the other. These cancel.
        f = {"same":-4+4, "left":-1, "right":2}
        rules = rule_sets(set(f),{"left"},{"right"})
        self.assertEqual(extrema(3,f,*rules["free"]),
                         dict(min=dict(value=2,reject=["left"]),max=dict(value=5,reject=["right"])))
        fixed = extrema(3,f,*rules["both"])
        self.assertEqual(fixed["min"],fixed["max"])
        self.assertEqual(fixed["max"]["value"],2)
        with self.assertRaises(ValueError):
            rule_sets(set(f),{"same"},{"same"})
        with self.assertRaises(ValueError):
            extrema(3,f,{"absent"},set())

    def test_project_weights(self):
        self.assertEqual(reweight({"a":1,"b":7}),
                         dict(tv="1/6",project_weights=dict(a="1/3",b="2/3"),gain_pp="5"))
        self.assertIsNone(reweight({"a":4,"b":4}))
        self.assertEqual(reweight({"a":6,"b":6})["tv"],"0")
        with self.assertRaises(ValueError):
            reweight({"a":0,"b":0,"c":6})

    def test_mass(self):
        g = {"view":"raw","n":9,"start":1,"producer":0,"confirmation":1}
        self.assertEqual([mass(dict(g,view=k)) for k in ("raw","masked","confirmed")],[1,5,10])
        self.assertEqual(mass(dict(g,start=0)),9)


if __name__=="__main__":
    unittest.main()
