"""Synthetic probes. Nothing is imported from a project tree or receipt."""
import ast
from copy import deepcopy
import unittest

from .fingerprints import enter, fingerprint, leave
from .record import compare, decorate, strip
from .study import compare_call, known, matches_static, scheme


class Calls(unittest.TestCase):
    def test_literal_types(self):
        values = [False,0,0.0,-0.0,"0",None,[],(),{},[1],(1,),{"x":0}]
        self.assertEqual(len(values),len(set(map(known,values))))
        self.assertEqual(known({"x":0,"y":1}),known({"y":1,"x":0}))

    def test_opaque_is_not_consumed(self):
        it = iter([1,2])
        self.assertIsNone(enter([it])["first"])
        self.assertEqual(next(it),1)
        class Unreadable:
            def __iter__(self):
                raise AssertionError("must not iterate")
            def __repr__(self):
                raise AssertionError("must not format")
        self.assertTrue(fingerprint([Unreadable()])[1])
        self.assertTrue(fingerprint([float("nan")])[1])

    def test_decorate_only_selected(self):
        raw = b"# note\ndef other(): return True\ndef tested(x): return x\n"
        out = decorate(raw,"tested")
        self.assertTrue(out.endswith(b"@_astra_trace_call\ndef tested(x): return x\n"))
        with self.assertRaises(ValueError):
            decorate(out,"tested")

    def test_fill_defaults_versus_exact(self):
        sig = scheme(ast.parse("def f(x,y=False): return x").body[0])
        bound = sig.bind(1)
        bound.apply_defaults()
        e = enter(list(bound.arguments.values()))
        a = dict(e,call=known([[1],{}]),call_opaque=[])
        leave(a,True)
        b = dict(a,call=known([[1],{"y":False}]),values={known(True)})
        self.assertEqual(compare_call(a,{"x":b}),{"first":["x"],"bound":["x"],"same_bound":["x"]})
        b["call"] = a["call"]
        self.assertEqual(compare_call(a,{"x":b})["exact"],["x"])
        a["end"] = "raise"
        self.assertNotIn("exact",compare_call(a,{"x":b}))

    def test_duplicate_static_fact(self):
        rows = [dict(call="a",value="b",end="return",call_opaque=[])]
        self.assertEqual(matches_static([dict(call="a",value="b")]*2,rows),(2,1))

    def test_mismatched_wrapped_signal(self):
        profile = {"1":[dict(end="return",bound="a",value="x")]}
        wrapper = {"1":[dict(profile["1"][0],call="c",call_opaque=[])]}
        compare(wrapper,profile)
        for k in ("bound","value","end"):
            other = deepcopy(wrapper)
            other["1"][0][k] += "?"
            with self.assertRaises(ValueError):
                compare(other,profile)

    def test_status_preservation(self):
        expected = dict(status="ok",tests={"a":dict(result="passed",called=True)})
        extra = deepcopy(expected)
        extra["tests"]["a"]["visits"] = [{"x":1}]
        self.assertEqual(strip(extra,expected),{"0":[{"x":1}]})
        extra["tests"]["a"]["result"] = "failed"
        with self.assertRaises(ValueError):
            strip(extra,expected)


if __name__=="__main__":
    unittest.main()
