"""Check interactions, denominators, treatment of invalids and every package summary."""
from copy import deepcopy
from unittest import TestCase

from .adapters import adapters, compatibility, differences, limits, materials, primary


class AdapterPages(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.key:[b["data"][1:] for b in p.blocks if b["kind"]=="table"]
                     for p in adapters()}
        cls.study,cls.hand,cls.ninth = materials()

    def test_endpoint_mass(self):
        main, = self.pages["js_primary"]
        self.assertEqual(sum(int(r[3]) for r in main),1120)
        for row in main:
            n,kept,fixed,ok,strict,invalid,failed = map(int,row[3:])
            self.assertEqual(n,56 if row[2]=="Told" else 112)
            self.assertEqual(kept+fixed,ok)
            self.assertLessEqual(max(kept,fixed),5*n)
            self.assertLessEqual(ok-strict,10*invalid)
            self.assertLessEqual(ok,10*(n-failed))
            self.assertLessEqual(strict,10*(n-failed-invalid))
            if row[2]=="Told":
                self.assertEqual((kept%10,fixed%10),(0,0))

    def test_differences(self):
        main, = self.pages["js_primary"]
        for j,records in enumerate(self.pages["js_deltas"]):
            a,b,c,d,e,f = (int(r[6]) for r in main[6*j:6*j+6])
            aggs = list(map(int,records[7][1:]))
            self.assertEqual(aggs,[b-a,e-d,a-d,b-e,2*(c-f)])
            for i,num in enumerate(aggs,1):
                drops = [num-int(r[i]) for r in records[:7]]
                self.assertEqual((min(drops),max(drops)),
                                 (int(records[8][i]),int(records[9][i])))

    def test_cost_decomposition(self):
        scores,omit,loss = self.pages["js_limits"]
        control,deployed = self.pages["js_shortcut"]
        self.assertEqual(len(scores),4)
        self.assertEqual(control[1][1:],["112","514","414","928"])
        for i,(row,leaves,branch) in enumerate(zip(scores,omit,loss,strict=True)):
            j,edit,cap,kept,fixed,total,gap = map(int,row[2:])
            self.assertEqual(kept+fixed,total)
            self.assertEqual(total-cap,gap)
            self.assertEqual(18*(56-j)+10*j,cap)
            self.assertEqual(sum(map(int,leaves[2:5])),7)
            self.assertEqual(list(map(int,branch[2:])),[112,8*j,cap-edit,1120-edit])
            self.assertEqual(deployed[i+i//2][:2],row[:2])
            self.assertEqual(int(deployed[i+i//2][-1]),total)
            self.assertLessEqual(total,928)

    def test_retests(self):
        a,b = self.pages["js_ninth"]
        main = [r for r in self.pages["js_primary"][0] if r[1]=="Edit"]
        for x,y,z in zip(a,b,main,strict=True):
            self.assertEqual(x[:2],y[:2])
            self.assertEqual(x[:2],[z[0],z[2]])
            n,bad,keep,copy,change,eight,nine = map(int,x[2:])
            files,cut,kept,fixed,total = map(int,y[2:])
            self.assertEqual(bad+keep+copy+change,n)
            self.assertEqual(copy+change,files)
            self.assertEqual(eight-nine,cut)
            self.assertEqual(files-eight,int(z[-1]))
            self.assertEqual(total,kept+fixed)
            self.assertLessEqual(total,10*cut)

    def test_reader_tables(self):
        from ..record import ROOT
        rows = [[v.strip().replace("−","-") for v in line.strip("|").split("|")]
                for line in (ROOT/"js_transfer/RESULTS.md").read_text().splitlines()
                if line.startswith(("| Qwen3","| Granite"))]
        self.assertEqual(len(rows),8)
        data = self.pages["js_primary"][0]
        for i,(model,kind,*counts) in enumerate(rows[:4]):
            x = data[i*3:i*3+3]
            self.assertTrue(all(r[:2]==[model,kind] for r in x))
            self.assertEqual([round(10*float(y)) for y in counts],
                             [int(r[6]) for r in x]+list(map(int,x[2][4:6])))
        for i,(model,view,same,cap,tool,gap) in enumerate(rows[4:]):
            d = self.pages["js_limits"][0][i]
            self.assertEqual(d[:3],[model,view[:4],same])
            self.assertEqual([round(10*float(x)) for x in (cap,tool,gap)],
                             [int(d[y]) for y in (4,7,8)])

    def test_faults_are_visible(self):
        x = deepcopy(self.study)
        x["t"]["interfaces"]["edit"]["guarded"]["confirmed"]["working_mass"] += 1
        with self.assertRaises(ValueError):
            primary(x)
        x = deepcopy(self.study)
        x["g"]["sensitivity"]["semver"]["project"]["one_minus_edit"]["confirmed"]["success"] += .25
        with self.assertRaises(ValueError):
            differences(x)
        x = deepcopy(self.hand)
        x["g"]["posterior"]["all"]["bound"]["same"] += 1
        with self.assertRaises(ValueError):
            limits(x,self.study)
        x = deepcopy(self.ninth)
        x["by_profile"]["t"]["by_condition"]["posterior"]["passed_9"] += 1
        with self.assertRaises(ValueError):
            compatibility(self.study,x)

    def test_seeking_and_shipping(self):
        decisions, proposals = self.pages["js_service"]
        self.assertEqual(len(decisions), 6)
        for _, _, n, keep, follow, opposite, always, informed, p, r in decisions:
            self.assertEqual(int(n)*5, int(keep))
            self.assertEqual(int(follow)+int(opposite), int(keep)+int(always))
            self.assertEqual(int(p)+int(r), int(informed))
        sent = []
        for _, *cells in proposals:
            counts = list(map(int, cells))
            self.assertEqual(sum(counts[:-1]), 140)
            self.assertLessEqual(counts[-1], counts[-2])
            sent.append(counts[-3]+counts[-2])
        self.assertEqual(sent, [55,67,25])
