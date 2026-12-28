"""Small invented fixtures for the checkout-only packet preflight. No private records."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from author_packets import FORM, blank, groups, packet_results, packet_vectors, rows


class PreflightChecks(unittest.TestCase):
    def test_alias_permutations_not_mixing(self):
        raw = [("a",i) for i in (1,2)]+[("b",i) for i in (3,4)]
        self.assertEqual(groups(raw),groups([("y",3),("x",1),("y",4),("x",2)]))
        self.assertNotEqual(groups(raw),groups([("y",3),("x",1),("x",4),("y",2)]))
        self.assertNotEqual(groups(raw),groups(raw+[("b",4)]))

    def test_form_must_be_empty(self):
        head = FORM["tests"].replace(" ",",")+"\n"
        blank((head+"R01,,,,\n").encode(),"tests",[("R01",)])
        for bad in ("R01,,,format,\n","R01,,,,\nR01,,,,\n","R02,,,,\n","R01,,,\n"):
            with self.assertRaises(ValueError):
                blank((head+bad).encode(),"tests",[("R01",)])

    def test_reply_projection_is_closed(self):
        with self.assertRaises(ValueError):
            list(packet_vectors([{"profile":"X","arm":"copy","other":"answer key"}]))
        with self.assertRaises(ValueError):
            rows(b"item,choice,answer\none,,yes\n","item choice")

    def test_packet_false_pass_and_weight(self):
        values = {("P",i):("x","y","x","y") for i in range(10)}
        values["P",1] = ("x",)*4
        x = dict(profile="a",project="P",arm="stated",answer='"B"',file_A=1,observation="x",tenths=9)
        for p,obs,prob in ((1,"x",1),(1,"y",9),(0,"x",9),(0,"y",1)):
            b,_ = packet_results([dict(x,file_A=p,observation=obs)],values)
            self.assertEqual(b["a","P","stated"],dict(n=1,loss=8*prob,passed=10,false=prob))
        values["P",0] = ("x",)*4
        b,_ = packet_results([x],values)
        self.assertEqual(b["a","P","stated"],dict(n=1,loss=40,passed=10,false=5))

    def test_named_and_copy_have_different_margins(self):
        x = dict(profile="a",project="P",arm="named",answer='"B"',file_A=1,target=0)
        _,c = packet_results([x,dict(x,arm="copy",target="A")],{})
        self.assertEqual(len(c),3)
        self.assertEqual(c["a","named","letter","B"]["correct"],1)
        self.assertEqual(c["a","named","setting","0"]["correct"],1)
        self.assertEqual(c["a","copy","letter","A"]["correct"],0)

    def test_unexpected_reply_fails_closed_for_frozen_packet(self):
        for raw in (None,'"C"','bad','""'):
            with self.assertRaises(ValueError):
                packet_results([dict(profile="a",project="P",arm="copy",answer=raw)],{})


if __name__=="__main__":
    unittest.main()
