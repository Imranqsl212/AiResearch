"""Negative and finite-label tests for portable grading."""
import gzip
from itertools import product
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from .. import js_grading
from ..js_transfer.grade import seal, unseal
from . import bounds, exercise as demo, study as s


class Portable(TestCase):
    def folder(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return Path(folder.name)/"lab"

    def test_export(self):
        path = self.folder()
        h = s.export(path)
        self.assertEqual(set(p.name for p in path.iterdir()),
                         {"manifest.json","requests.jsonl","adapter.py","example.py"})
        self.assertEqual([h["count"],h["maximum_generated_tokens"]],[560,152320])
        _,rows = s.adapter.public(path)
        self.assertEqual(280,sum(r["schema"] is None for r in rows))
        for r in rows:
            self.assertEqual(set(r),{"id","schema","prompt","options"})
        with self.assertRaises(FileExistsError):
            s.export(path)
        rows[2]["meta"] = {"producer":1}
        raw = b"".join(map(s.encode,rows))
        (path/"requests.jsonl").write_bytes(raw)
        (path/"manifest.json").write_bytes(s.encode(dict(h,sha256=s.sha(raw))))
        with self.assertRaisesRegex(ValueError,"unrecognized"):
            s.adapter.public(path)

    def test_incompatible_gradebook(self):
        from ..lab_edit import study as py
        path = self.folder()
        demo.restore(path)
        with self.assertRaisesRegex(ValueError,"unknown export"):
            py.bind(path)

    def test_delivery(self):
        _,_,rows = s.verified()
        edit = next(x for x in rows.values() if x["meta"]["mode"]=="edit")
        one = next(x for x in rows.values() if x["meta"]["mode"]=="one")
        ticks = chr(96)*3
        text = ticks+"js\n// new\n"+ticks
        decoded,files = s.decode([
            (edit,dict(response="KEEP",finish="stop")),(edit,dict(response=text,finish="length")),
            (edit,dict(response=text,finish="stop")),(edit,dict(response="prose "+text,finish="stop")),
            (one,dict(response='{"answer":"A","answer":"B"}',finish="stop"))])
        self.assertEqual([r["kind"] for r in decoded],["keep","invalid","change","invalid","invalid"])
        self.assertEqual(len(files),1)
        self.assertEqual(files[decoded[2]["missing"]][1],"// new\n")
        known = [bounds.components([decoded[1]],{decoded[1]["view"]:1},guard)[0] for guard in (False,True)]
        self.assertEqual(known[0],[0,0,0])
        self.assertEqual(known[1],list(bounds.contribution(decoded[1],edit["meta"]["start"])))

    def test_replay_no_execution(self):
        with patch.object(js_grading,"execute",side_effect=AssertionError), \
             patch.object(s.reference,"build_binary",side_effect=AssertionError):
            demo.replay_control()
            target = demo.worked()["control"]
        self.assertEqual(target["edit"]["strict"]["posterior"]["success"],[928,928,1120])
        self.assertEqual(target["one"]["strict"]["confirmed"]["success"],[560,560,560])

    def test_partial_damage(self):
        path = self.folder()
        demo.restore(path)
        source = demo.HERE/"fixture/grade-1.json.gz"
        forged = path.parent/"changed.json.gz"
        for part in ("seal","entries","results"):
            data = unseal(gzip.decompress(source.read_bytes()))
            if part=="seal":
                data["seal"]["profile"] = "other"
            elif part=="entries":
                data["entries"]["unused"] = dict(status="syntax")
            else:
                next(iter(data["results"].values()))["mode"] = None
            forged.write_bytes(gzip.compress(seal(data)))
            with self.assertRaises(ValueError):
                s.score(path,forged)
        with self.assertRaisesRegex(ValueError,"separate"):
            s.score(path,path/"private")
        with self.assertRaisesRegex(ValueError,"separate"):
            s.evaluate(path,path.parent/"private",path)
        with self.assertRaisesRegex(ValueError,"replace"):
            s.evaluate(path,source,path.parent/"empty")

    def test_shared_labels(self):
        # Both views and starts share the file. Label-specific contributions cancel.
        rows = [dict(missing=k,valid=True,view=v,producer=p,start=t,n=9)
                for k,v,p,t in product(("a","b"), ("raw","posterior"), (0,1), (0,1))]
        coef = bounds.VIEWS[demo.DELTA]
        self.assertEqual(bounds.cell(rows,coef,True)["success"],[0,0,80])
        rows[0]["missing"] = "c"
        rows[3]["missing"] = "c"
        rows[10]["missing"] = "a"
        labels = []
        for assignment in product(bounds.OUTCOMES,repeat=3):
            lookup = dict(zip("abc",assignment))
            vals = [0,0,0]
            for row in rows:
                label = lookup[row["missing"]]
                pts = (9 if label==row["producer"] else 1 if label is not None else 0)*coef[row["view"]]
                vals[int(label!=row["start"])] += pts
                vals[2] += pts
            labels.append(vals)
        known = bounds.cell(rows,coef,True)
        for i,k in enumerate(bounds.METRICS):
            self.assertEqual(known[k][:2],[min(v[i] for v in labels),max(v[i] for v in labels)])
        self.assertEqual(sum(x["width_tenths"] for x in bounds.priorities(rows)),
                         known["success"][1]-known["success"][0])
        with self.assertRaisesRegex(ValueError,"unbalanced|different"):
            bounds.cell(rows[1:],coef,True)
