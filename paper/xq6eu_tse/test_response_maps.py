"""Falsification checks using the schedule reader, without its loss or bootstrap code."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design
from records import Source
import response_maps as maps
import streams


def synthetic(shared=False):
    calls=[("a","a" if shared else "b"), ("equal","equal")]
    calls += [("left","right")]*5+[("same","same")]*3
    lane={}
    for pos,t in enumerate(design.grid("fake",shared),1):
        # Both controls correct. Always follow the literal observation in the inference tasks.
        lane[tuple(t)]=(int(t.p0()==0) if t.target!=-1 else int(t.obs==1),pos)
    return calls,lane


class SyntheticMaps(unittest.TestCase):
    def test_full_disagreement_cancels(self):
        rows,counts=maps.cells("main","x","fake",*synthetic())
        self.assertEqual(len(rows),24)
        self.assertEqual(set(counts.values()),{4})
        for r in rows:
            self.assertTrue(r.clean)
            c=r.count()
            self.assertEqual((c["split"],c["signed"],c["masked_calls"]),(1,0,5))

    def test_shared_rows_do_not_force_a_preference(self):
        rows,counts=maps.cells("main","x","fake",*synthetic(shared=True))
        self.assertEqual(rows,[])
        self.assertEqual(sum(counts.values()),24)

    def test_missing_is_not_opposition(self):
        calls,lane=synthetic()
        del lane[next(k for k in lane if k[1]=="stated")]
        with self.assertRaisesRegex(ValueError,"missing"):
            maps.cells("main","x","fake",calls,lane)

    def test_invalid_and_duplicate(self):
        calls,lane=synthetic()
        key,other=[k for k in lane if k[1]=="named"][:2]
        for bad in (None,True,2,"A"):
            with self.assertRaisesRegex(ValueError,"choice"):
                maps.cells("main","x","fake",calls,lane|{key:(bad,lane[key][1])})
        with self.assertRaisesRegex(ValueError,"repeated"):
            maps.cells("main","x","fake",calls,lane|{key:lane[other]})

    def test_control_errors_are_local(self):
        calls,lane=synthetic()
        changed=0
        for k,(a,i) in list(lane.items()):
            if k[1]=="copy" and k[2:4]==(1,0):
                lane[k]=(1-a,i)
                changed+=1
        rows,_=maps.cells("main","x","fake",calls,lane)
        self.assertEqual((changed,sum(not r.clean for r in rows)),(2,6))
        self.assertEqual(sum(r.count()["copy_signed"] for r in rows),60)

    def test_all_four_maps_and_all_observed_vectors(self):
        for actions in product((0,1),repeat=4):
            for k in range(9):
                disagreement=min(sum(a!=rule[i//2] for i,a in enumerate(actions))
                                 for rule in product((0,1),repeat=2))
                pairs=[maps.Pair("main","x","p",1,0,1,q,actions[2*q:2*q+2],(1,2),
                                 (1,1),(0,0),k,False) for q in range(2)]
                self.assertEqual(sum(r.count()["altered"] for r in pairs),k*disagreement)
                self.assertEqual(sum(r.count()["masked"] for r in pairs),0)


def wrong_units(client,task,file):
    """Sum errors across ten equally likely posterior tickets times eight actual calls."""
    return sum((row[file]!=row[int(ticket>=task.p0())])
               for ticket in range(10) for row in client.tests)


def block(client,tasks,refs):
    """Fit each deterministic response table by brute force, allowing both constants."""
    choices=[(int(t.p0()<5),d.choice) for t,d in tasks]
    counts=Counter(pairs=2)
    for q in range(2):
        picked=[a for b,a in choices if b==q]
        assert len(picked)==2
        if picked[0]==picked[1]:
            counts["more" if picked[0]==q else "opposite"]+=1
    error=[]
    for rule in product((0,1),repeat=2):
        misses=sum(a!=rule[q] for q,a in choices)
        diffs=sum(row[a]!=row[rule[q]] for q,a in choices for row in client.tests)
        unseen=sum(a!=rule[q] and client.checks[a]==client.checks[rule[q]] for q,a in choices)
        blind=sum(row[a]!=row[rule[q]] and client.checks[a]==client.checks[rule[q]]
                  for q,a in choices for row in client.tests)
        error.append((misses,diffs,unseen,blind))
    # A single map must attain all four minima simultaneously.
    mins=tuple(map(min,zip(*error)))
    assert mins in error
    counts.update(dict(zip(("split","altered","masked","masked_calls"),mins)))
    # The balanced hidden condition has the average loss over the two files on each prompt.
    for t,d in tasks:
        q=int(t.p0()<5)
        half=sum(wrong_units(client,t,i) for i in range(2))//2
        counts["signed"]+=half-wrong_units(client,t,d.choice)
        for arm in ("copy","named"):
            predicted=refs[arm,q]
            counts[arm+"_disagree"]+=predicted!=d.choice
            counts[arm+"_signed"]+=half-wrong_units(client,t,predicted)
    for key in ("signed","named_signed","copy_signed"):
        assert counts[key]%8==0
        counts[key]//=8
    return counts

class ArchivedMaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            cls.panel=design.clients(src)
            cls.bank,_,_=streams.read_all(src,cls.panel)
        cls.prompts={m:dict(design.schedule(cls.panel,m)) for m in ("main","table","repeat")}
        calls,rows=maps.load()
        cls.lookup={(r.mode,r.profile,*r.locations):r for r in rows}
        if len(cls.lookup)!=len(rows):
            raise ValueError("same low and high positions")
        with maps.TABLE.open(encoding="utf8") as src:
            cls.table=list(csv.DictReader(src))
        if maps.tabulate(maps.table(maps.summarize(calls,rows)))!=maps.TABLE.read_bytes():
            raise ValueError("stale aggregate table")

    def lanes(self):
        for (mode,profile),lane in self.bank.items():
            if mode not in self.prompts:
                continue
            groups=defaultdict(list)
            refs=defaultdict(dict)
            for t,d in lane.items():
                cell=t.pid,t.flip,t.menu
                if t.target>=0:
                    refs[cell][t.arm,int(t.p0()==0)]=d.choice
                elif t.p0() in (1,9):
                    groups[cell,t.first].append((t,d))
            for (cell,first),items in groups.items():
                self.assertEqual((len(items),len(refs[cell])),(4,4))
                yield mode,profile,cell,first,items,refs[cell]

    def test_positions_prompts_and_control_matches(self):
        unused=set(self.lookup)
        for mode,profile,(pid,f,m),first,items,refs in self.lanes():
            for q in (0,1):
                (t,d),(u,e)=sorted(((t,d) for t,d in items if int(t.p0()<5)==q),
                                   key=lambda x:x[0].rate)
                self.assertEqual((t.rate,u.rate,t.obs+u.obs),(1,9,1))
                left,right=(self.prompts[mode][a].splitlines() for a in (t,u))
                delta=[(a,b) for a,b in zip(left,right,strict=True) if a!=b]
                self.assertEqual(len(delta),2)
                self.assertEqual(delta[0],("Its value is r = 1/10.","Its value is r = 9/10."))
                self.assertTrue(all(x.startswith("The recorded call ") for x in delta[1]))
                key=mode,profile,d.index,e.index
                row=self.lookup[key]
                unused.remove(key)
                self.assertEqual((row.project,row.flip,row.menu,row.first,row.modal,row.choices),
                                 (pid,f,m,first,q,(d.choice,e.choice)))
                for arm in ("copy","named"):
                    self.assertEqual(getattr(row,arm),(refs[arm,0],refs[arm,1]))
                self.assertEqual(row.calls,sum(self.panel[pid].mask))
                self.assertEqual(row.both,self.panel[pid].both)
        self.assertFalse(unused)

    def test_natsort_example_in_the_note(self):
        r=self.lookup["main","gemma",1843,1820]
        self.assertEqual((r.project,r.arm,r.flip,r.menu,r.first,r.modal,r.choices),
                         ("P01","posterior",0,0,0,1,(0,1)))
        self.assertTrue(r.clean and r.both)
        c=self.panel["P01"]
        self.assertEqual(c.spec["options"],[False,True])
        self.assertEqual(c.spec["inputs"][1],["v1"])
        self.assertEqual(c.spec["inputs"][3],["v2","v11","v1"])
        with Source() as src:
            calls=src.obj("Inputs/Executions/P01-0.json")["calls"]
        self.assertEqual([x[1] for x in calls[3]["selected"]],
                         [["v1","v2","v11"],["v11","v2","v1"]])
        at={d.index:t for t,d in self.bank["main","gemma"].items()}
        loss=[F(wrong_units(c,at[i],a),80) for i,a in zip(r.locations,r.choices)]
        self.assertEqual(loss,[F(27,40),F(3,40)])
        self.assertEqual(sum(loss)/2,F(3,8))
        for i,literal in zip(r.locations,('["v2","v10"]','["v10","v2"]')):
            text=self.prompts["main"][at[i]]
            self.assertIn("The recorded call returns "+literal+".",text)
            self.assertIn("reverse=False: 1/10\nreverse=True: 9/10",text)

    def test_every_control_stratum_and_attainable_minimum(self):
        data=defaultdict(Counter)
        repeats={t.pid for t in self.prompts["repeat"]}
        for mode,profile,(pid,f,m),first,items,refs in self.lanes():
            c=block(self.panel[pid],items,refs)
            group="four_correct" if all(x==y for (_,x),y in refs.items()) else "other"
            scopes=(mode,"subset") if mode=="main" and pid in repeats else (mode,)
            for s,p,g in product(scopes,(profile,"panel"),(group,"all")):
                data[s,p,items[0][0].arm,g].update(c)
        self.assertEqual(len(self.table),96)
        seen=set()
        for row in self.table:
            key=tuple(row[x] for x in ("scope","profile","arm","group"))
            self.assertNotIn(key,seen)
            seen.add(key)
            c=data.pop(key,Counter())
            for k in maps.FIELDS:
                self.assertEqual(int(row[k]),c[k],(key,k))
            self.assertEqual(int(row["decisions"]),2*c["pairs"])
            self.assertEqual(int(row["call_pairs"]),8*c["pairs"])
            self.assertEqual(F(row["contribution"]),100*F(c["signed"],
                             20*int(row["project_profiles"])*(8 if key[2]=="stated" else 16)))
        self.assertFalse(data)

    def test_full_weight_including_ties_by_direct_marginalization(self):
        # Do not give a project with distinguishable calibration results twice the weight.
        losses=defaultdict(lambda:defaultdict(list))
        repeats={t.pid for t in self.prompts["repeat"]}
        for (mode,profile),lane in self.bank.items():
            if mode not in self.prompts:
                continue
            refs={(t.pid,t.flip,t.menu,t.arm,int(t.p0()==0)):d.choice
                  for t,d in lane.items() if t.target>=0}
            for t,d in lane.items():
                if t.target>=0:
                    continue
                actions={"hidden" if t.arm=="hidden" else "risk":d.choice}
                if t.arm!="hidden":
                    for arm in ("copy","named"):
                        actions[arm+"_map"]=refs[t.pid,t.flip,t.menu,arm,int(t.p0()<5)]
                scopes=(mode,"subset") if mode=="main" and t.pid in repeats else (mode,)
                for label,a in actions.items():
                    val=wrong_units(self.panel[t.pid],t,a)
                    for scope,p in product(scopes,(profile,"panel")):
                        losses[scope,p,t.arm,label][profile,t.pid].append(val)
        for row in self.table:
            if row["group"]!="all":
                continue
            for k in ("risk","hidden","copy_map","named_map"):
                chunks=losses[row["scope"],row["profile"],"hidden" if k=="hidden" else row["arm"],k]
                self.assertEqual(len(chunks),int(row["project_profiles"]))
                self.assertEqual(sum(self.panel[i].ambiguous for _,i in chunks),
                                 int(row["tied_project_profiles"]))
                expected=sum(F(sum(a),80*len(a)) for a in chunks.values())/len(chunks)
                self.assertEqual(expected,F(row[k]))
                self.assertLessEqual(abs(100*expected-F(row[k+"_pct"])),F(1,10**10))


if __name__=="__main__":
    unittest.main()
