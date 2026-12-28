"""Adversarial fixtures for the independent S9 search and scoring audit."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from selection import check_terminal, leave_payload, overlap, rank_key, s9_bytes, select, stratify


def hit(i, blob="1", **flags):
    return dict(dict(id=i, repo=f"User/Repo{i}", blob=blob*40, literal=False, strong=False,
                     test=True, weak=False), **flags)


class SearchTests(unittest.TestCase):
    def test_distinct_capped_blobs(self):
        hits = [hit(1, str(i), strong=i==0, weak=i<2, literal=i==3) for i in range(5)]
        self.assertEqual(rank_key("E","E",hits+hits)[0],(-1,-2,-3))
        self.assertEqual(rank_key("T","test",hits)[0],(-1,-3,0))
        self.assertEqual(rank_key("R","topic",hits)[0],(0,0,0))

    def test_never_uses_the_outcomes(self):
        x = [hit(i) for i in range(1,25)]
        y = [dict(h, result=-h["id"]) for h in reversed(x)]
        a,b = select({("R","topic"):x},set())
        self.assertEqual((a,b),select({("R","topic"):y},set()))
        self.assertEqual((len(a), b[0]["at_boundary"],b[0]["selected_at_boundary"]),(15,24,15))
        self.assertEqual([h["tie_sha256"] for h in a],sorted(h["tie_sha256"] for h in a))

    def test_case_and_id_exclusions_and_filter(self):
        parts={("R","one"):[hit(1),hit(2)],
               ("E","E"):[hit(1,repo="changed/alias"),hit(3,repo="user/repo1"),
                            hit(4,test=False),hit(5)]}
        a,b = select(parts,{"user/repo2"})
        self.assertEqual([h["repo_id"] for h in a],["1","5"])
        self.assertEqual(b[1]["earlier"],2)

    def test_fact_encoding(self):
        self.assertEqual(s9_bytes({"é":1,"a":0}),br'{"a":0,"\u00e9":1}')
        with self.assertRaises(ValueError):
            s9_bytes({"x":float("nan")})

    def test_terminal_ancestry(self):
        meta = dict(started="x",finished="y",commit="a"*40,facts_sha256="b"*64,archive_sha256="c"*64)
        def check(status,ident,prior="",**edits):
            raw = {**meta, "status":status, "duplicate_of":prior, **edits}
            log = dict(raw,repo_id=ident,attempts="1",last_bytes="3000")
            raw["attempts"] = [{"bytes":3000}]
            if status=="ok":
                raw["facts"] = {}
            check_terminal(raw,log,completed)
        completed = {}
        with self.assertRaises(ValueError):
            check("duplicate_commit","2","1")
        check("ok","1")
        check("duplicate_commit","2","1")
        with self.assertRaises(ValueError):
            check("ok","3")
        with self.assertRaises(ValueError):
            check("duplicate_commit","3","1",archive_sha256="d"*64)
        with self.assertRaises(ValueError):
            check("duplicate_commit","3","3")

    def test_normalization_and_tie(self):
        values = {str(i)*64:dict(payload=str(p)*64,C=c,L=l) for i,(p,c,l) in
                  enumerate([(3,1,0),(3,0,1),(4,1,0)])}
        m,f,e = leave_payload(values)
        self.assertEqual((m["groups"],m["n"],m["eligible"],e),(2,3,True,F(0)))
        self.assertEqual([x["choice"] for x in f.values()],["L","L","C"])
        del values["2"*64]
        self.assertIsNone(leave_payload(values)[2])
        self.assertIsNone(leave_payload({})[2])

    def test_nonbinary(self):
        with self.assertRaises(ValueError):
            leave_payload({"1"*64:dict(payload="b"*64,C=2,L=1)})

    def test_weights(self):
        weights,total = overlap([{"a":2,"b":6,"c":0},{"a":6,"b":1,"c":3}])
        self.assertEqual((weights,total),({"a":F(1,4),"b":F(1,10)},F(7,20)))
        with self.assertRaises(ValueError):
            overlap([{"a":1},{}])

    def test_no_support(self):
        a = dict(frame="E",segment="interim",scanned=True,eligible=True,
                 unique=2,priority="1 1 1",effect=F(1,2))
        b = dict(a,segment="continuation",priority="0 2 2",effect=F(-1,2))
        detail,cmp = stratify([a,b,dict(a,frame="T")])
        self.assertEqual(sum(bool(x["eligible"]) for x in detail),2)
        self.assertEqual(cmp[2]["overlap_exact"],F())
        self.assertIsNone(cmp[2]["adjusted_difference_pp"])
        self.assertIsNone(cmp[2]["interim_adjusted_pp"])

    def test_multiple_common_strata(self):
        a = dict(frame="E",segment="interim",scanned=True,eligible=True,
                 unique=2,priority="1 1 1",effect=F(1,2))
        b = dict(a,priority="0 2 2",effect=F(-1,2))
        logs = [a,b,b,b]+[dict(z,segment="continuation",effect=F()) for z in (a,a,a,b,b)]
        _,cmp = stratify(logs)
        self.assertEqual(cmp[2]["overlap_exact"],F(13,20))
        self.assertAlmostEqual(cmp[2]["adjusted_difference_pp"],-150/13)


if __name__ == "__main__":
    unittest.main()
