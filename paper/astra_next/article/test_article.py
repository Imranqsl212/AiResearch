"""Test editable exports without PDF or network dependencies."""
import json
import re
import unittest

from .compose import Source,DIR,artifacts,references
from .values import tables
from ..record import check


class ArticleTests(unittest.TestCase):
    def test_saved(self):
        for name,data in artifacts(not (DIR/"authors.txt").exists()).items():
            self.assertEqual((DIR/name).read_bytes(),data.encode(),name)

    def test_pairing(self):
        rows = tables()["pairings"]["rows"]
        self.assertEqual([r[2] for r in rows[1:]],["128","18","76"]*4)
        for r in rows[1:]:
            n,x,y,z,t = map(int,r[2:7])
            self.assertTrue(all(0<=a<=n for a in (x,y,z,t)))
            self.assertAlmostEqual(float(r[7].split()[0]),100*(y-x+z-t)/n,delta=.051)

    def test_markers(self):
        d = json.loads((DIR/"index.json").read_bytes())
        for name in ("study","blind") if (DIR/"study.tex").exists() else ("blind",):
            tex = (DIR/(name+".tex")).read_text()
            md = (DIR/(name+".md")).read_text()
            for group,short,marker in [("table","tab","Table"),("figure","fig","Figure")]:
                for n,k in enumerate(d["order"][group],1):
                    self.assertEqual(tex.count(r"\label{"+short+":"+k+"}"),1)
                    self.assertIn(r"\ref{"+short+":"+k+"}",tex)
                    self.assertEqual(md.count(f"**{marker} {n}.**"),1)
            self.assertNotRegex(tex,r"@[ctf]\(")
            self.assertEqual(tex.count(r"\bibitem"),len(d["bibliography"]))
            self.assertEqual(len(set(re.findall(r"\\href\{([^}]*)\}",tex))),len(d["bibliography"]))

    def test_mutation(self):
        src = (DIR/"opening.md.in").read_text().strip()+"\n\n"+(DIR/"source.md.in").read_text().strip()
        for other in (src+"\n\n!figure decision",src+"\n\n@c(invented)",src.replace("!table pairings","!table nope"),
                      src+"\n\nAn incomplete $formula"):
            with self.assertRaises((KeyError,ValueError)):
                Source(other).render("Anonymous authors")

    def test_blind_source(self):
        files = artifacts(True)
        self.assertNotIn("study.tex",files)
        self.assertIn("Anonymous authors",files["blind.tex"])
        if (DIR/"authors.txt").is_file():
            for person in (DIR/"authors.txt").read_text().strip().split(", "):
                self.assertTrue(all(person not in data for data in files.values()))


if __name__=="__main__":
    unittest.main()
