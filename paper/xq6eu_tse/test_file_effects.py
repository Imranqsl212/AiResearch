"""Small exact counterexamples for the exploratory S9 holdout audit."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from file_effects import Entry, assess, exhaustive, partition, sample, subset_dist, training


def fixture(payload,c,l):
    return dict(payload=payload,C=c,L=l)


def example():
    return Entry(264,"lab/A",
        {"x":fixture("x",1,0),"y":fixture("y",1,0),"neutral":fixture("zero",0,0)},
        {"first":("x","x","y","neutral"),"second":("neutral",)},
        {"first":"h1","second":"h2"})


class FileTests(unittest.TestCase):
    def test_multivariate_counts(self):
        for n in range(1,7):
            for votes in product((-1,0,1),repeat=n):
                for m in range(1,n+1):
                    margins=list(map(sum,combinations(votes,m)))
                    strict=F(sum(k>0 for k in margins),len(margins))
                    weak=F(sum(k>=0 for k in margins),len(margins))
                    self.assertEqual(subset_dist(votes.count(1),votes.count(-1),votes.count(0),m),
                                     (strict,weak))
        with self.assertRaises(ValueError):
            subset_dist(0,1,0,0)

    def test_keep_a_repeated_string_on_a_different_path(self):
        r=assess(example())
        self.assertEqual(r["stats"]["n"],3)
        self.assertEqual(r["base"]["x"]["occurrences"],2)
        case,=[v for v in r["matched"] if v["key"]=="x"]
        self.assertEqual((case["train_P"],case["train_F"]),(2,1))
        self.assertEqual((case["size"],case["composition"],case["total"]),(F(1,2),F(1,2),1))
        self.assertEqual(case["total_tieL"],0)
        self.assertEqual(exhaustive([dict(case,scope="toy",compact=1,legacy=0)]),{"toy":2})

    def test_same_payload_across_different_literals(self):
        p=example()
        p.values["alt"]=fixture("x",0,1)
        self.assertEqual(training(p.values,p.values,"x"),{"y","neutral"})
        self.assertEqual(training(p.values,{"x","y","neutral"},"alt"),{"y","neutral"})

    def test_group_before_eligibility(self):
        p=example()
        r=assess(p.exclude({"h1"}))
        self.assertFalse(r["eligible"])
        self.assertFalse(r["matched"])
        s=assess(p.exclude({"h2"}))
        self.assertTrue(s["eligible"])
        self.assertFalse(s["matched"])

    def test_transitive_union_including_casefold(self):
        data={k:dict(meta=Entry(i,k,{}, {}, {"path":h}))
              for i,(k,h) in enumerate([("one/A","x"),("Other/B","x"),("other/C","z"),("last/D","u")])}
        self.assertEqual(len(partition(data,"owner")),3)
        self.assertEqual(len(partition(data,"blob")),3)
        self.assertEqual(sorted(map(len,partition(data,"union"))),[1,3])
        group=partition(data,"union")
        self.assertEqual(group,partition(dict(reversed(list(data.items()))),"union"))

    def test_ratio_resampling_and_single_group(self):
        d={"score":{"a":F(1),"b":F(1),"c":F(-1)}}
        groups=[("a","b"),("c",)]
        s=dict(sample(d,groups))["score"]
        self.assertEqual((s["delta_pp"],s["equal_group_pp"]),(F(1,3),F(0)))
        self.assertEqual((s["low_pp"],s["high_pp"],s["delete_largest"]),(-1,1,-1))
        self.assertIsNone(dict(sample(d,[("a","b","c")]))["score"]["low_pp"])
        with self.assertRaises(ValueError):
            list(sample(d,[("a","a"),("b","c")]))


if __name__=="__main__":
    unittest.main()
