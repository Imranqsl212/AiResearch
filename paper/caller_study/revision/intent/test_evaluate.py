"""Synthetic diagnostic inputs are separate from every study run."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from . import evaluate as ev
from . import schedule as s
from .diagnostics import totals

def fictional_key():
    # All eight withheld inputs differ. The separate check always passes.
    for j,k in enumerate(ev.PIDS):
        for item in s.grid(k,j>=27):
            row=dict(id=item.key(),arm=item.arm,observation=item.obs,project=k,a_file=item.flip,
                     menu=item.menu,rate_tenths=item.rate,row_first=item.first)
            if item.arm in s.CONTROLS:
                row.update(file=item.truth(),letter=item.letter(item.truth()))
            else:
                row.update(changed_inputs=8,both_pass=True,
                           p0_tenths=5 if item.arm=="hidden" else item.posterior0(item.rate))
            yield row

class EvaluateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=list(fictional_key())

    def score(self,rule):
        return ev.evaluate(self.data,{x["id"]:ev.rule(x,rule) for x in self.data})

    def test_modal_and_hidden(self):
        stats=self.score("modal")
        self.assertTrue(stats["control_screen"])
        self.assertEqual(stats["arms"]["hidden"]["loss_pct"],50)
        # .9*.1 + .1*.5 = .14, and every mismatch is missed by the check.
        for arm in ("stated","posterior"):
            for measure in ("loss_pct","false_pass_pct","false_given_pass_pct"):
                self.assertEqual(stats["arms"][arm][measure],14)
            for pair in ("_reversal","_all"):
                z=stats["paired"][arm+pair]
                self.assertEqual(z["all_correct"],z["scheduled"])
        self.assertEqual(stats["hidden_minus_stated_bounds_pp"],[36,36])

    def test_consistency_and_reversal_are_distinct(self):
        for name in ("observed","opposite","file0","file1","A","B"):
            summary=self.score(name)
            self.assertEqual(summary["arms"]["stated"]["loss_pct"],50)
            groups=summary["paired"]
            self.assertEqual(groups["stated_reversal"]["all_correct"],0)
            self.assertEqual(groups["posterior_reversal"]["all_correct"],0)
            self.assertEqual(groups["posterior_all"]["all_correct"],0 if name in "AB" else 54)
            self.assertEqual(summary["control_screen"],name not in "AB")

    def test_missing_and_invalid(self):
        lost=ev.evaluate(self.data,{})
        self.assertEqual(lost["hidden_minus_stated_bounds_pp"],[-100,100])
        self.assertEqual(lost["missing"],2076)
        bad=ev.evaluate(self.data,{r["id"]:"X" for r in self.data})
        self.assertEqual(bad["invalid"],2076)
        self.assertEqual(bad["arms"]["hidden"]["loss_pct"],100)
        self.assertIsNone(bad["arms"]["hidden"]["false_given_pass_pct"])
        self.assertEqual(bad["paired"]["probability_order"]["invalid"],456)
        self.assertEqual(lost["paired"]["probability_order"]["missing"],456)

    def test_strict_json_and_unique_id(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"choices"
            rows=[dict(id=str(i),raw=raw) for i,raw in enumerate(['" A "',"B","true",'"B"'])]
            write=lambda items:path.write_text("".join(json.dumps(x)+"\n" for x in items))
            write(rows)
            values=ev.predict(path,set("0123"))
            self.assertEqual(list(values.values()),["A","X","X","B"])
            write(rows+[rows[1]])
            with self.assertRaises(ValueError):
                ev.predict(path,set("0123"))
            write(rows)
            with self.assertRaises(ValueError):
                ev.predict(path,set("023"))

    def test_values_do_not_become_counts(self):
        records=[dict(profile="fake",project="P01",shared=0,observation=i,r=9,first=2,
                      scheduled=8,valid=8,invariant=1,all_correct=i) for i in (0,1)]
        result,=totals(records,["profile","shared","first"])
        self.assertEqual((result["groups"],result["all_correct"],result["valid"]),(2,1,16))
        self.assertTrue({"observation","r"}.isdisjoint(result))

    def test_paired_repeat_with_order_and_missingness(self):
        from .repeatability import switches
        def pair(x,y):
            records={}
            for idx,pick in enumerate((x,y)):
                # Physical 0 is B. The first row index is physical.
                records[1,0,0,9,idx]=dict(letter=pick,prompt_sha256=str(idx),flip="1",
                   physical=str(int(pick=="A")) if pick in ("A","B") else "")
            return records
        first=pair("A","B")
        for second,kind,diff in ((pair("B","A"),"opposite",2),(pair("A","B"),"same_direction",0),
                                 (pair("A","A"),"original_only",1),(pair("?","X"),"missing",0),
                                 (pair("B","X"),"invalid",0)):
            v=switches(first,second,"row",3,True)
            self.assertEqual(v[kind],1)
            self.assertEqual(v["fixed_prompt_changes"],diff)
            self.assertEqual(v["repeated_masked"],int(kind=="same_direction"))
            self.assertEqual(v["original_first_row"],0)
            self.assertEqual(v["original_second_row"],int(kind not in ("missing","invalid")))
            self.assertEqual(v["same_second_row"],int(kind=="same_direction"))
            self.assertEqual(v["repeat_first_row"],int(kind=="opposite"))
        a=switches(pair("B","A"),pair("B","A"),"row",8,True)
        self.assertEqual((a["same_first_row"],a["same_second_row"]),(1,0))
        self.assertEqual(switches(pair("B","B"),first,"row",8,False)["repeat_only"],1)
        self.assertEqual(switches(pair("B","B"),pair("A","A"),"row",4,True)["neither"],1)
        self.assertEqual(switches(first,first,"row",3,False)["repeated_masked"],0)

    def test_code_removal_requires_changed_prompts_and_matched_design(self):
        from .repeatability import switches
        a={(0,0,1,9,i):dict(prompt_sha256=str(i),letter="AB"[i],flip=0,physical=i)
           for i in (0,1)}
        b={k:dict(v,prompt_sha256="short"+v["prompt_sha256"]) for k,v in a.items()}
        with self.assertRaises(ValueError):
            switches(a,b,"row",1,True)
        v=switches(a,b,"row",1,True,same_prompts=False)
        self.assertEqual((v["same_direction"],v["repeated_masked"]),(1,1))
        b[next(iter(b))]=next(iter(a.values()))
        with self.assertRaises(ValueError):
            switches(a,b,"row",1,True,same_prompts=False)
        del b[next(iter(b))]
        with self.assertRaises(ValueError):
            switches(a,b,"row",1,True,same_prompts=False)
