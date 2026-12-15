"""Dry runs with artificial identifiers and random-byte fixtures only."""
from collections import Counter
import csv
from hashlib import shake_256
import io
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from unittest.mock import patch

if __package__:
    from . import decision,draw
else:
    import decision,draw


def sample():
    return [
        ["t1","a","i","","east","eligible","fixture"],
        ["t2","a","i","","east","eligible","fixture"],
        ["t3","a","j","","east","eligible","fixture"],
        ["t4","b","k","","east","eligible","fixture"],
        ["t5","c","l","family","west","eligible","fixture"],
        ["t6","d","m","family","west","eligible","fixture"],
        ["t7","e","n","left right","","excluded","outside"],
        ["t8","f","o","period","","prior","development"],
        ["t9","g","p","","","unresolved","history"],
    ]


def frame(records):
    return draw.csv_bytes(draw.FIELDS,[(*r,draw.digest(("synthetic-"+r[0]).encode())) for r in records])


ENTROPY = shake_256(b"explicitly synthetic, not a research draw").digest(1024)
RAW = frame(sample())


def example(raw=RAW,data=ENTROPY,j=2):
    return draw.draw(raw,data,j,draw.digest(raw),draw.digest(data))


class Sampler(TestCase):
    def test_uniform(self):
        for n in [2,3,5,7,14,65,80,128,129,200,255,256]:
            counts = Counter()
            failures = 0
            for v in range(256):
                stream = draw.Tape(bytes([v]))
                try:
                    counts[stream.index(n)] += 1
                except ValueError:
                    failures += 1
            self.assertEqual(counts,Counter({j:256//n for j in range(n)}))
            self.assertEqual(failures,256%n)
        stream = draw.Tape(bytes([255,3,255,255,1,0]))
        self.assertEqual(stream.index(3),0)
        self.assertEqual(stream.index(257),256)
        self.assertEqual(stream.trace,[[0,2,3,0],[2,6,257,256]])


    def test_transitive_screen(self):
        groups = draw.screen(RAW)
        self.assertEqual(groups["inverse_probabilities"],
                         dict(t1=8,t2=8,t3=4,t4=2,t5=2,t6=2))
        self.assertEqual(groups["components"]["c"]["members"],["t5","t6"])
        for link in ["period","left","right"]:
            rows = sample()
            rows[0][3]=link
            rows[6][3]="left period right"
            with self.assertRaisesRegex(ValueError,"linked"):
                example(frame(rows))
        for key in [1,2]:
            for j in [7,8]:
                rows = sample()
                rows[j][key] = rows[1][key]
                with self.assertRaisesRegex(ValueError,"linked"):
                    example(frame(rows))
        rows = sample()
        rows[0][3],rows[5][3] = "left","family right"
        with self.assertRaisesRegex(ValueError,"crosses pools"):
            draw.screen(frame(rows))

    def test_layout(self):
        for j in [2,6,12,16,20,480,4200]:
            z = draw.Tape(shake_256(str(j).encode()).digest(100000))
            words = draw.layouts(j,z)
            self.assertEqual(len(words),j)
            bins = Counter(words)
            for i in range(16):
                self.assertEqual(bins[f"{i:04b}"],bins[f"{15-i:04b}"])
                self.assertIn(bins[f"{i:04b}"],(j//16,j//16+1))

    def test_separation(self):
        a = example()
        self.assertEqual(a,example())
        self.assertEqual(a["order.csv"],example(frame(sample()[::-1]))["order.csv"])
        meta = json.loads(a["draw.json"])
        c0,c1,c2 = meta["consumption"]
        self.assertTrue(0<c0<c1<c2<=len(ENTROPY))
        other = example(data=ENTROPY[:c1]+ENTROPY[512:])
        self.assertEqual(a["roster.csv"],other["roster.csv"])
        self.assertNotEqual(a["order.csv"],other["order.csv"])
        self.assertEqual(meta["roster_sha256"],draw.digest(a["roster.csv"]))
        self.assertEqual(meta["order_sha256"],draw.digest(a["order.csv"]))


    def test_schedule(self):
        a = example()
        owners = decision.roster(a["roster.csv"])
        rows = list(csv.DictReader(io.StringIO(a["order.csv"].decode("ascii"))))
        self.assertEqual(len(rows),64)
        self.assertEqual([r["stage"] for r in rows],48*["primary"]+16*["confirmation"])
        keys = {(*k,v) for k in decision.keys(owners) for v in decision.HEADER[4:]}
        self.assertEqual({(r["owner"],r["task"],r["start"],r["producer"],r["view"])
                          for r in rows},keys)
        for j in range(0,48,6):
            self.assertEqual({r["view"] for r in rows[j:j+6]},set(draw.ARMS))
        self.assertEqual(json.loads(a["draw.json"])["output_cap"],64*1152)

    def test_nested(self):
        f = example()
        jobs,rows = [list(csv.DictReader(io.StringIO(f[name+".csv"].decode())))
                     for name in ("order","histories")]
        self.assertTrue(set(rows[0]).isdisjoint(["task","owner","producer","view","match"]))
        pairs = {}
        for job,row in zip(jobs,rows,strict=True):
            self.assertEqual(row["position"],job["position"])
            opal = int(job["layout"][2])
            self.assertEqual(row["active"],("Iris","Opal")[opal])
            s,z = int(job["start"]),int(job["producer"])
            labels = row["mode_labels"]
            self.assertEqual(row["installed"],labels[s])
            view = job["view"]
            self.assertEqual(row["confirmation"],{"confirm_change":labels[1-s],
                                                  "confirm_keep":labels[s]}.get(view,"?"))
            i = "1" if row["active"]==row["runner1"] else "2"
            self.assertEqual(i,"1" if job["layout"][3]=="0" else "2")
            r = row["request"+i]
            self.assertEqual((r.count("A"),r.count("B")),(5,5))
            done = row["execution"+i]
            context = job["task"],s,z
            fixed = {k:v for k,v in row.items() if k not in ("position","confirmation","execution"+i)}
            base,observed = pairs.setdefault(context,(fixed,{}))
            self.assertEqual(base,fixed)
            if view=="masked":
                self.assertEqual(done,"?"*10)
            else:
                n = int(view[3:]) if view.startswith("raw") else 5
                hits = {k for k,(a,b) in enumerate(zip(r,done)) if a==b}
                self.assertEqual(len(hits),n)
                self.assertEqual(observed.setdefault(n,hits),hits)
        for _,obs in pairs.values():
            self.assertTrue(obs[1]<obs[4]<obs[5]<obs[6]<obs[9])

    def test_bad_input(self):
        for i,text in [(0,"x\ny"),(0,"t1"),(1,"a/a"),(2,""),(3,"x x"),
                       (4,""),(5,"unknown"),(5,"prior")]:
            rows = sample()
            rows[1][i] = text
            with self.assertRaises(ValueError):
                example(frame(rows))
        with self.assertRaisesRegex(ValueError,"pools"):
            example(j=4)
        with self.assertRaisesRegex(ValueError,"exhausted"):
            example(data=bytes([1]))
        for pair in [(RAW+b"\n",ENTROPY),(RAW,ENTROPY+b"x")]:
            with self.assertRaisesRegex(ValueError,"digest"):
                draw.draw(*pair,2,draw.digest(RAW),draw.digest(ENTROPY))


    def test_rehearsal_directory(self):
        with TemporaryDirectory() as tmp,patch("builtins.print"):
            p = Path(tmp)
            (p/"frame.csv").write_bytes(RAW)
            (p/"tape").write_bytes(ENTROPY)
            def call(op):
                args = ["draw.py",str(p/"frame.csv"),"--tape",str(p/"tape"),
                        "--frame-sha256",draw.digest(RAW),"--tape-sha256",draw.digest(ENTROPY),
                        "--owners","2",op,str(p/"out")]
                with patch("sys.argv",args):
                    draw.main()
            call("--write")
            call("--check")
            with self.assertRaises(FileExistsError):
                call("--write")
            for filename,v in example().items():
                file = p/"out"/filename
                file.write_bytes(v+b" ")
                with self.assertRaisesRegex(ValueError,"changed"):
                    call("--check")
                file.write_bytes(v)
            (p/"out"/"unlisted").write_bytes(b"")
            with self.assertRaisesRegex(ValueError,"unexpected"):
                call("--check")


if __name__=="__main__":
    main()
