"""Use all 4,320 synthetic positions. No prompt, model answer or test receipt."""
from io import BytesIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from zipfile import ZipFile

from . import reader as r
from . import derive
from .derive import pack,exercise


def example():
    rows = []
    for m,u,a,s,z,(v,n,c) in product(r.MODELS,r.PROJECTS,r.MODES,"01","01",r.ARMS):
        w = 5 if n=="" else int(n) if z==s else 10-int(n)
        y = c or (s if w>=5 else str(1-int(s)))
        d = "change" if a=="Edit" else "choice"
        if a=="Edit" and v=="Masked":
            d,y = "invalid",""
        rows.append([m,u,a,s,z,v,n,c,d,y,f"{len(rows):024x}"])
    return rows


class Miniature(TestCase):
    def test_separate_output(self):
        data = pack(r.write_csv([r.HEAD,*example()]))
        with TemporaryDirectory() as folder, patch.object(derive, "build", return_value=data), \
                patch.object(derive, "FILE", Path(folder)/"built/table.zip"), redirect_stdout(StringIO()):
            dest = Path(folder)/"elsewhere/grades.zip"
            derive.emit(output=dest)
            self.assertEqual(dest.read_bytes(),data)
            self.assertFalse(derive.FILE.parent.exists())
            with self.assertRaises(FileExistsError):
                derive.emit(output=dest)

    def test_all(self):
        data = r.write_csv([r.HEAD,*example()])
        raw = pack(data)
        exercise(raw)
        self.assertEqual(pack(data),raw)
        with ZipFile(BytesIO(raw)) as z:
            files = {k:z.read(k) for k in z.namelist()}
        rows = r.verify(files)
        for strict in (False,True):
            points,delta = r.summarize(rows,strict)
            self.assertEqual(len(delta),23)
            self.assertEqual(len(points),31)
            for row in points[1:]:
                if row[2] in r.RATES:
                    self.assertEqual(row[13:],["80.0","60.0","70.00"])
                elif row[2]=="Confirmed":
                    self.assertEqual(row[13:],["100.0","100.0","100.00"])
            for row in delta[1:]:
                self.assertEqual(row[2:],[("0.0" if strict else "100.0"),"0.0","80.0","60.0",
                                          ("80.0" if strict else "-20.0"),"60.0"])
        for k in ["grades.csv","reference.csv","changes.csv","__main__.py"]:
            with self.assertRaises(ValueError):
                r.verify(dict(files,**{k:files[k]+b"x"}))
        files["reference.csv"] = files["reference.csv"].replace(b"80.0",b"85.0")
        files["SHA256SUMS"] = r.manifest(files)
        with self.assertRaisesRegex(ValueError,"endpoint table"):
            r.verify(files)

    def test_bad_rows(self):
        a = example()
        for rows in (a[1:],a+[a[0]],[a[1],*a[1:]]):
            with self.assertRaises(ValueError):
                r.load(r.write_csv([r.HEAD,*rows]))
        for i,bad in [(0,"Alternate"),(1,"U11"),(3,"2"),(5,"Unknown"),(6,"6"),
                      (7,"0"),(8,"keep"),(9,"2"),(10,a[1][-1])]:
            with self.subTest(i=i):
                row = a[0].copy()
                row[i] = bad
                with self.assertRaises(ValueError):
                    r.load(r.write_csv([r.HEAD,row,*a[1:]]))

    def test_neither(self):
        row = ["Qwen3","U03","Edit","0","1","Raw","6","","change","","0"*24]
        self.assertEqual(r.masses(row,False),(False,False,False,True,False,4,6,0,0))
        row[8] = "rejected"
        self.assertEqual(r.masses(row,False),(True,True,False,False,False,4,6,4,0))
        self.assertEqual(r.masses(row,True)[-2:],(0,0))

    def test_primary_paths(self):
        from .derive import cells,match,NAMES
        from ..transfer.score import score
        converted = []
        for m,u,a,s,z,v,n,c,d,y,i in example():
            start,producer = int(s),int(z)
            mode = a.lower()
            item = dict(profile=NAMES[m],uid=u,mode=mode,start=start,producer=producer,view=v.lower(),
                        n=int(n) if n else None,confirmation=int(c) if c else None,
                        kind=d,valid=d!="invalid",trial_id=i)
            goal = int(c)*10 if c else 5 if not n else int(n) if producer else 10-int(n)
            item["goal_tenths"] = [10-goal,goal]
            for key in ("primary","independent","complete","joint"):
                item[key] = int(y) if y else None
            item["guarded_joint"] = item["joint"] if item["valid"] else start
            converted.append(item)
        results = {k:score([x for x in converted if x["profile"]==k]) for k in ("t","g")}
        rows = r.load(cells(converted))
        match(rows,results)
        results["t"]["interfaces"]["edit"]["guarded"]["raw"]["repaired_mass"] += 1
        with self.assertRaisesRegex(ValueError,"different tallies"):
            match(rows,results)
        converted[0]["goal_tenths"][0] += 1
        with self.assertRaisesRegex(ValueError,"goal weights"):
            cells(converted)
