"""SYNTHETIC DATA. Offline checks of structural rules and schedule."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from synthetic import (frame, s, o, p, source, blob, page, fingerprint, IMP, TEST, OLD,
                       PATH, T, H, W, S)
sys.path.pop(0)

R=s.FRAME[0]


class Source(unittest.TestCase):
    def test_first_text_only(self):
        r=source()
        versioned=r | dict(versions=r["versions"]+[(T+5*H,None,None)],last_edited=T+5*H)
        with self.assertRaises(s.Gap):
            s.validate(versioned)
        versioned["text_proof"]="archived_original"
        with self.assertRaises(s.Gap):
            s.validate(versioned)
        versioned["evidence"]["original"]="1"*64
        self.assertEqual(s.validate(versioned).body,r["versions"][0][2])
        versioned["versions"][-1]=(T+5*H,"Late","solution")
        with self.assertRaises(s.Gap):
            s.validate(versioned)

    def test_title_only_and_nondated_default(self):
        r=source()
        r.update(versions=[(T,"Title","")],default_status="unknown")
        c=s.validate(r)
        self.assertEqual(c.history_flags,("unedited",False,"pr","unknown",2))
        self.assertEqual(len(p.displays(c)[1]),8)
        with self.assertRaises(s.Excluded):
            s.validate(r | dict(versions=[(T,"","Body")]))

    def test_contradictory_archived_original(self):
        r=source()
        r.update(versions=r["versions"]+[(T+6*H,None,None)],text_proof="archived_original")
        r["evidence"]["original"]="a"*64
        with self.assertRaises(s.Gap):
            s.validate(r)

    def test_unedited_priority_and_secondary_signals(self):
        r=source()
        r["evidence"]["original"]="a"*64
        with self.assertRaises(s.Gap):
            s.validate(r | dict(text_proof="archived_original"))
        case=s.validate(r)
        picked,_=p.displays(case)
        self.assertEqual(case.history_flags[0],"unedited")
        self.assertEqual(picked["secondary"]["masked_signals"],picked["secondary"]["signals"])

    def test_unique_closer(self):
        r=source()
        closing=[(T+3*H,"commit",R,r["merge_sha"])]
        self.assertEqual(s.validate(r | dict(events=closing)).pr,7)
        for events in ([],closing+[(T+4*H,"reopen",None,None)],
                       [(T+3*H,"pr",R,8)], [(s.END,"pr",R,7)], [(T+H,"pr",R,7)]):
            with self.assertRaises(s.Excluded):
                s.validate(r | dict(events=events))
        with self.assertRaises(s.Excluded):
            s.validate(r | dict(events=closing,integrations=r["integrations"]+[(9,r["merge_sha"])]))
        with self.assertRaises(s.Excluded):
            s.validate(r | dict(references=[(R,4),(R,8)]))

    def test_clock_must_predate_original_revision(self):
        r=source()
        for clocks in ((T,T+H,[]),(T+H,T,[]),(T+H,T+H,[T])):
            with self.assertRaises(s.Excluded):
                s.validate(r | dict(history={r["head"]:(*clocks,[PATH])}))
        with self.assertRaises(s.Gap):
            s.validate(r | dict(history={}))

    def test_isolation(self):
        r=source()
        self.assertEqual(s.validate(r | dict(parents=[r["target"]])).history_flags[-1],1)
        for path in ("requirements.txt","other.py","tests/conftest.py","setup.py"):
            r=source()
            for k in (r["head"],r["merge_sha"]):
                r["trees"][k][path]=blob("changed")
            with self.assertRaises(s.Excluded):
                s.validate(r)
        r=source()
        r["trees"][r["merge_sha"]][PATH]=blob("different")
        with self.assertRaises(s.Excluded):
            s.validate(r)

    def test_inventory(self):
        a=page(R,True,0)
        b=a | dict(items=[(8,T+2*H),(7,T+2*H)])
        c=b | dict(items=b["items"][::-1],proof=fingerprint("second pass"))
        with self.assertRaises(s.Gap):
            frame.reconcile(R,[b],[b])
        self.assertEqual(frame.reconcile(R,[b],[c])[0][1],8)
        for pages in ([],[a|dict(next="x")],[a,a],[a|dict(next="x"),a|dict(after="x")],
                      [a|dict(repo=s.FRAME[1])]):
            with self.assertRaises(s.Gap):
                frame.inventory(R,pages)
        with self.assertRaises(s.Gap):
            frame.reconcile(R,[a],[c])
        self.assertEqual(frame.inventory(R,[a | dict(items=[(1,s.END),(2,s.START)])]),((s.START,2),))

    def test_incomplete_frame(self):
        inv={r:() for r in s.FRAME}
        self.assertEqual(frame.lock(inv,{},[])[0],{})
        del inv[R]
        with self.assertRaises(s.Gap):
            frame.lock(inv,{},[])
        self.assertEqual(frame.lock(inv,{R:("coverage","a"*64)},[])[0],{})
        inv[R]=[(T+2*H,7)]
        with self.assertRaises(s.Gap):
            frame.lock(inv,{},[])
        d=frame.Disposition(R,7,"eligible","static","b"*64,s.validate(source()))
        self.assertIn(R,frame.lock(inv,{},[d])[0])
        for bad in ([d,d],[replace(d,pr=6)],[replace(d,reason="passed")]):
            with self.assertRaises(s.Gap):
                frame.lock(inv,{},bad)

    def test_mandatory_integration_census(self):
        inv={r:() for r in s.FRAME}
        for invalid in (None,{}):
            with self.assertRaises(s.Gap):
                frame.freeze(inv,{},[],[],integration_census=invalid)
        self.assertEqual(frame.freeze(inv,{},[],[],integration_census={r:{} for r in inv})[0],{})

    def test_exact_inventory_time(self):
        inv={r:() for r in s.FRAME}
        inv[R]=[(T+H,7)]
        d=frame.Disposition(R,7,"eligible","static","a"*64,s.validate(source()))
        with self.assertRaises(s.Gap):
            frame.lock(inv,{},[d])

    def test_verify_commit_against_all_prs(self):
        r=source()
        r["events"]=[(T+3*H,"commit",R,r["merge_sha"])]
        inv={repo:() for repo in s.FRAME}
        inv[R]=[(T+2*H,7),(T+H,9)]
        rows=[frame.Disposition(R,7,"eligible","static","a"*64,s.validate(r)),
              frame.Disposition(R,9,"excluded","test","e"*64)]
        census={repo:{} for repo in s.FRAME}
        for partial in ({7:r["merge_sha"]},{7:r["merge_sha"],9:r["merge_sha"]}):
            with self.assertRaises(s.Gap):
                frame.lock(inv,{},rows,integration_census=census|{R:partial})
        census[R]={7:r["merge_sha"],9:None}
        self.assertIn(R,frame.lock(inv,{},rows,integration_census=census)[0])

    def test_duplicate_families_and_rank(self):
        a=s.validate(source())
        b=replace(s.validate(source(1)),before=a.before,after=a.after)
        c=s.validate(source(2))
        link=((c.repo,c.pr),(b.repo,b.pr),"backport")
        winners,groups=p.select([c,b,a],[link],[])
        self.assertEqual(set(winners),{R})
        self.assertEqual(set(groups.values()),{(R,7)})
        d=replace(c,repo=R,issue=9,pr=10)
        self.assertEqual(p.select([d,a],[],[])[0][R],min((a,d),key=p.rank))


PARAM = ("import pytest\n"+IMP+
         "@pytest.mark.parametrize('x,y', [(0,1),(2,3)])\n"
         "def test_one(x,y):\n    assert step(x) == y\n")


class Oracles(unittest.TestCase):
    def setUp(self):
        self.a=s.validate(source())

    def choose(self,code,prior=b""):
        case=replace(self.a,merged_tests={TEST:code.encode()},base_tests={TEST:prior})
        return p.displays(case)[0]["primary"]

    def test_nested_eligibility_without_reranking(self):
        all_rows=[]
        for i in range(6):
            r=source(i)
            r["default_status"]="verified_default"
            if i==1:
                r["trees"][r["target"]][TEST]=blob(IMP+"def test_added():\n    assert step(0) == 1\n")
            if i==2:
                for key in (r["head"],r["merge_sha"]):
                    r["trees"][key][TEST]=blob(PARAM)
            if i==3:
                r.update(versions=[(T,"Title","")])
            if i==4:
                r["versions"].append((T+4*H,None,None))
                r.update(text_proof="archived_original",last_edited=T+4*H)
                r["evidence"]["original"]="a"*64
            if i==5:
                r["default_status"]="unknown"
            case=s.validate(r)
            all_rows.append(frame.Disposition(case.repo,7,"eligible","static",fingerprint(i),case))
        chosen,groups=p.select([r.case for r in all_rows],[],[])
        rows=frame.routes(all_rows,chosen)
        for i,row in enumerate(rows.values(),1):
            self.assertEqual(row,dict(candidates=i,repos=i,selected=i))
        tail=all_rows[1:]
        locked={r.repo:r.case for r in tail}
        flow=frame.routes(tail,locked)
        self.assertEqual((flow["strict_core"]["repos"],flow["all_branches"]["repos"]),(0,5))
        self.assertTrue(all(not any(v.values()) for v in frame.routes([],{}).values()))
        bad=replace(tail[0],case=replace(tail[0].case,merged_tests={}))
        with self.assertRaises(s.Gap):
            frame.routes([bad],{bad.repo:bad.case})

    def test_three_paths(self):
        base=IMP+"def test_one():\n    assert step(0) == 1\n"
        self.assertEqual(self.choose(base)["stratum"],"new")
        revised=self.choose(base.replace("== 1","== 2"),base.encode())
        self.assertEqual(revised["stratum"],"revised")
        param=self.choose(PARAM,base.encode())
        self.assertEqual((param["stratum"],param["row"]),("parameter",1))
        self.assertTrue(s.oid(param["row_sha256"],64))
        plain=self.choose(PARAM+"\ndef test_later():\n    assert step(9) == 10\n")
        self.assertEqual(plain["name"],"test_later")

    def test_copies_and_unsafe_shapes(self):
        base=IMP+"def test_a():\n    assert step(0) == 1\n"
        for code in (base,base.replace("test_a","test_b"),
                     "from fiction.example import step as f\ndef test_x():\n    r=f(0)\n    assert r==1\n",
                     PARAM.replace("[(0,1),(2,3)]","[(0,1)]"),PARAM.replace("0,1","g(),1"),
                     PARAM.replace("x,y):","x,y,z):"),PARAM.replace("import pytest",""),
                     PARAM.replace("pytest.mark.parametrize","pytest.mark.skip"),
                     PARAM.replace("assert step","assert False\n    assert step")):
            with self.assertRaises(o.Ineligible):
                self.choose(code,base.encode())

    def test_no_fallthrough_on_leak(self):
        body="assert step(0) == 1"
        second=IMP+"def test_z():\n    assert step(1) == 2\n"
        with self.assertRaises(o.Ineligible):
            p.displays(replace(self.a,body=body,merged_tests=self.a.merged_tests |
                               {"tests/z_test.py":second.encode()}))
        for body in ("PR #42","fixed in commit 12fedabc","https://example.org/pull/1",
                     "see #4","@@ -1 +2", "example.py","return value + 1","correct implementation: x",
                     "<|end|>","\u202eX","test_added","answer B",self.a.merge_sha[:7]):
            with self.subTest(body=body), self.assertRaises(o.Ineligible):
                p.displays(replace(self.a,body=body))

    def test_matched_content_and_round_trip(self):
        a=replace(self.a,title="x @person",body="problem https://example.org",before=(
            b"# "+b"x"*40000+b"\n"+self.a.before.replace(b" + ",b"+")))
        chosen,msgs=p.displays(a)
        self.assertEqual(chosen["secondary"]["path"],OLD)
        self.assertEqual(len(set(msgs.values())),8)
        for bits in p.LAYOUTS:
            left,right=(json.loads(msgs[arm,bits].removeprefix(p.PROMPT)) for arm in p.ARMS)
            self.assertIsNone(left.pop("issue"))
            self.assertEqual(right.pop("issue"),dict(title="x [ref]",body="problem [ref]"))
            self.assertEqual(left,right)
            self.assertLess(len(msgs[W,bits]),1000)
            for obj,(label,file) in zip(left["candidates"],p.positions(bits)):
                self.assertNotIn("test_",obj["source"])
                self.assertIn("value + "+str(int(file=="merged")),obj["source"])
                self.assertEqual(obj["label"],label)

    def test_no_compatibility_form_leak(self):
        for field in ("see ＠person", "link ｈｔｔｐｓ://example.org", "return value+1"):
            with self.assertRaises(o.Ineligible):
                p.displays(replace(self.a,body=field))

    def test_inlined_leak_and_encoding(self):
        code=b"from fiction.example import step as f\ndef test_other():\n    z = f(1)\n    assert z == 2\n"
        for text in ("assert f(1) == 2","assert step(1)==2"):
            with self.assertRaises(o.Ineligible):
                p.displays(replace(self.a,merged_tests={TEST:code},body=text))
        with self.assertRaises(o.Ineligible):
            p.displays(replace(self.a,before=b"# coding: latin-1\n"+self.a.before))

    def test_parameters_are_bound(self):
        pin=self.choose(PARAM)
        runs=[]
        for f in o.ORDER:
            proof={k:pin[k] for k in o.PINNED}
            proof.update(implementation_sha256=pin[f+"_sha256"],phase="call",hits=1,
                         origin="completed",verified=True,observation_sha256="a"*64)
            runs.append((f,"pass",proof))
        self.assertEqual(o.reduce_test(pin,runs)["outcomes"],(0,0))
        runs[0][2]["row"]=1
        self.assertEqual(o.reduce_test(pin,runs)["outcomes"],(None,0))

    def test_test_file_must_be_unchanged(self):
        a=self.a
        self.assertIsNotNone(p.displays(a)[0]["secondary"])
        b=replace(a,merged_tests=a.merged_tests|{OLD:a.merged_tests[OLD]+b"# comment\n"})
        self.assertIsNone(p.displays(b)[0]["secondary"])


class Order(unittest.TestCase):
    def test_balanced_for_every_n(self):
        for n in range(31):
            codes={s.FRAME[i]:(fingerprint(i)[:32],True) for i in range(n)}
            calls,tests=frame.schedule(codes)
            self.assertEqual(len(tests),8*n)
            first={code:[] for code,_ in codes.values()}
            for x,y in zip(calls[::2],calls[1::2],strict=True):
                c,a,b=x.split(".")
                self.assertEqual(y,c+"."+(W if a==S else S)+"."+b)
                if a==S:
                    first[c].append(b)
            diagonal=0
            for layout in first.values():
                self.assertIn(sorted(layout),[["00","11"],["01","10"]])
                diagonal+=int("00" in layout)
            self.assertLessEqual(abs(n-2*diagonal),1)
        self.assertEqual(len(calls),240)

    def test_commitment(self):
        a=frame.commitment("a"*32,b"x"*32,b"input")
        self.assertNotEqual(a,frame.commitment("a"*32,b"y"*32,b"input"))
        with self.assertRaises(s.Gap):
            frame.commitment("a"*32,b"x",b"input")


if __name__=="__main__":
    unittest.main()
