"""SYNTHETIC DATA. Standard-library tests. No projects, inference or pytest."""
from copy import deepcopy
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import state_lab as lab
import mutable_state as m
from evidence import Unknown, tagged, wire, frozen
sys.path.pop(0)


def crossing(data):
    return json.loads(wire(data))


class Snapshots(unittest.TestCase):
    def test_all_mutable_partitions(self):
        # All assignments of four positions to four possible objects. There
        # are 15 equivalence relations including all equal and all distinct.
        for ctor in (list,dict):
            signatures={}
            for assignment in product(range(4),repeat=4):
                pool=[ctor() for _ in range(4)]
                seq=[pool[i] for i in assignment]
                pattern=tuple(assignment[i]==assignment[j] for i,j in combinations(range(4),2))
                frame,_=m.capture(*seq)
                self.assertEqual(wire(frame),signatures.setdefault(pattern,wire(frame)))
                restored=m.restore(crossing(frame))
                self.assertEqual(tuple(a is b for a,b in combinations(restored,2)),pattern)
            self.assertEqual((len(signatures),len(set(signatures.values()))),(15,15))

    def test_no_shared_immutable_leaf_signal(self):
        a=(bytes(range(9)),)
        b=tuple(list(a))
        self.assertIsNot(a,b)
        self.assertEqual(m.capture(a,a)[0],m.capture(a,b)[0])
        self.assertNotEqual(m.capture([],[])[0],m.capture(a,b)[0])

    def test_types_and_order(self):
        terms=[None,-1,1.0,True,False,0,-0.0,0.0,1,b"a","a",[],(),{},
               ("A",1),["A",1],{"b":[],"a":1},{"a":1,"b":[]},{True:1},{1:1}]
        snapshots=set()
        for x in terms:
            record,_=m.capture(x)
            y,=m.restore(crossing(record))
            self.assertEqual(tagged(x),tagged(y))
            snapshots.add(wire(record))
        self.assertEqual(len(snapshots),len(terms))

    def test_cycle_and_resource_controls(self):
        a=[]
        a.append((a,))
        b={}
        b["x"]=b
        deep=37
        for _ in range(19):
            deep=(deep,)
        for x in (a,b,set(),deep,object(),[[] for _ in range(33)],
                  float("inf"),float("nan"),1<<700,b"x"*257,"x"*260,
                  ["é"*256]*4,[None]*128):
            with self.assertRaises(Unknown):
                m.capture(x)

    def test_changed_links_and_reordered_nodes(self):
        data,objects=m.capture([["x"],[]])
        self.assertEqual(len(objects),3)
        self.assertEqual(data["roots"],[["ref",0]])
        for ref in (-1,4,True,0.0,0):
            copy=deepcopy(data)
            copy["nodes"][0][1][0][1]=ref
            with self.assertRaises(Unknown):
                m.restore(copy)
        copy=deepcopy(data)
        copy["nodes"].append(["list",[]])
        with self.assertRaises(Unknown):
            m.restore(copy)

    def test_cross_view_conflict(self):
        x=[1]
        before,refs=m.capture(x)
        record=dict(before=before,**m.post_state(refs,x,x))
        changed=dict(record,after=m.capture(x,list(x))[0])
        with self.assertRaisesRegex(Unknown,"exit projection"):
            m.replay(changed)
        with self.assertRaisesRegex(Unknown,"entry roots"):
            m.replay(dict(record,before=m.capture({})[0]))

    def test_history_is_needed_for_removed_values(self):
        a,b=[[]],[[]]
        before,old_a=m.capture(a)
        prior,old_b=m.capture(b)
        self.assertEqual(before,prior)
        a.pop().append(1)
        b.pop()
        final_a=m.post_state(old_a,a,True)
        final_b=m.post_state(old_b,b,True)
        self.assertEqual(final_a["after"],final_b["after"])
        self.assertNotEqual(final_a["retained"],final_b["retained"])
        for exit,expected in ((final_a,[1]),(final_b,[])):
            args=m.replay(crossing(dict(before=before,**exit)))
            self.assertEqual(m.readout((None,("prior",1)),*args),tagged(expected))

    def test_history_is_needed_for_replacement(self):
        a,b=[[]],[[]]
        before,old_a=m.capture(a)
        _,old_b=m.capture(b)
        b[0]=[]
        final_a=m.post_state(old_a,a,[])
        final_b=m.post_state(old_b,b,[])
        self.assertEqual(final_a["after"],final_b["after"])
        for exit,expected in ((final_a,[37]),(final_b,[])):
            args=m.replay(crossing(dict(before=before,**exit)))
            self.assertEqual(m.readout((("arg",0),("prior",1)),*args),tagged(expected))

    def test_all_static_nodes(self):
        o=lab.base.selector()
        self.assertEqual(set(lab.EXPECTED),set(lab.CASES))
        self.assertEqual(len(lab.CASES),12)
        for name,scenario in lab.CASES.items():
            lock=scenario.pair.locked(o)
            params,call=frozen(lock,scenario.pair.test)
            self.assertEqual((params,call.func.id,lock["stratum"]),({},"step","new"))
            a,b=lab.EXPECTED[name]
            self.assertEqual(a==b,scenario.difference=="same")

    def test_direct_caller_must_agree(self):
        x=[1]
        before,refs=m.capture(x)
        graph=dict(before=before,**m.post_state(refs,x,x))
        entry=dict(lab=dict(graph=graph,caller=tagged([1,37])),
                   observation=dict(domain=lab.c.DOMAIN,result=["return",tagged(x)],
                                    argument_after=tagged(x)))
        lab.check_readout("return_input","previous",entry)
        for changed in ("caller","observation","after"):
            record=deepcopy(entry)
            if changed=="caller":
                record["lab"]["caller"]=tagged([1])
            elif changed=="after":
                record["lab"]["graph"]["after"]=m.capture(x,x.copy())[0]
            else:
                record["observation"]["result"][1]=tagged((1,))
            with self.assertRaises(Unknown):
                lab.check_readout("return_input","previous",record)


class RepeatConsequences(unittest.TestCase):
    """Hypothetical projections only. No part of this class calls the pytest worker."""
    @classmethod
    def setUpClass(cls):
        cls.o=lab.base.selector()
        path=lab.HERE.parents[1]/"author_review/github/no_experts/contrast.py"
        if lab.c.digest(path.read_bytes())!="21a9b1669a859ea0a227782efdcf8bcc63a60c4607a8a68b7ac79910e124aab5":
            raise RuntimeError("unrecognized A-KG contrast source")
        spec=spec_from_file_location("synthetic_contrast",path)
        cls.c=module_from_spec(spec)
        spec.loader.exec_module(cls.c)

    def test_hypothetical_repeat_variation(self):
        o,c=self.o,self.c
        key=lab.CASES["return_input"].pair.locked(o)
        # Synthetic logical completions. The direct runs are all repeatable.
        # Vary only the answer-input alias on the last use of the previous file.
        x=[1]
        initial,refs=m.capture(x)
        value=dict(domain=lab.c.DOMAIN,argument_after=tagged(x),result=["return",tagged(x)])
        rows,plain=[],[]
        for n,file in enumerate(o.ORDER):
            graph=dict(before=initial,**m.post_state(refs,x,x if n==0 else x.copy()))
            proof={k:key[k] for k in o.PINNED}
            proof.update(implementation_sha256=key[file+"_sha256"],phase="call",hits=1,
                         origin="completed",verified=True,observation_sha256=lab.c.digest(wire(value)))
            rows.append(dict(observation=value,lab=dict(graph=graph),proof=proof,status="pass"))
            plain.append((file,"pass",proof))
        self.assertEqual(o.reduce_test(key,plain)["outcomes"],(0,0))
        for view in ("after","retained"):
            result=lab.extended(o,key,rows,view)
            self.assertEqual(result["outcomes"],(None,0))
            self.assertEqual(result["reasons"],("divergent",None))
            for w,s,expected in (("PPPP","MMMM",(0,1)),("MMPP","PPMM",(0,0)),
                                 ("MMMM","PPPP",(-1,0)),("IIPP","IMPM",(Fraction(1,4),Fraction(1,2)))):
                codes={"P":c.P,"M":c.M,"I":c.I}
                block={c.W:list(map(codes.get,w)),c.S:list(map(codes.get,s))}
                self.assertEqual(c.bounds(result["outcomes"],block)[c.PRIMARY],expected)

    def test_unknown_file_width_for_all_terminal_layouts(self):
        c=self.c
        n=0
        for decisions in product((c.P,c.M,c.I),repeat=8):
            w,s=decisions[:4],decisions[4:]
            p,m=(w.count(k)-s.count(k) for k in (c.P,c.M))
            for old,new in product((0,1,None),repeat=2):
                low,high=c.bounds((old,new),{c.W:w,c.S:s})[c.PRIMARY]
                self.assertEqual(4*(high-low),abs(p)*(old is None)+abs(m)*(new is None))
                n+=1
        self.assertEqual(n,59049)


if __name__=="__main__":
    unittest.main()
