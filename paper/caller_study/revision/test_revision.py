import unittest

from .diagnostics import _transition, _Status
from .metrics import signs, holm
from ..followup.recount import parse_item


class RevisionTests(unittest.TestCase):
    def test_format_contract(self):
        for arm, ok, wrong in (("json32",'"B"',"B"),("bare32","B",'"B"')):
            def run(text, reason="stop"):
                return parse_item("recovery-"+arm+"-row",{"reply":text,"finish":reason},"AB")
            self.assertEqual(run(" "+ok+"\n"),"B")
            for invalid in [wrong,"A B","b","Response "+ok, ""]:
                self.assertIsNone(run(invalid))
            self.assertIsNone(run(ok,"length"))

    def test_bounds(self):
        yes, no, missing = _Status(True,True,True), _Status(True,True,False), _Status(False,False,False)
        rows = [(no,yes),(yes,missing),(missing,no),(missing,missing)]
        result = _transition(rows, rows[:1], "correct")
        self.assertEqual(result["net"],1)
        self.assertEqual((result["min_net"],result["max_net"]),(-2,2))
        self.assertEqual((result["min_pp"],result["max_pp"]),(-50,50))

    def test_inference(self):
        self.assertEqual(signs(0,0),1)
        self.assertEqual(signs(3,3),1)
        self.assertEqual(signs(0,6),1/32)
        self.assertEqual(signs(6,0),1/32)
        self.assertEqual(holm([1,.01,.03,.03]),[1,.04,.09,.09])
