"""Validate claims across facing tables, section links and saved content."""
import json
import re
from unittest import TestCase

from .compose import compose, markdown
from .schema import HERE, Sheet, read


class SupplementTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets = compose()
        cls.index = {p["id"]:p for p in cls.sheets}
        cls.markdown = markdown(cls.sheets)

    def table(self, key, pos=0):
        tables = [b["data"] for b in self.index[key]["blocks"] if b["kind"]=="table"]
        return tables[pos][1:]

    def test_reproduction_numbers(self):
        rows = self.table("table-replay")
        self.assertEqual([tuple(map(int,row[-3:])) for row in rows],
                         [(36,36,23),(34,34,22),(32,28,0),(39,39,5),(39,39,9),(34,32,0)])
        for row in self.table("primary-pilot",1):
            dp,dr = (float(v.replace("−","-")) for v in row[2:4])
            self.assertEqual(row[-2:],[("Yes" if dp>=5 and dr>floor else "No") for floor in (-5,-2.5)])
        for row in self.table("verification-cost"):
            choice,lo,measured,hi = (float(row[i].replace("−","-")) for i in (1,4,5,6))
            self.assertTrue(lo<=measured<0<hi<choice)
        for counts,success in zip(self.table("clean-calls"),self.table("clean-calls",1),strict=True):
            self.assertEqual(counts[:3],success[:3])
            self.assertLessEqual(int(counts[-1]),min(int(x) for x in counts[3:-1]))
            scores = list(map(float,success[3:]))
            self.assertEqual(scores,sorted(scores))
            self.assertEqual(scores[0],int(counts[2])/2)
            self.assertLessEqual(scores[-1]-scores[0],int(counts[-1]))

    def test_archived(self):
        self.assertEqual(self.markdown.encode(), (HERE/"notes.md").read_bytes())
        self.assertEqual(self.sheets, json.loads((HERE/"pages.json").read_bytes()))

    def test_reusing_the_runner(self):
        cases = self.table("same-producer")
        self.assertEqual([r[-1] for r in cases],["Deploy","Run","Ask","Run","Deploy"])
        for r in cases:
            k,q,c,l = int(r[0]),int(r[1][:-1]),int(r[3]),int(r[4])
            self.assertIn((k,c,l),( (2,1,1), (3,2,2), (4,3,2), (4,3,3) ))
            self.assertEqual(r[-1],["Deploy","Run","Ask"][min(range(3),key=lambda i:float(r[5+i]))])
            if q==20:
                self.assertEqual(r[5:8],["60.00","62.00","63.00"])
        self.assertEqual(cases[1][5:8],["65.00","62.00","63.00"])

    def test_guide(self):
        ix = [r["page"] for r in self.sheets]
        self.assertEqual(ix,list(range(1, len(ix)+1)))
        anchors = re.findall(r'<a id="s-([^"]+)"></a>', self.markdown)
        self.assertEqual(anchors, list(self.index))
        pages = []
        for block in self.index["guide"]["blocks"]:
            for key, start, end, label, _ in block.get("rows", []):
                self.assertEqual(self.index[key]["page"], start)
                self.assertIn("](#s-"+key+")",self.markdown)
                for n in range(start,end+1):
                    self.assertEqual(self.sheets[n-1]["label"], label)
                    pages.append(n)
        self.assertEqual(ix[1:],pages)

    def test_archive_counts(self):
        v = read("../astra/audit.json")["v1"]
        skipped = sum(n for k,n in v["statuses"].items() if k.endswith("_skipped"))
        self.assertEqual(skipped, v["explicit_zero_attempts"])
        self.assertEqual(v["planned"],sum(v["statuses"].values()))
        self.assertEqual(v["planned"] - skipped,1929)
        self.assertEqual(v["attempt_field_sum"],1929+6)
        self.assertEqual(v["legacy_attempt_fallback"],v["attempt_field_sum"] + skipped)
        self.assertIn("2,592 final rows include 663 skips", self.markdown)
        self.assertIn("6 retry increments bring the sum of attempt indices to 1,935", self.markdown)
        self.assertIn("producing 2,598", self.markdown)
        h = read("../astra/stat.json")
        curves = [h["realized_cards"]["overall"][f"current{q}"]["agree_histories"] for q in (10,50,90)]
        self.assertEqual(curves,[0,28,55])
        self.assertIn("0, 28 and 55 of 64 histories", self.markdown)
        self.assertIn("equal request odds given the start before the display", self.markdown)
        for row,n,same in zip(self.table("selection"),(64,9,38),(32,3,32)):
            self.assertEqual(sum(map(int,row[5:])),n)
            self.assertEqual(list(map(int,row[3:5])),[n,same])
            self.assertAlmostEqual(float(row[1])*64,float(row[2]))

    def test_balance(self):
        widths = self.table("width")
        self.assertEqual(sum(int(r[-1].replace(",","")) for r in widths),52316)
        for row in widths:
            self.assertEqual(2*int(row[3]),int(row[4]))
        for a,b,c,d in zip(self.table("cycle"),self.table("cycle",1),self.table("cycle",2),
                           self.table("cycle-pairs"),strict=True):
            valid,matches,low,high,keep,expected = map(int,a[1:])
            self.assertEqual(matches,320+high-low)
            self.assertEqual(expected,4*valid+2*matches)
            self.assertEqual(matches,sum(map(int,b[1:5])))
            self.assertEqual(list(map(int,c[1:])),[128,128,0,128,128])
            self.assertEqual(int(d[5]),matches-320)
            self.assertEqual(int(d[4]),0)
        self.assertEqual([int(r[1]) for r in self.table("cycle-fit")[:5]],
                         [320,384,384,448,448])

    def test_pairing(self):
        for x,y in zip(self.table("panel"),self.table("contexts")):
            self.assertEqual(x[:2], y[:2])
            self.assertEqual(int(x[2]), 480+int(x[4])-int(x[3]))
            self.assertEqual(int(x[2]), sum(map(int,y[2:6])))
            self.assertEqual(int(x[2]), int(y[6])+int(y[7]))
            omitted = [int(x[2])-int(v) for v in y[2:6]]
            self.assertEqual(y[-1],f"{min(omitted)}–{max(omitted)}")
        for p in self.table("producer"):
            self.assertEqual(int(p[7].replace("−","-")),int(p[4])-int(p[3])+int(p[5])-int(p[6]))
        for p in self.table("producer",1):
            self.assertEqual(int(p[2])+int(p[3]), int(p[4])+int(p[5]))
            self.assertEqual(int(p[4])-int(p[5]),int(p[6].replace("−","-")))

    def test_fixed_projections(self):
        self.assertEqual(self.table("depths")[6],["7","16","16","50","50","4"])
        self.assertEqual(self.table("depths")[5],["6","12","12","30","30","4"])

    def test_action_costs(self):
        self.assertEqual([row[1:] for row in self.table("asking")[:2]],
                         [["120","200","30"],["160","120","38"]])
        self.assertEqual(self.table("withhold")[2][1:],["62.5 / 37.5","72.7 / 47.7"])

    def test_price_cues(self):
        self.assertEqual([row[1:] for row in self.table("pricecue")],
                         [["460","720"],["480","720"],["480","960"]])
        self.assertEqual([row[1:] for row in self.table("pricecue",1)],
                         [["0","720","720","720"],["48","720","720","816"],["96","720","720","912"]])

    def test_inventory(self):
        observed = [sum(int(n) for row in self.table("exposure") for n in row[i].split(" + "))
                    for i in range(1,6)]
        self.assertEqual(observed,[63,108,680,97,26])
        rows = self.table("faults")
        self.assertEqual([sum(int(r[k]) for r in rows[:-1]) for k in range(1,6)],
                         list(map(int,rows[-1][1:])))
        self.assertEqual(sum(int(x[-1])>0 for x in rows[:-1]),9)

    def test_mass(self):
        for row in self.table("delivery"):
            self.assertEqual(int(row[3]), 2*int(row[4]))
        self.assertEqual(sum(int(row[3]) for row in self.table("delivery")),720)
        for row in self.table("mass"):
            self.assertEqual(int(row[1])+int(row[2]),2*int(row[3]))

    def test_design_margins(self):
        from fractions import Fraction
        from math import comb
        for n, error, any_size, uniform, balanced, both in self.table("size"):
            k = int(n)
            wrong = sum(Fraction(comb(4,j)*comb(6,k-j),2 if 2*j == k else 1)
                        for j in range((k+1)//2,5) if 0 <= k-j <= 6)
            self.assertEqual(wrong/comb(10,k),Fraction(error))
            self.assertLessEqual(int(any_size),min(int(uniform),int(balanced)))
            self.assertGreaterEqual(int(both),max(int(uniform),int(balanced)))
        from ..depth.design import schedules, fixed_losses, adaptive
        for row, hist in zip(self.table("adaptive"),schedules().values(),strict=True):
            self.assertEqual(list(map(int,row[1:])),[
                len(hist),sum(hist.values()),min(fixed_losses(hist,5)),adaptive(hist,5),adaptive(hist,6)])
        means = self.table("average")
        def avg(column):
            return sum(int(r[column])*Fraction(r[3]) for r in means)/420
        self.assertEqual(avg(1),4)
        self.assertEqual(avg(2),Fraction(143,695))

    def test_bad_shape(self):
        p = Sheet("x","audit","Example","Lead",["Makefile","replay.py"])
        with self.assertRaises(ValueError):
            p.table("Bad",["a","b"],[(1,)])
        with self.assertRaises(ValueError):
            p.record(1)

    def test_priced_decisions(self):
        questions = self.table("query-choices")
        offer = self.table("query-design")
        self.assertEqual([row[-2] for row in offer], ["120","160","120","0","0"])
        self.assertEqual([row[-1] for row in offer], ["22.0","12.4","22.0","30.0","30.0"])
        self.assertEqual([int(questions[i][6]) for i in (2,7)], [101,113])
        self.assertEqual([int(questions[i][3]) for i in (4,9)], [150,158])
        for item in questions:
            self.assertEqual(sum(map(int,item[2:6])), 200)
        for a,b in zip(questions, self.table("query-paths"), strict=True):
            self.assertEqual(a[:2], b[:2])
            self.assertEqual(int(a[3])+int(a[4]), int(b[2]))
            self.assertEqual(int(b[-2])+int(b[-3]), int(b[-1]))

    def test_matched_workload(self):
        from fractions import Fraction as F
        z = self.table("question-value")
        for a,b in zip(z[::2], z[1::2]):
            self.assertEqual(a[2], b[2])
            self.assertEqual(a[5], b[5])
            self.assertLess(F(b[6]), 0)
            self.assertGreater(F(a[6]), 0)
        for line in z:
            self.assertEqual(F(line[3])+F(line[4])-F(line[5]), F(line[6]))
        projects = self.table("question-value", 1)
        self.assertEqual(len(projects), 10)
        for i,line in enumerate(z,1):
            vals = [F(row[i]) for row in projects]
            self.assertEqual(sum(vals)/len(vals), F(line[6]))
            self.assertTrue(all(x*F(line[6]) > 0 for x in vals))
        self.assertEqual([line[-1] for line in self.table("query-consistency",1)], ["304","347"])
