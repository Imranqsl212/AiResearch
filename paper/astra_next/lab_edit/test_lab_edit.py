"""One-pass portable delivery, scoring and failure tests. No live program evaluation."""
from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import tempfile

from . import adapter as a
from . import study as s


class Lab(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.p = Path(folder.name)/"example"
        self.manifest = s.export("mini",self.p)
        self.journal = self.p/"events.jsonl"

    def test_export(self):
        self.assertEqual(set(x.name for x in self.p.iterdir()),{"manifest.json","requests.jsonl","adapter.py"})
        self.assertEqual(self.manifest["count"],96)
        self.assertEqual(self.manifest["maximum_generated_tokens"],38912)
        h,rows = a.public(self.p)
        self.assertEqual(sum(x["schema"] is None for x in rows),32)
        self.assertEqual(2160,s.verified("matched")[0]["count"])
        with self.assertRaises(FileExistsError):
            s.export("matched",self.p)

    def test_no_shared_history(self):
        rows = list(s.verified("mini")[2].values())
        self.assertEqual(s.exposure(rows),dict(edits=32,earlier_alternative=24,earlier_pair=24))
        pair,edit = (next(x for x in rows if x["meta"]["mode"]==k) for k in ("pair","edit"))
        self.assertEqual(s.exposure([pair,edit])["earlier_alternative"],1)
        self.assertEqual(s.exposure([edit,pair])["earlier_alternative"],0)
        with self.assertRaisesRegex(ValueError,"listing"):
            s.exposure([dict(edit,prompt=pair["prompt"])])

    def test_example(self):
        calls = []
        def fn(prompt,schema,options):
            self.assertIsInstance(prompt,str)
            self.assertEqual(set(options),{"temperature","num_ctx","num_predict","seed"})
            calls.append(prompt)
            text,reason = a.example(prompt,schema,options)
            return text,reason,dict(reported="toy-v1")
        seal = a.collect(self.p,"toy",fn)
        self.assertEqual(seal["count"],len(set(calls)))
        with patch.object(s.sandbox,"execute",side_effect=AssertionError):
            r = s.replay(self.p,full=True)
        self.assertEqual(len(r["decisions"]),96)
        self.assertEqual(r["views"]["edit"]["raw"]["guarded"],
                         dict(success=[140,200],repaired=[60,100],preserved=[80,100]))
        self.assertEqual(r["views"]["edit"]["confirmed"]["strict"]["repaired"],[40,40])
        with self.assertRaises(ValueError):
            a.collect(self.p,"toy",a.example,resume=True)

    def test_reference_execution(self):
        with patch.object(s.sandbox,"execute",side_effect=AssertionError):
            self.assertEqual(s.walkthrough()["executions"]["new_file_input_pairs"],126)

    def test_only_explicit_execution(self):
        def rewritten(prompt,schema,options):
            txt,end=a.example(prompt,schema,options)
            return txt.replace("return int(float(value))","return int(0)"),end
        a.collect(self.p,"another",rewritten)
        with patch.object(s.sandbox,"execute",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"novel source"):
                s.replay(self.p)
        with self.assertRaises(ValueError):
            s.independent_paths(self.p,self.p/"checks")

    def test_invalids(self):
        a.collect(self.p,"capped",lambda *args:("KEEP","length"))
        scores=s.replay(self.p)
        for table in scores["views"].values():
            raw = table["raw"]
            self.assertEqual(raw["valid"],0)
            self.assertEqual(raw["guarded"]["preserved"],[100,100])
            self.assertEqual(raw["strict"]["preserved"],[0,100])

    def test_unknown_send(self):
        def failed(*args):
            raise TimeoutError("test")
        with self.assertRaises(TimeoutError):
            a.collect(self.p,"test",failed)
        events=a.lines(self.journal.read_bytes())
        self.assertEqual([row["status"] for row in events],["started","uncertain"])
        self.assertNotIn(b"TimeoutError(",self.journal.read_bytes())
        with self.assertRaisesRegex(ValueError,"uncertain"):
            a.collect(self.p,"test",a.keep,resume=True)
        self.journal.write_bytes(a.encode(events[0]))
        with self.assertRaisesRegex(ValueError,"unmatched"):
            a.collect(self.p,"test",a.keep,resume=True)

    def test_changed_request(self):
        file=self.p/"requests.jsonl"
        file.write_bytes(file.read_bytes()+b"\n")
        with self.assertRaisesRegex(ValueError,"altered assignments"):
            a.collect(self.p,"toy",a.keep)
        self.assertFalse(self.journal.exists())

    def test_restart_bound_to_profile(self):
        # A complete 11-row prefix can continue without ever delivering the prefix again.
        f="2026-12-14T12:00:00.000000+00:00"
        with patch.object(a,"now",return_value=f):
            h,rows=a.public(self.p)
            raw = []
            last = a.sha(a.encode(h))
            for j,x in enumerate(rows[:11],1):
                start=a.request(h,x,"toy",j,last,f)
                end=a.response(start,*a.keep(x["prompt"],x["schema"],x["options"]),0.,f)
                raw.extend([a.encode(start),a.encode(end)])
                last=a.sha(raw[-1])
            self.journal.write_bytes(b"".join(raw))
            with self.assertRaises(ValueError):
                a.collect(self.p,"another",a.keep,resume=True)
            calls=[]
            def rest(*args):
                calls.append(args[0])
                return a.keep(*args)
            a.collect(self.p,"toy",rest,resume=True)
            self.assertEqual(calls,[x["prompt"] for x in rows[11:]])

    def test_altered_event(self):
        a.collect(self.p,"toy",a.keep)
        v=a.lines(self.journal.read_bytes())
        for change in ("response_sha256","response","prior","attempt_id","trial_id","profile"):
            old=v[1][change]
            v[1][change]=old+"2"
            self.journal.write_bytes(b"".join(map(a.encode,v)))
            with self.assertRaises(ValueError):
                a.verify(self.p)
            v[1][change]=old
        self.journal.write_bytes(b"".join(map(a.encode,[*v,*v[:2]])))
        with self.assertRaisesRegex(ValueError,"too many"):
            a.verify(self.p)
