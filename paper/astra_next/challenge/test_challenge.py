"""Finite audits, conditional guarantees and collection corruption controls."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ..record import dump
from . import design as d, runner as r


class Math(unittest.TestCase):
    def test_randomized_reader(self):
        # Per-word success of a uniformly random fixed query set with fair ties.
        for depth in range(1,9):
            masks=[sum(1<<j for j in subset) for subset in combinations(range(10),depth)]
            for bits in r.WORDS:
                word=int(bits,2)
                sign=1 if word.bit_count()==6 else -1
                advantage=[sign*(2*(word&mask).bit_count()-depth) for mask in masks]
                twice=sum(1+(x>0)-(x<0) for x in advantage)
                self.assertEqual(F(twice,2*len(masks)),d.ceiling(depth))

    def test_exact_rates(self):
        for j,p in enumerate([F(3,5),F(2,3),F(31,42),F(5,6)]):
            depth=2*j+2
            self.assertEqual(p,d.ceiling(depth))
            r0=d.plan(depth)
            self.assertEqual(r0,d.plan(depth-1))
            self.assertEqual(r0["threshold"],[12,15,25,59][j])
            self.assertEqual(r0["randomized"],[11,14,23,57][j])
            self.assertEqual(r0["n"],[11,15,24,57][j])
            self.assertLess(F(r0["predecessor"]["upper"]),d.POWER)
            self.assertEqual(F(r0["predecessor"]["randomized"])>=d.POWER,j in (1,2))
            self.assertLessEqual(F(r0["null"]["reject"]),d.ALPHA)
            self.assertGreater(F(r0["alternative"]["reject"]),d.POWER)
            for stats in [r0["alternative"],r0["null"]]:
                masses=stats["stop_mass"]
                self.assertEqual(sum(map(F,masses.values())),1)
                self.assertEqual(min(map(int,masses)),r0["k"]+(r0["s"]==0))
                self.assertEqual(max(map(int,masses)),r0["n"])

    def test_partial_errors(self):
        for params in d.RULES:
            n,k,s=params
            # Given a live prefix, the two extremal suffixes must imply
            # opposite decisions. Every early terminal prefix is irreversible.
            for i in range(n+1):
                for e in range(i+1):
                    for a in range(max(0,e-max(0,i-s)),min(e,s)+1):
                        state=d.decision(n,k,s,i,e,bool(a))
                        outcomes={(e+left<k or e+left==k and a+before==0)
                                  for left,before in [(0,0),(n-i,max(0,s-i))]}
                        expected="continue" if len(outcomes)>1 else ("reject" if True in outcomes else "inconclusive")
                        self.assertEqual(state,expected)

    def test_early_rules_small(self):
        params=d.RULES[0]
        n,k,s=params
        result={True:0,False:0}
        for bits in product((True,False),repeat=n):
            passed=bits.count(False)<k or bits.count(False)==k and all(bits[:s])
            for i in range(1,n+1):
                classification=d.path(bits[:i],params)
                if classification!="continue":
                    break
            self.assertEqual(classification,"reject" if passed else "inconclusive")
            result[passed]+=1
        self.assertEqual(result[True],1+comb(n-s,1))

    def test_edges(self):
        for x in (False,0,9,1.5):
            with self.assertRaises(ValueError):
                d.rule(x)
        with self.assertRaises(ValueError):
            d.path([1],d.RULES[0])
        with self.assertRaises(ValueError):
            d.path([False,True],d.RULES[0])
        self.assertEqual(d.path([False]*4,d.RULES[3]),"inconclusive")
        self.assertEqual(d.path([True]*53,d.RULES[3]),"reject")
        self.assertEqual(d.path([True]*52,d.RULES[3]),"continue")


class Recording(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest=Path(tmp.name)/"run"

    def test_blind_example(self):
        result=r.example(self.dest)
        self.assertEqual(r.replay(self.dest),result)
        self.assertEqual((result["hits"],result["count"],result["kind"]),(53,53,"illustration"))
        with self.assertRaises(FileExistsError):
            r.example(self.dest)

    def test_mark(self):
        ctx=r.context("C35",0,1)
        for i in (0,1,418,419):
            target=r.target(ctx,i)
            text=dump({"answer":target})
            self.assertTrue(r.mark(ctx,i,dict(response=text,finish="stop")))
            for response,finish in [(text,"length"),('{"answer":"A","answer":"B"}',"stop"),
                                    ("A","stop"),("","stop")]:
                self.assertFalse(r.mark(ctx,i,dict(response=response,finish=finish)))

    def test_duplicate_histories(self):
        questions=[]
        def callback(prompt,schema,options):
            questions.append(prompt)
            self.assertEqual(schema["required"],["answer"])
            self.assertEqual(options["num_predict"],32)
            return "invalid","stop"
        with patch.object(r.secrets,"randbelow",return_value=13):
            report=r.collect(self.dest,"invalid-only fixture",callback,depth=4)
        self.assertEqual(len(set(questions)),1)
        self.assertEqual((len(questions),report["count"],report["hits"]),(2,2,0))
        self.assertEqual(report["outcome"],"inconclusive")

    def test_unfinished(self):
        def stop(prompt,schema,options):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            r.collect(self.dest,"failure fixture",stop)
        self.assertFalse((self.dest/"result.json").exists())
        with self.assertRaises(ValueError):
            r.replay(self.dest)
        with self.assertRaises(FileExistsError):
            r.collect(self.dest,"failure fixture",stop)

    def test_mutations(self):
        r.example(self.dest,depth=4)
        for file in ["plan.json","events.jsonl","result.json"]:
            ref=self.dest/file
            raw=ref.read_bytes()
            for bad in (raw[:-1],raw+raw,raw.replace(b'"',b' "',1)):
                ref.write_bytes(bad)
                with self.assertRaises((ValueError,KeyError)):
                    r.replay(self.dest)
            ref.write_bytes(raw)
        log=self.dest/"events.jsonl"
        rows=log.read_bytes().splitlines(keepends=True)
        for bad in (rows[2:4]+rows,rows[2:],rows[:-2],rows[:-1],rows[:2]+rows[:2]+rows[4:]):
            log.write_bytes(b"".join(bad))
            with self.assertRaises(ValueError):
                r.replay(self.dest)

    def test_contexts(self):
        hashes=set()
        for task in r.panel.TASKS:
            for start,producer in product((0,1),repeat=2):
                m=r.manifest("user fixture",6,task,start,producer,"adapter")
                hashes.add(m["catalog_sha256"])
        self.assertEqual(len(hashes),16)
        for bad in (0.1,True,-1,420):
            with self.assertRaises(ValueError):
                r.question(r.context("totals",0,1),bad)
