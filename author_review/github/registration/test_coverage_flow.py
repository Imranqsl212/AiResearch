"""Artificial page boundaries and incomplete sources. No saved task data."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import coverage_flow as c
import protocol as p
import design
import duplicates

A = datetime(2027,2,28,12,tzinfo=timezone.utc)
START, END = p.frame(A)
D = timedelta(seconds=1)
AT = datetime(2027,9,1,tzinfo=timezone.utc)
P = c.Page(1,None,"b",AT,"a"*64,((9,END),(8,END-D),(7,START)))
Q = c.Page(1,"b","c",AT,"b"*64,((6,START),(5,START-D)))
R = c.Page(1,"c","d",AT,"c"*64,((4,START-D),(3,START-2*D)))


class Pages(unittest.TestCase):
    def test_boundaries_across_pages_and_exhaustion(self):
        keys=((1,8),(1,7),(1,6))
        self.assertEqual(c.listing(A,1,[P,Q,R],verified=True), keys)
        self.assertEqual(c.listing(A,1,[P,replace(Q,following=None)],verified=True), keys)
        self.assertEqual(c.listing(A,1,[replace(P,rows=(),following=None)],verified=True), ())
        self.assertIsNone(c.listing(A,1,[P,Q],verified=True))
        self.assertIsNone(c.listing(A,1,[P,Q,R],verified=False))
        self.assertIsNone(c.listing(A,1,[],verified=True))

    def test_listing_cannot_establish_coverage_on_bad_receipts(self):
        for pages in ([P,R], [P,Q,R,P], [Q], [P,replace(Q,following="b")],
                      [P,replace(Q,rows=((7,START),))],[P,replace(Q,rows=((6,END),))],
                      [replace(P,repo=True)], [replace(P,rows=())],
                      [replace(P,sha256="short")], [replace(P,retrieved=AT-D)],
                      [replace(P,retrieved=AT+timedelta(days=30))]):
            with self.assertRaises(ValueError):
                c.listing(A,1,pages,verified=True)

    def test_unknown_repository_is_not_an_empty_result(self):
        ids = range(1,31)
        listings = {i: () for i in ids} | {1: ((1,9),(1,8)), 2: None, 4: ((4,7),)}
        dispositions = {i:{} for i in ids} | {1: {(1,9):"pass",(1,8):"gap"},2:None,4:{(4,7):"pass"}}
        out = c.frame_flow(ids,listings,dispositions,global_stop=False)
        self.assertEqual(out["unavailable"],[1,2])
        self.assertEqual(out["structural"],((4,7),))
        del dispositions[30]
        with self.assertRaises(ValueError):
            c.frame_flow(ids,listings,dispositions,global_stop=False)
        out = c.frame_flow(ids,listings,dispositions,global_stop=True)
        self.assertTrue(out["feasibility_only"])
        self.assertIsNone(out["structural"])
        for bad in ({30:{}, 1:{(1,9):"pass"}},{30:{},2:{}},{30:{},4:{(4,7):"order"}}):
            with self.assertRaises(ValueError):
                c.frame_flow(ids,listings,dispositions|bad,global_stop=False)

    def test_source_flow_to_rank_excludes_copies_before_review(self):
        ids = range(1,31)
        listings = {i: () for i in ids}
        decisions = {i: {} for i in ids}
        entries = {}
        for i in (1,2,3):
            page = replace(P,repo=i,rows=((8,START+D),),following=None)
            listings[i] = c.listing(A,i,[page],verified=True)
            decisions[i] = {(i,8): "pass"}
            entries[str(i)] = duplicates.Entry(i,8,5,START+i*D,f"{i:040x}",
                (f"{i+10:040x}",),b"old",b"new" if i < 3 else b"other")
        flow = c.frame_flow(ids,listings,decisions,global_stop=False)
        self.assertEqual(flow["structural"],((1,8),(2,8),(3,8)))
        mapping = duplicates.group(entries,[])
        self.assertEqual(mapping, {"1":"1","2":"1","3":"3"})
        ranks = design.selection((e.repo,e.issue,e.merge_sha)
            for uid,e in entries.items() if mapping[uid] == uid)
        self.assertEqual([r[0] for r in ranks], [1,3])
        issued = [r[-1] for r in ranks]
        _, selected, state = p.screen(flow["complete"],ranks,{},issued=issued)
        self.assertFalse(selected)
        self.assertEqual(state[2], "no_ranked_input")
        self.assertEqual(state[1], "unresolved")
        self.assertEqual(state[3], "unresolved")


if __name__ == "__main__":
    unittest.main()
