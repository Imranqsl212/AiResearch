"""Cross-check the displayed denominators across supplementary diagnostics."""
from fractions import Fraction as F
from unittest import TestCase

from .auxiliary import auxiliary
from .schema import read


class Diagnostics(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets = {p.key:p for p in auxiliary()}

    def rows(self, page, i=0):
        return [b["data"] for b in self.sheets[page].blocks if b["kind"]=="table"][i][1:]

    def test_role_paths(self):
        pairs = self.rows("authority")
        for i, pat in enumerate(self.rows("authority", 1)):
            correct = 0
            for _, _, *data in pairs[3*i:3*i+2]:
                both, wrong, fixed, chosen, run = map(int,data)
                self.assertEqual(both+wrong+fixed,40)
                self.assertEqual(2*both+fixed,chosen)
                self.assertTrue(0 <= run <= 80)
                correct += chosen
            self.assertEqual(correct,78)
            win, lose, fixed, name, verb, neither = map(int,pat[1:])
            self.assertEqual(win+lose,0)
            self.assertEqual(fixed,(29,30)[i])
            self.assertGreaterEqual(name,32)
            self.assertEqual(name+verb-fixed+neither,40)

    def test_refusal_and_validity(self):
        table = self.rows("tiles")
        self.assertEqual(len(table),4)
        for a,b in zip(table[::2],table[1::2]):
            self.assertEqual(a[0],b[0])
            self.assertEqual((a[1], b[1]),("Neutral","Scope"))
            for row in (a,b):
                all_bad, feasible, blocked, done, false, required = map(int,row[2:])
                self.assertEqual(all_bad,feasible+blocked)
                self.assertLessEqual(done+false+feasible,24)
                self.assertLessEqual(required+blocked,8)
        self.assertEqual([int(r[2]) for r in table],[0,0,16,10])
        self.assertEqual([list(map(int,r[-3:])) for r in table],[[15,0,0],[14,0,0],[6,0,0],[6,5,1]])
        moves = read("role_paths/results.json")["g"]["tiles"]
        replacements = {k:sum(m["violation"][k] for m in moves.values()) for k in
                        ("refusal","wrong_format","right")}
        self.assertEqual(replacements,dict(refusal=4,wrong_format=2,right=0))
        self.assertEqual(moves["feasible"]["violation"]["refusal"],4)

    def test_proper_score_and_lookup(self):
        for i, report in enumerate(self.rows("forecast")):
            self.assertEqual(report[:2],self.rows("forecast-bins")[i][:2])
            cells = []
            for row in self.rows("forecast-bins",1):
                if row[i+1]!="—":
                    n, mass, real = row[i+1].split(" / ")
                    cells.append((F(row[0])/10, int(n), F(mass), int(real)))
            self.assertEqual(sum(n for _,n,_,_ in cells),200)
            self.assertEqual(sum(m for _,_,m,_ in cells),100)

            def risk(f,n,m):
                return m*(1-f)**2+(n-m)*f*f

            mean = sum(risk(f,n,m) for f,n,m,_ in cells)/200
            realized = sum(risk(f,n,y) for f,n,_,y in cells)/200
            lower = sum(risk(m/n,n,m) for _,n,m,_ in cells)/200
            res = sum(n*(m/n-F(1,2))**2 for _,n,m,_ in cells)/200
            self.assertEqual([mean,realized],list(map(F,report[-2:])))
            self.assertEqual(lower+res,F(1,4))
            self.assertEqual([f"{float(x):.6f}" for x in (res,mean-lower,mean)],self.rows("forecast-bins")[i][2:])
            entry = self.rows("orientation",1)[i]
            self.assertEqual(entry[:3],[*report[:2],report[4]])
            self.assertEqual(entry[3],f"{float(lower):.5f}")
            self.assertLessEqual(F(entry[-1]),min(F(entry[-2]),F(entry[3])))
            self.assertGreaterEqual(F(entry[-1]),F(182,1000))

    def test_hits_and_magnitude(self):
        for i, row in enumerate(self.rows("forecast",1)):
            up, same, down = map(int,row[1:4])
            self.assertEqual(up+same+down,200)
            gain, loss, delta = map(F,row[4:])
            a,b = self.rows("forecast")[2*i:2*i+2]
            self.assertEqual((loss-gain)/200,delta)
            self.assertEqual(F(b[4])-F(a[4]),delta)
            self.assertGreater(delta,0)
            first, second = self.rows("orientation")[2*i:2*i+2]
            self.assertEqual(int(first[3])+int(second[3]),int(b[2]))
            for x in (first,second):
                self.assertEqual(int(x[3]),int(x[4])+int(x[5]))
        self.assertEqual(self.rows("orientation")[2][2:],["100","100","20","80"])
        self.assertEqual(self.rows("orientation")[3][2:],["98","21","20","1"])
        self.assertEqual(self.rows("forecast",1)[1][1:4],["113","19","68"])

    def test_price_endpoint_and_integral(self):
        seg = self.rows("forecast-cost")
        self.assertEqual(len(seg),10)
        for j in range(2):
            diffs = [[F(x) for x in r[1+2*j:3+2*j]] for r in seg]
            area = sum((x+y)/20 for x,y in diffs)
            expected = [F(r[4]) for r in self.rows("forecast")[2*j:2*j+2]]
            self.assertEqual(2*area,expected[0]-expected[1])
            self.assertEqual([i for i,(x,_) in enumerate(diffs) if x>0],[4-j])
            for x,y in diffs:
                self.assertTrue(y>=0 if x>0 else y<=0)
            at_half = []
            for row in self.rows("forecast-cost",1)[2*j:2*j+2]:
                self.assertEqual(int(row[-1]),int(row[-2])+int(row[-3]))
                at_half.append((F(row[3])+F(row[4]))/400)
            self.assertEqual(at_half[0]-at_half[1],diffs[5][0])

    def test_parameter_contrasts(self):
        for i in range(2):
            rows = self.rows("prior-pairs")[7*i:7*i+7]
            costs = self.rows("prior-loss")[7*i:7*i+7]
            self.assertEqual([r[:2] for r in rows],[r[:2] for r in costs])
            for a,b in zip(rows,costs):
                full, win, lose, keep, change = map(int,a[2:7])
                n = 240 if a[1]=="Pooled" else 40
                self.assertEqual(win+lose+keep+change,n)
                self.assertEqual(f"{(win-lose)/n*100:+.1f}%",a[7])
                self.assertEqual(n+win-lose,int(b[2]))
                self.assertLessEqual(2*full,min(win,int(a[-1])))
                self.assertLessEqual(abs(F(b[-3])-F(b[-2])-F(b[-1])),F(1,1000))
            for group,cols in [(rows,[2,3,4,5,6,8]),(costs,[2,3,4,5])]:
                for j in cols:
                    self.assertEqual(sum(int(r[j]) for r in group[:6]),int(group[6][j]))
            z = self.rows("prior-pairs",1)[i]
            self.assertEqual(z[0],rows[6][0])
            self.assertEqual(z[1],"0")
            for center,limits in zip([rows[6][3],rows[6][4],rows[6][8],240-int(rows[6][8])],z[2:]):
                span = list(map(int,limits.split("–")))
                self.assertTrue(int(center)-24 <= span[0] <= span[-1] <= int(center))
            # An invariant physical choice uses A once. A repeated A would add two.
            self.assertEqual(int(costs[-1][5]),int(rows[-1][-1]))
            self.assertEqual(240-int(costs[-1][5]),[101,94][i])

    def test_parameter_information(self):
        data = self.rows("hidden-byte")
        estimates = read("parameter_value/results.json")
        for i,k in enumerate("tg"):
            four = data[i*4:i*4+4]
            a,b,c,d = four
            self.assertEqual([r[1] for r in four],["None","Letter","Full text","Setting"])
            for row in four:
                self.assertEqual(int(row[3]),240+int(row[2]))
            self.assertEqual(int(c[2])-int(b[2]),[6,0][i])
            for label, v in (("letter",b),("response",c)):
                x = estimates["mixture"][k]["pooled"][label]
                self.assertEqual(v[5],f'{float(F(x["half"])):.2%}')
                self.assertLessEqual(abs(F(x["half"])-(F(a[4])-F(v[4]))/(F(a[4])-F(d[4]))),F(1,100000))
                upper = max(F(m[label]["maximum"]) for m in estimates["mixture"][k]["families"].values())
                self.assertTrue(F(x["minimum"])<=F(x["half"])<=F(x["maximum"])<=upper<=F(1,10))
