"""Guards for alignment and interruption. No model or untrusted code execution."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from .audit import HERE,BASE,read,sha,validate
from .replay import check_counts
from .lab.trials import prompt,pilot
from .lab.collect import recover


class Guards(unittest.TestCase):
    def test_mislabelled_source(self):
        directory=BASE/"runner_history_panel_20261208_v2"
        roster=read(directory/"plan.json")
        t=roster["trials"][0]
        r=next(x for x in map(json.loads,(directory/"responses.jsonl").read_text().splitlines()) if x["id"]==t["id"])
        args=r,sha((directory/"plan.json").read_bytes()),roster["seed"],"v2"
        validate(t,*args)
        with self.assertRaisesRegex(ValueError,"wrong source"):
            validate(dict(t,actual_runner="unknown"),*args)

    def test_transition_aggregation(self):
        from .lab.score import report
        data=read(HERE/"lab/results.json")
        for parser in ("strict","posthoc_unwrap","posthoc_first_block"):
            result=data[parser]
            rows=result["rows"]
            expected=result["total"]
            for sample in (rows,rows[::-1],sorted(rows,key=lambda x:x["branch"]=="B")):
                self.assertEqual(report(sample),expected)
            for k,n in expected.items():
                self.assertEqual(n,sum(branch[k] for branch in result["by_branch"].values()))
            endpoint=next(r for r in rows if r["q"]==9)
            with self.assertRaisesRegex(ValueError,"duplicate endpoint"):
                report(rows+[endpoint])
        self.assertEqual((expected["current_complete"],expected["other_complete"]),(2,2))

    def test_wrong_contract(self):
        from dataclasses import replace
        from experiments.runner_history_tasks import TASKS,_candidate
        from .behavior import grade
        t=TASKS["decimal"]
        swapped=replace(t,test_cases=tuple(replace(c,a=c.b,b=c.a) for c in t.test_cases))
        self.assertTrue(all(grade(t,_candidate(t.key,"A"))["a"]))
        self.assertFalse(all(grade(swapped,_candidate(t.key,"A"))["a"]))

    def test_zero_attempts_and_shortcuts(self):
        a=read(HERE/"audit.json")
        self.assertEqual(a["v1"]["legacy_attempt_fallback"]-a["v1"]["attempt_field_sum"],663)
        triples=read(HERE/"sensitivity.json")["three_columns_zero_based"]
        self.assertEqual(len(triples),120)
        self.assertEqual(sum(r["correct"] for r in triples.values()),120*494)

    def test_policy_public_inputs(self):
        from .corpus.authority import assignments
        for named,expected in ((False,16),(True,32)):
            inputs={json.dumps(x,sort_keys=True) for x,_ in assignments("format",named)}
            self.assertEqual(len(inputs),expected)

    def test_wrong_denominator(self):
        a=read(HERE/"audit.json")
        a["v2"]["configs"]["gpt-6-luna low"]["cells"]["relevant10"]["n"]-=1
        with self.assertRaisesRegex(ValueError,"denominator"):
            check_counts(a,read(HERE/"stat.json"))

    def test_hidden_metadata(self):
        with self.assertRaises(ValueError):
            prompt(dict(pilot()[0],target=0))

    def test_journal(self):
        rows=pilot()
        data=(HERE/"lab/attempts.jsonl").read_text().splitlines()
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"attempts"
            path.write_text("\n".join(data[:2]))
            self.assertEqual(len(recover(path,rows)),1)
            event=json.loads(data[1])
            for invalid in (data[:1],data[:2]*2,[data[0],"{bad"],[data[0],json.dumps(dict(event,response="corrupted"))],
                            [data[0],json.dumps(dict(event,prompt_sha256="0"*64))]):
                path.write_text("\n".join(invalid))
                with self.assertRaises(ValueError):
                    recover(path,rows)


if __name__=="__main__":
    unittest.main()
