"""SYNTHETIC DATA. Standard library checks. No pytest, collection or fixture execution."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cases as c
import evidence as e
import run as lab
sys.path.pop(0)


class Values(unittest.TestCase):
    def test_typed_observations(self):
        pairs=[(1,True),(1,1.0),(False,0),(0.0,-0.0),("a",b"a"),
               ([1],(1,)),({"a":0,"b":1},{"b":1,"a":0}),({True:1},{1:1})]
        for x,y in pairs:
            with self.subTest(x=x,y=y):
                self.assertNotEqual(e.wire(e.tagged(x)),e.wire(e.tagged(y)))

    def test_not_serializable(self):
        cyclic=[]
        cyclic.append(cyclic)
        for v in (cyclic,{1},object(),float("nan"),float("inf"),range(3)):
            with self.assertRaises(e.Unknown):
                e.tagged(v)
        a=[1]
        self.assertEqual(e.tagged([a,a]),e.tagged([[1],[1]]))

    def test_post_call_matters(self):
        xs=[1]
        before=e.tagged(xs)
        xs.append(2)
        self.assertNotEqual(before,e.tagged(xs))


class Mapping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o=lab.selector()

    def test_static_first_novel(self):
        param=0
        for name,sample in c.CASES.items():
            with self.subTest(name=name):
                locked=sample.locked(self.o)
                self.assertEqual(locked["row"],sample.index)
                params,call=e.frozen(locked,sample.test)
                self.assertEqual(call.func.id,"step")
                self.assertIs(bool(params),sample.index is not None)
                if params:
                    param+=1
                    self.assertEqual(locked["stratum"],"parameter")
                    with self.assertRaises(e.Unknown):
                        e.frozen(locked|dict(row=0),sample.test)
        self.assertEqual((len(c.CASES),param),(12,4))

    def test_same_syntax_different_indices(self):
        for key in ("equal_types","duplicate","signed"):
            sample=c.CASES[key]
            lock=sample.locked(self.o)
            a,_=e.frozen(lock,sample.test)
            b,_=e.frozen(lock|dict(row=2),sample.test)
            self.assertEqual(e.tagged(a),e.tagged(b))
            self.assertEqual(lock["row"],1)

    def test_identity(self):
        sample=c.CASES["equal_types"]
        locked=sample.locked(self.o)
        for field in ("name","path","line","test_sha256","file_sha256","call_line","assert_line",
                      "row","row_sha256"):
            with self.subTest(field=field),self.assertRaises(e.Unknown):
                e.frozen(locked|{field:False},sample.test)
        with self.assertRaises(e.Unknown):
            e.frozen(locked,sample.test+b"\n")

    def test_typed_parameter_after_expansion(self):
        expected={"equal_types":{"x":True,"expected":"bool"}, "signed":{"x":-0.0},
                  "nested":{"x":({"b":[b"a",-0.0],"a":(True,1)},)}, "duplicate":{"x":7}}
        for name,params in expected.items():
            sample=c.CASES[name]
            locked=sample.locked(self.o)
            actual,_=e.frozen(locked,sample.test)
            self.assertEqual(e.tagged(actual),e.tagged(params))

    def receipts(self):
        sample=c.CASES["mutating"]
        locked=sample.locked(self.o)
        def projection(which):
            observation=dict(domain=c.DOMAIN,result=["return",e.tagged(1)],
                             argument_after=e.tagged([1,2] if which=="previous" else [1]))
            proof={k:locked[k] for k in self.o.PINNED}
            proof.update(implementation_sha256=locked[which+"_sha256"],phase="call",hits=1,
                         origin="completed",verified=True,observation_sha256=c.digest(e.wire(observation)))
            return dict(status="pass",chosen="item",items=["item"],domain=c.DOMAIN,
                        hits=1,proof=proof,observation=observation)
        return [projection(file) for file in self.o.ORDER]

    def test_equal_verdict_distinct_postconditions(self):
        records=self.receipts()
        a=lab.reconcile(self.o,"mutating",records)
        self.assertEqual(a["outcomes"],(0,0))
        self.assertNotEqual(*a["traces"])

    def test_divergent_synthetic_repeat(self):
        sample=c.CASES["mutating"]
        records=self.receipts()
        last=records[-1]
        last["observation"]["argument_after"]=e.tagged([1,3])
        last["proof"]["observation_sha256"]=c.digest(e.wire(last["observation"]))
        rows=[(file,"pass",record["proof"]) for file,record in zip(self.o.ORDER,records,strict=True)]
        result=self.o.reduce_test(sample.locked(self.o),rows)
        self.assertEqual(result["outcomes"],(None,0))
        self.assertEqual(result["reasons"],("divergent",None))
        with self.assertRaisesRegex(e.Unknown,"different verdicts"):
            lab.reconcile(self.o,"mutating",records)

    def test_incomplete_or_changed_receipts(self):
        clean=self.receipts()
        for bad in (clean[:-1],clean+clean[:1],clean[::-1][:2]+clean[:2]):
            with self.assertRaises(e.Unknown):
                lab.reconcile(self.o,"mutating",bad)
        for key,value in (("domain","ARCHIVAL STUDY"),("chosen","other"),("hits",True),("hits",2)):
            rows=deepcopy(clean)
            rows[0][key]=value
            with self.assertRaises(e.Unknown):
                lab.reconcile(self.o,"mutating",rows)
        for key,value in (("hits",True),("row",0),("observation_sha256","1"*64),("origin","target_exception")):
            rows=deepcopy(clean)
            rows[0]["proof"][key]=value
            with self.assertRaises(e.Unknown):
                lab.reconcile(self.o,"mutating",rows)


if __name__=="__main__":
    unittest.main()
