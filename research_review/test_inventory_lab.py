"""Entirely synthetic checks of the pre-projection controls. No case input or live API."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inventory_lab as a


def revise(reply,change):
    data=json.loads(reply.body)
    change(data["data"]["repository"]["pullRequests"])
    return replace(reply,body=a.wire(data))


def empty():
    return {i:[(None,a.fake(i))] for i in a.SLOTS}


class Inventory(unittest.TestCase):
    def setUp(self):
        self.one,self.two=a.example()
        self.full=list(a.rounds(self.one,self.two))

    def failed_first(self,reply):
        initial=self.one|{1:[(None,reply)]}
        later={k:v for k,v in self.two.items() if k!=1}
        actual=a.replay(a.rounds(initial,later))
        self.assertEqual((actual["status"],actual["suspended_slots"],actual["complete_slots"],
                          actual["attempts"]),(a.UNRESOLVED,1,29,61),actual)
        return actual

    def test_all_examples_leave_eligibility_unknown(self):
        outputs=list(a.examples())
        self.assertEqual([r["status"] for r in outputs],
                         [a.COMPLETE,a.UNRESOLVED,a.UNRESOLVED,a.GLOB,a.GLOB])
        self.assertEqual([r["attempts"] for r in outputs],[62,62,61,2,61])
        self.assertEqual([r["inventory_total"] for r in outputs],[2,None,None,None,None])
        self.assertEqual([r["rows_in_complete_slots"] for r in outputs],[2,2,2,0,0])
        self.assertTrue(all(r["domain"]==a.TAG and r["eligibility"] is r["estimate"] is None
                            for r in outputs))
        self.assertEqual(len(set(x["head"] for x in outputs)),5)

    def test_ties_half_open_window_and_no_content_tail(self):
        self.assertEqual(a.replay(self.full)["inventory_total"],2)
        e=a.replay(a.rounds(empty(),empty()))
        self.assertEqual((e["status"],e["inventory_total"],e["attempts"]),(a.COMPLETE,0,60))
        self.assertIsNone(e["eligibility"])
        # No rows in 29 intact slots and a gap in the last slot is not a complete zero.
        initial=empty()|{29:[(None,a.Reply(b""))]}
        rest={k:v for k,v in empty().items() if k!=29}
        gap=a.replay(a.rounds(initial,rest))
        self.assertEqual((gap["status"],gap["rows_in_complete_slots"],gap["inventory_total"]),
                         (a.UNRESOLVED,0,None))

    def test_end_cursor_does_not_imply_more(self):
        event=self.full[30]
        self.assertEqual(event.after,"fake end:0:8")
        n,rows,cursor,more=a.connection(0,event.reply)
        self.assertEqual((n,len(rows),cursor,more),(4,2,"fake end:0:6",False))
        v=a.Pass(0)
        self.assertFalse(v.record(a.Event(1,1,1,0,None,0,1,a.fake(0,[(5,a.AT)])),"a"*64))
        self.assertIsNone(v.pages[0]["next"])

    def test_all_page_partitions_around_boundary_ties(self):
        # Seven nodes and six optional page breaks. Stop once an entire page predates the window.
        # Changing tie order and chunk size cannot change the three in-window rows.
        def partition(rows,bits):
            state=a.Pass(0)
            cursor=None
            first=0
            for end,cut in enumerate((*bits,True),1):
                if not cut:
                    continue
                body=a.fake(0,rows[first:end],end<len(rows),total=len(rows))
                e=a.Event(end,1,end,0,cursor,end,end,body)
                if not state.record(e,a.digest(a.wire([rows,bits,end]))):
                    break
                cursor=state.after
                first=end
            self.assertEqual(set(state.scoped()),{3,4,5})
            return state
        ordered=[(7,a.AFTER),(6,a.AFTER),(5,a.AT),(4,a.AT),(3,a.AT),(2,a.BEFORE),(1,a.BEFORE)]
        reversed_ties=[ordered[k] for k in (1,0,4,3,2,6,5)]
        pages=[[partition(items,bits) for bits in product((False,True),repeat=6)]
               for items in (ordered,reversed_ties)]
        self.assertEqual(sum(a.pair(left,right)==3 for left,right in product(*pages)),4096)

    def test_old_page_stops_even_with_more_pages(self):
        p=empty()
        p[0]=[(None,a.fake(0,[(9,a.BEFORE)],True,total=101))]
        out=a.replay(a.rounds(p,p))
        self.assertEqual((out["status"],out["attempts"],out["inventory_total"]),(a.COMPLETE,60,0))
        self.assertTrue(a.Pass(0).record(a.Event(1,1,1,0,None,0,1,a.fake(0,[(9,a.AT)],True)),
                                         "a"*64))

    def test_outside_window_changes_at_second_pass(self):
        p=empty()|{0:[(None,a.fake(0,[(8,a.AT)]))]}
        q=empty()|{0:[(None,a.fake(0,[(9,a.AFTER),(8,a.AT)]))]}
        self.assertEqual(a.replay(a.rounds(p,q))["inventory_total"],1)
        q[0]=[(None,a.fake(0,[(9,a.AFTER),(8,a.BEFORE)]))]
        out=a.replay(a.rounds(p,q))
        self.assertEqual(out["status"],a.UNRESOLVED)

    def test_same_number_and_timestamp_are_insufficient(self):
        x=a.fake(0,[(5,a.AT)])
        y=revise(x,lambda r:r["nodes"][0].update(id="fake:changed"))
        p,q=empty(),empty()
        p[0],q[0]=[(None,x)],[(None,y)]
        aa,bb=a.Pass(0),a.Pass(0)
        for i,(obj,message) in enumerate(((aa,x),(bb,y)),1):
            obj.record(a.Event(i,i,1,0,None,i,i,message),str(i)*64)
        # The reduced page is intentionally unable to check the omitted identity.
        self.assertEqual(len(a.frame.reconcile(a.frame.FRAME[0],aa.pages,bb.pages)),1)
        with self.assertRaisesRegex(a.Gap,"identity drift"):
            a.pair(aa,bb)
        self.assertEqual(a.replay(a.rounds(p,q))["suspended_slots"],1)

    def test_partial_and_malformed_data(self):
        clean=a.fake(1)
        for body in (b'{"data":{},"data":{}}',b'{"data":{"repository":null}}',
                     b'\xff',b'{"data":NaN}',b'[{}]',b'{"data":1e400}',b'',
                     a.wire(json.loads(clean.body)|dict(errors=[dict(type="LOCAL")]))):
            self.failed_first(a.Reply(body))
        self.failed_first(a.fake(2))
        self.failed_first(replace(clean,status=502))
        self.failed_first(replace(clean,status=302))

    def test_count_identity_and_time_failures(self):
        rows=[(7,a.AT),(6,a.BEFORE)]
        trial=a.fake(1,rows)
        for f in (lambda r:r.update(nodes=[None]),lambda r:r.update(totalCount=2.0),
                  lambda r:r.update(totalCount=1),lambda r:r.update(totalCount=3),
                  lambda r:r["pageInfo"].update(hasNextPage=0),
                  lambda r:r["pageInfo"].update(endCursor=None),
                  lambda r:r["nodes"][1].update(id=r["nodes"][0]["id"]),
                  lambda r:r["nodes"][0].update(number=True),
                  lambda r:r["nodes"][0].update(createdAt="2026-01-01"),
                  lambda r:r["nodes"][0].update(createdAt="2026-02-29T00:00:00Z")):
            self.failed_first(revise(trial,f))
        for trial in (a.fake(1,rows[::-1]),a.fake(1,rows*2),
                      a.fake(1,[(i+1,a.AT) for i in range(101)]),
                      a.fake(1,total=1),a.fake(1,more=True,total=10)):
            self.failed_first(trial)
        self.assertEqual(len(a.connection(1,a.fake(1,[(i+1,a.AT) for i in range(100)]))[1]),100)

    def test_across_pages(self):
        for bad in (a.fake(0,[(7,a.AT),(6,a.BEFORE)],cursor="fake end:0:8",total=4),
                    a.fake(0,[(7,a.AT),(6,a.BEFORE)],total=5),
                    a.fake(0,[(8,a.AT),(7,a.BEFORE)],total=4),
                    a.fake(0,[(7,a.AFTER),(6,a.BEFORE)],total=4)):
            first=self.one|{0:[self.one[0][0],("fake end:0:8",bad)]}
            result=a.replay(a.rounds(first,{k:v for k,v in self.two.items() if k!=0}))
            self.assertEqual((result["status"],result["suspended_slots"],result["attempts"]),
                             (a.UNRESOLVED,1,60))

    def test_hard_stops_precede_partial_data(self):
        base=self.full[0].reply
        for reply in (replace(base,status=429),replace(base,status=403),replace(base,status=401),
                      replace(base,remaining=0),replace(base,retry_after=True),
                      replace(base,shared_failure=True),replace(base,domain="other"),
                      replace(base,remaining=False),replace(base,remaining=float("nan")),
                      replace(base,remaining=-1),replace(base,status=True),
                      a.Reply(a.wire(json.loads(base.body)|dict(errors=[dict(type="RATE_LIMITED")]))),
                      a.Reply(a.wire({"errors":[{"type":"LOCAL"},{"type":"SHARED"}]}))):
            out=a.replay([replace(self.full[0],reply=reply),*self.full[1:]])
            self.assertEqual(out["status"],a.GLOB)
            self.assertLessEqual(out["attempts"],1)
            self.assertIsNone(out["inventory_total"])

    def test_each_interruption_retains_its_prefix(self):
        for cut in range(len(self.full)):
            out=a.replay(self.full[:cut])
            self.assertEqual((out["attempts"],out["status"],out["inventory_total"]),
                             (cut,a.GLOB,None))
            self.assertEqual(out["pending_slots"]+out["complete_slots"],30)

    def test_one_pass_cannot_substitute_for_two(self):
        events=self.full
        for i in range(1,len(events)):
            wrong=events.copy()
            wrong[i-1],wrong[i]=wrong[i],wrong[i-1]
            swapped=[replace(e,serial=j,start=2*j-1,end=2*j) for j,e in enumerate(wrong,1)]
            self.assertEqual(a.replay(swapped)["status"],a.GLOB)
        self.assertEqual(a.replay(events+[events[0]])["status"],a.GLOB)

    def test_integrity_commitment_and_charge(self):
        normal=a.replay(self.full)
        self.assertEqual(a.replay(self.full,expected=normal["head"]),normal)
        # Equal content still costs storage in this deliberately non-sharing fixture.
        a_pass=a.replay(self.full[:31])
        self.assertGreater(normal["charged_fixture_bytes"],a_pass["charged_fixture_bytes"])
        altered=[replace(self.full[0],reply=replace(self.full[0].reply,body=self.full[0].reply.body+b" "))]
        self.assertEqual(a.replay(altered+self.full[1:])["status"],a.COMPLETE)
        out=a.replay(altered+self.full[1:],expected=normal["head"])
        self.assertEqual(out["reason"],"receipt mismatch")
        self.assertIsNone(out["inventory_total"])

    def test_each_cap_is_independently_binding(self):
        normal=a.replay(self.full)
        m=normal["charged_fixture_bytes"]
        k=normal["attempts"]
        for limits in ((k,a.LIMITS[1],500),(k+1,m,500),(k+1,m+1,2*k)):
            out=a.replay(self.full,limits=limits)
            self.assertEqual((out["attempts"],out["status"],out["inventory_total"]),(k,a.GLOB,None))
        self.assertEqual(a.replay(self.full,limits=(k+1,m+1,2*k+1))["status"],a.COMPLETE)
        for limits in ((True,1,1),(20_001,1,1),(1,10*1024**3+1,1),(1,1,14*86400+1)):
            with self.assertRaises(a.Stop):
                a.replay([],limits=limits)

    def test_clock_and_payload_reuse(self):
        for key,bad in (("serial",True),("slot",False),("round",0),("after","fake end:1:0"),
                        ("start",-1),("end",0),("start",14*86400)):
            out=a.replay([replace(self.full[0],**{key:bad}),*self.full[1:]])
            self.assertEqual((out["status"],out["attempts"]),(a.GLOB,0))
        altered=self.full.copy()
        altered[2]=replace(altered[2],start=2)
        self.assertEqual(a.replay(altered)["status"],a.GLOB)
        first=empty()
        out=a.replay(a.rounds(first,first))
        self.assertEqual(out["status"],a.COMPLETE)
        self.assertEqual(out["attempts"],60)


if __name__=="__main__":
    unittest.main()
