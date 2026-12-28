"""Second scoring path over S8 and the two published argument tables, offline only."""
from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import permutations, product
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import xq6eu_probes as p
sys.path.insert(0,str(p.PAPER))
from check_display import evidence as reread


def counters(pid, outputs, lane):
    """Simulate every elementary draw exactly, with doubled positions for simpler arms."""
    counts = Counter()
    settings = [0,1]
    for truth,rate,u,flip,order,side in product(settings,(1,9),range(10),settings,settings,settings):
        signal = truth if u < rate else 1-truth
        observation = outputs[0][signal]
        shared = outputs[0][0] == outputs[0][1]
        obs = 2 if shared else signal
        for name in ("hidden","stated","posterior","modal"):
            if name == "modal":
                a = 0 if shared else (obs if rate == 9 else 1-obs)
            else:
                a = lane[pid,name,flip,order,obs,-1 if name=="hidden" else rate,
                         side if name=="posterior" else -1,-1][0]
            if outputs[1][a] == outputs[1][truth]:
                counts[name,"pass"] += 1
                counts[name,"wrong"] += a != truth
                changed = sum(x[a] != x[truth] for x in outputs[2:])
                counts[name,"false"] += changed > 0
                counts[name,"mismatch"] += changed
    return counts


class IndependentlyReplayed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog,cls.starts = p.archive()
        cls.confirmed = {}
        for suffix in ("upstream_items","cap_items"):
            with (p.PAPER/"results"/(suffix+".csv")).open() as file:
                for r in csv.DictReader(file):
                    key = r["project"],r["input_sha256"]
                    if key in cls.confirmed or r["measured"]!="1":
                        raise ValueError("collision or unresolved probe")
                    cls.confirmed[key] = r
        outputs,lanes = reread()
        cls.counts = {(pid,m):counters(pid,data,lanes["main",m])
                      for pid,data in outputs.items() for m in ("gemma","olmo","rnj")}

    def test_every_physical_choice_by_elementary_worlds(self):
        self.assertEqual(len(self.starts),360)
        for (pid,m,a),s in self.starts.items():
            v = self.counts[pid,m]
            self.assertEqual(s.pass_mass*320,v[a,"pass"])
            self.assertEqual(s.wrong_pass*320,v[a,"wrong"])
            self.assertEqual(s.wrong_pass*(s.distance > 0)*320,v[a,"false"])
            self.assertEqual(s.wrong_pass*s.distance*2560,v[a,"mismatch"])

    def test_distinct_input_coverage_and_direction(self):
        self.assertEqual(len(self.confirmed),195)
        for scope,(groups,counts) in self.catalog.items():
            wanted = {k:r for k,r in self.confirmed.items() if scope=="all" or r["imported"]=="1"}
            self.assertEqual(counts,Counter(r["result"] for r in wanted.values()))
            for pid,b in groups.items():
                pool = {h:r["different"]=="1" for (code,h),r in wanted.items()
                        if code==pid and all(r[k].startswith("value ") for k in ("file0","file1"))}
                self.assertEqual(dict(zip(b.keys,b.flags,strict=True)),pool)

    def test_missing_examples_and_equal_results_remain_in_denominator(self):
        for scope,expected in (("all",(11,6,4)),("import",(12,6,3))):
            groups = self.catalog[scope][0]
            rows = list(p.details(groups,self.starts))
            self.assertEqual(Counter(r["route"] for r in rows),
                             dict(resolved=9,empty=expected[0],equal=expected[1],question=expected[2]))
            self.assertTrue(all(r["calibration"] for r in rows if r["route"]!="resolved"))
            self.assertEqual([r["project"] for r in rows if r["route"]=="question"],
                             ["P11","P19"]+(["P27"] if scope=="all" else [])+["P29"])

    def test_independent_total_mass_by_project(self):
        for scope,(pools,_) in self.catalog.items():
            informative = {key[0] for key,row in self.confirmed.items()
                           if (scope=="all" or row["imported"]=="1")
                           and row["result"]=="distinct_returns"}
            for arm in p.STRATEGIES:
                v = p.evaluate(self.starts,pools,arm,"ordered",Q())
                for name,k,scale in (("rejected_wrong","wrong",1),("exposed_call","mismatch",8)):
                    expected = sum(row[arm,k] for (code,m),row in self.counts.items()
                                   if code in informative)
                    self.assertEqual(v[name]*scale*320*90, expected)
                self.assertEqual(v["extra_rejections"],0)
                self.assertEqual(v["required_accuracy"]*v["reach"]+v["exposed_call"],v["reach"])

    def test_budget_noise_and_direct_question(self):
        for scope,(pools,_) in self.catalog.items():
            for a in p.STRATEGIES:
                rows = [p.evaluate(self.starts,pools,a,k,Q()) for k in p.RULES]
                self.assertEqual(rows[-1],rows[-2])
                self.assertEqual(rows[-1]["after_call"], 0)
                self.assertEqual(rows[-1]["ask"],Q(21,30))
                for name in ("ask","work","exposed","exposed_call"):
                    vals=[r[name] for r in rows[3:8]]
                    self.assertEqual(vals,sorted(vals))
                    if name!="work":
                        self.assertEqual(rows[2][name],vals[-1])
                r = rows[2]
                at = p.evaluate(self.starts,pools,a,"ordered",1-r["required_accuracy"])
                self.assertEqual(at["switched_call"],r["before_call"])
                bad = p.evaluate(self.starts,pools,a,"ordered",Q(1))
                self.assertEqual(bad["rejected_wrong"],0)
                self.assertEqual(bad["rejected_right"],r["ask"]-r["exposed"])
                self.assertEqual(bad["after_call"],r["before_call"])

    def test_posterior_readout_for_manuscript_limits(self):
        g = self.catalog["all"][0]
        old = p.evaluate(self.starts,g,"posterior","none",Q(0))
        self.assertEqual((old["passed"],old["before_false"],old["before_call"]),
                         (Q(773,900),Q(371,1200),Q(383,1920)))
        new = p.evaluate(self.starts,g,"posterior","ordered",Q(0))
        self.assertEqual((new["work"]*30,new["removed_false_share"],new["removed_call_share"]),
                         (93,Q(73,371),Q(230,1149)))
        self.assertEqual(new["required_accuracy"],Q(137,252))
        self.assertEqual(p.evaluate(self.starts,g,"modal","ordered",Q(0))["required_accuracy"],Q(9,10))
        self.assertEqual(json.loads(p.display(new))["ask"],"2/15")

    def test_all_four_written_tables(self):
        def hundred(q):
            # Half up at two decimal places, even when binary floats would differ.
            units = (10000*q+Q(1,2))//1
            return f"{units//100}.{units%100:02}"

        doc = (HERE/"XQ6EU_PROBES.md").read_text()
        tables = [[r[2:-2].split(" | ") for r in t.splitlines()[2:]]
                  for t in doc.split("\n\n") if t.startswith("| ")]
        self.assertEqual(list(map(len,tables)),[4,9,4,5])
        g = self.catalog["all"][0]
        rows = [r for r in p.details(g,self.starts) if r["route"]=="question"]
        for cells,row in zip(tables[0],rows,strict=True):
            self.assertEqual([cells[0].split()[0],*cells[1:]],[
                row["project"],f"{row['differing']} / {row['usable']}",str(row["index"]),
                str(row["posterior_wrong_pass"]),str(row["distance"])])
        policies = ("none","first","random1","random2","random4","random8","random_all",
                    "ordered","calibration")
        for cells,rule in zip(tables[1],policies,strict=True):
            x=p.evaluate(self.starts,g,"posterior",rule,Q(0))
            self.assertEqual(cells[1:],[hundred(x["work"]*Q(30,100))]+
                [hundred(x[k]) for k in ("ask","removed_false_share","removed_call_share",
                                         "conditional_call")])
        for cells,arm in zip(tables[2],p.STRATEGIES,strict=True):
            x=p.evaluate(self.starts,g,arm,"ordered",Q(0))
            self.assertEqual(cells[1:],[hundred(x[k]) for k in
                ("before_false","before_call","removed_false_share","removed_call_share",
                 "required_accuracy")])
        for cells,e in zip(tables[3],p.ERRORS,strict=True):
            x=p.evaluate(self.starts,g,"posterior","ordered",e)
            self.assertEqual(cells,[str(e*100)]+[hundred(x[k]) for k in
                ("rejected_right","rejected_wrong","accepted","missed","conditional_call",
                 "switched_call")])


class Limits(unittest.TestCase):
    def test_search_against_every_permutation_through_six(self):
        for n in range(7):
            for d in range(n+1):
                for limit in (0,1,2,4,8,None):
                    count = work = found = 0
                    for order in permutations(range(n)):
                        count += 1
                        for j in order[:limit]:
                            work += 1
                            if j < d:
                                found += 1
                                break
                    self.assertEqual(p.chance(n,d,limit),(Q(found,count),Q(work,count)))

    def test_nonconforming_arguments(self):
        for n,d,k in ((0,1,None),(1,0,False),(-1,-2,1),(2,3,0),(1,1,-1)):
            with self.assertRaises(ValueError):
                p.chance(n,d,k)
        for keys,flags in ((("b","a"),(True,False)),(("a","a"),(False,False)),(("z",),(1,))):
            with self.assertRaises(ValueError):
                p.Pool(keys,flags)

    def test_null_risks_and_zero_opportunity(self):
        s = p.Start(Q(1),Q(1),Q(0),True,False)
        r = p.assess(p.account(s,Q(1),Q(1),Q(0)))
        self.assertEqual(r["extra_rejections"],1)
        for k in ("conditional_false","conditional_call","required_accuracy","removed_call_share"):
            self.assertIsNone(r[k])
        with self.assertRaises(ValueError):
            p.account(p.Start(Q(1,2),Q(0),Q(1),False,True),Q(1),Q(1),Q(0))

    def test_answer_error_is_distinct_from_selection_error(self):
        for wrong,dist,find,e in product((Q(0),Q(3,10),Q(1)),(Q(0),Q(3,8),Q(1)),
                                         (Q(),Q(1,2),Q(1)),p.ERRORS):
            s = p.Start(Q(1),wrong,dist,True,True)
            row = p.account(s,find,Q(0),e)
            actual = Counter()
            for bad,ask,mislabel in product((False,True),repeat=3):
                mass = ((wrong if bad else 1-wrong)*(find if ask else 1-find)
                        *(e if mislabel else 1-e))
                if not ask or bad==mislabel:
                    actual["accepted"] += mass
                    actual["after_call"] += mass*bad*dist
                elif bad:
                    actual["rejected_wrong"] += mass
                else:
                    actual["rejected_right"] += mass
                actual["switched_call"] += mass*(mislabel if ask else bad)*dist
            for k in ("accepted","after_call","rejected_wrong","rejected_right","switched_call"):
                self.assertEqual(row[k], actual[k])


if __name__ == "__main__":
    unittest.main()
