"""The upload and the raw result stay fixed during a validation repair."""
from unittest import TestCase
from .cpu_stage import verify_combined


class CombinedFacts(TestCase):
    def sample(self):
        return {
            "coverage": {
                "tests": {"omitted":False, "sha256":"t", "A_candidates":2,
                          "A_occurrences":1,"A_excluded":1,"parse_failures":1,
                          "D_occurrences":2},
                "other": {"omitted":False,"sha256":"o","C_occurrences":1}
            },
            "files": [
                dict(subset="tests", sites=[["A",1,0,"test","x"],["D",2,0,"api",0],
                                            ["D",3,0,"api",1]]),
                dict(subset="other", sites=[["C",5,0,"api","y"]])],
            "A":{"x":{}}, "B":{}, "C":{"y":{}}, "issues":[["name","digest","type"]]
        }

    def test_nested_coverage(self):
        sample=self.sample()
        verify_combined(sample)
        self.assertEqual(sample,self.sample())

    def test_swapped_subsets(self):
        sample=self.sample()
        sample["coverage"]["other"]["D_occurrences"]=2
        sample["coverage"]["tests"]["D_occurrences"]=0
        with self.assertRaisesRegex(ValueError,"section site totals"):
            verify_combined(sample)

    def test_omitted_section(self):
        sample=self.sample()
        sample["coverage"]["other"]={"omitted":True}
        with self.assertRaisesRegex(ValueError,"omitted"):
            verify_combined(sample)
        sample["files"].pop()
        sample["C"].clear()
        verify_combined(sample)

    def test_input_accounting(self):
        for feature in ("issues","A","C"):
            sample=self.sample()
            sample[feature].clear()
            with self.assertRaises(ValueError):
                verify_combined(sample)


class RelatedProjects(TestCase):
    def test_bridge_and_module_weight(self):
        from .related import connected, interval
        from fractions import Fraction as F
        members={"one":{"x"},"two":{"x","y"},"three":{"y","z"},"extra":set()}
        parts=connected(members)
        self.assertEqual(parts,[("extra",),("one","three","two")])
        table=interval({k:F(int(k!="extra")) for k in members},parts)
        self.assertEqual((table["delta_pp"],table["equal_group_pp"]),(75.,50.))
        self.assertEqual((table["low_pp"],table["high_pp"]),(0.,100.))
        with self.assertRaises(ValueError):
            interval({"one":F(1)},parts)

    def test_file_and_payload_holdout(self):
        from .related import score_subset
        facts={"a":dict(payload="x",C=1,L=0),
               "b":dict(payload="y",C=1,L=0),
               "c":dict(payload="z",C=0,L=1)}
        files={"f":{"a","b"},"g":{"c"}}
        stats,m=score_subset(facts,files,{"f","g"})
        self.assertTrue(stats["eligible"])
        self.assertEqual((m["n"],m["compact"],m["payload"],m["file"]),(3,2,3,3))
        stats,m=score_subset(facts,files,{"f"})
        self.assertEqual((stats["n"],stats["adaptive_errors"],m["n"]),(2,0,0))
        stats,m=score_subset(facts,files,set())
        self.assertFalse(stats["eligible"])
        self.assertEqual(m["n"],0)

    def test_fixture_matched_by_path(self):
        from .continuation import matched_cases
        v=dict(frame="E",repo="test",eligible="True",split="payload",fixture="a",payload="p",
               L="0",C="1",adaptive="1",choice="C",training="3")
        path=dict(v,split="file",path="tests/one.py",adaptive="0",choice="L",training="1")
        rec,=matched_cases([path,v,dict(path,path="tests/two.py")])
        self.assertEqual((rec["n"],rec["reduced"],rec["increased"],rec["moves"]),(2,2,0,2))
        with self.assertRaises(ValueError):
            list(matched_cases([path,v,path]))
        with self.assertRaises(ValueError):
            list(matched_cases([v,dict(path,C="0")]))
