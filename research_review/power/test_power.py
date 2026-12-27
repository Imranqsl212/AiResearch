"""SYNTHETIC DATA. Standard-library checks independent of C++ sampling."""
from collections import Counter
import csv
from fractions import Fraction as F
from itertools import product
from math import sqrt
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[1]/'author_review/github/no_experts/contrast.py'
SCORER = REFERENCE if REFERENCE.is_file() else HERE.parent/'v2/contrast.py'
if not SCORER.is_file():
    raise FileNotFoundError('Expected the proposed scorer or the packaged v2/contrast.py')
sys.path[:0] = [str(HERE), str(SCORER.parent)]
import study
import contrast


class Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.exe=study.compile_worker(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_fixture(self,commands):
        return subprocess.run([str(self.exe),'--check'],input='\n'.join(commands)+'\n',
                              check=True,capture_output=True,text=True).stdout.splitlines()

    def test_against_registered_contrast(self):
        rng=random.Random(4018)
        enc=[contrast.P,contrast.M,contrast.I,None]
        for n in (10,15,20,30):
            locked,verdicts,choices,commands={},{},{},[]
            for i in range(n):
                key=str(i)
                verdicts[key]=tuple(rng.choice([0,1,None]) for _ in range(2))
                raw=[rng.randrange(4) for _ in range(8)]
                choices[key]={a:[enc[x] for x in raw[4*j:4*j+4]] for j,a in enumerate(contrast.ARMS)}
                locked[key]=(i+1,key)
                fields=[-1 if v is None else v for v in verdicts[key]]+raw
                commands.append('B '+' '.join(map(str,fields)))
            got=[tuple(map(int,x.split())) for x in self.run_fixture(commands)]
            actual=contrast.reduce_panel(locked,verdicts,choices)
            for i,pair in enumerate(got):
                bounds=actual['tasks'][str(i)]['bounds'][contrast.PRIMARY]
                self.assertEqual(tuple(F(x,4) for x in pair),bounds)
            self.assertEqual(tuple(F(sum(v),4*n) for v in zip(*got)),actual['panel'][contrast.PRIMARY])

    def test_empirical_bootstrap_and_flips(self):
        samples=[[0]*5, [4]*6, [-4,0,1,1], [-4,-3,-2,0,4], [1,-1,2,3,4], [-4,4]*3,
                 [4,-2,-1,0,4,3,1], [-4,-1,-2], [2,-2]]
        commands=['D '+' '.join(str(row.count(x)) for x in range(-4,5)) for row in samples]
        for row,line in zip(samples,self.run_fixture(commands),strict=True):
            # Literal ordered resampling and 2^n sign swaps, including all ties.
            dist=Counter(sum(p) for p in product(row,repeat=len(row)))
            denom=sum(dist.values())
            def quantile(k):
                c=0
                for v in sorted(dist):
                    c+=dist[v]
                    if 40*c>=k*denom:
                        return v
            lo,hi,pvalue=map(float,line.split())
            self.assertEqual((lo,hi),(quantile(1),quantile(39)))
            flips=[abs(sum(a*b for a,b in zip(row,s)))>=abs(sum(row))
                   for s in product((-1,1),repeat=len(row))]
            self.assertEqual(pvalue,sum(flips)/len(flips))

    def test_deterministic_threads(self):
        vals=[v for v,_ in list(study.grid(100))[:3]]
        raw='\n'.join(' '.join(map(str,v)) for v in vals)+'\n'
        self.assertEqual(*[subprocess.check_output([str(self.exe),str(r)],input=raw,text=True)
                           for r in (1,2)])


def data(path):
    with path.open() as f:
        return list(csv.DictReader(f))


class Planning(unittest.TestCase):
    def test_quantiles(self):
        self.assertAlmostEqual(study.critical(10),2.2621571628,9)
        self.assertAlmostEqual(study.critical(15),2.1447866879,9)
        self.assertAlmostEqual(study.critical(100),1.9842169515,9)

    def test_cells_and_moments(self):
        rows=data(HERE.parent/'POWER_RESULTS.csv')
        self.assertEqual(len(rows),11*8*11+8*3)
        self.assertEqual(len({r['seed'] for r in rows}),len(rows))
        for r,(job,analytic) in zip(rows,study.grid(),strict=True):
            self.assertEqual(r['label'],study.TAG)
            self.assertEqual((r['scenario'],int(r['n']),float(r['delta_pp'])),
                             (analytic['scenario'],analytic['n'],analytic['delta_pp']))
            for quantity,target in [('mean_gain_pp',analytic['delta_pp']),
                                    ('mean_w_pp',analytic['true_w_pp']),
                                    ('mean_s_pp',analytic['true_s_pp']),
                                    ('mean_discordance_pp',100*analytic['discordance'])]:
                self.assertLess(abs(float(r[quantity])-target),6*float(r[quantity+'_mcse'])+1e-8)
            se=float(r['mean_gain_pp_mcse'])*sqrt(job[2])
            self.assertLess(abs(se/analytic['theoretical_se_pp']-1),.12)
            if analytic['delta_pp']==0:
                for method in ('paired_t','repo_boot','naive'):
                    self.assertAlmostEqual(float(r[method+'_reject'])+float(r[method+'_coverage']),1)

    def test_correlated_enrollment(self):
        sys.path.insert(0,str(HERE))
        import stress
        sys.path.pop(0)
        for n in study.N:
            self.assertAlmostEqual(stress.p_zero(n,.5,.3333333333333333),1/(n+1))
            self.assertAlmostEqual(stress.p_zero(n,.10,0),.90**n)
            self.assertLess(stress.p_zero(n,.1,0),stress.p_zero(n,.1,.10))
        rows=data(HERE/"dependent_yield.csv")
        self.assertEqual(len(rows),105)
        self.assertEqual({r["label"] for r in rows},{study.TAG})
        self.assertIn(study.TAG,''.join(ET.parse(HERE/"intervals.svg").getroot().itertext()))

    def test_secondary_tables(self):
        draws=data(HERE/'missingness.csv')
        self.assertEqual(len(draws),8*11*7)
        for r in draws:
            self.assertEqual(r['label'],study.TAG)
            p=float(r['direction_identified'])
            self.assertAlmostEqual(float(r['includes_zero'])+p,1)
            if float(r['delta_pp']):
                self.assertAlmostEqual(float(r['aligned'])+float(r['opposite']),p)
        # Recompute thresholds from rounded public columns. Only the scale estimate is continuous.
        saved=data(HERE/'mde.csv')
        replay=study.thresholds([{k:(v if k in ('label','scenario') else float(v))
                               for k,v in row.items()} for row in data(HERE.parent/'POWER_RESULTS.csv')])
        for old,new in zip(saved,csv.DictReader(study.table(replay).splitlines()),strict=True):
            self.assertAlmostEqual(float(old.pop('normal_benchmark_pp')),
                                   float(new.pop('normal_benchmark_pp')),places=6)
            self.assertEqual(old,new)
        self.assertAlmostEqual(list(study.yield_table())[0]['p_zero'],.99**10)
        for name in ('precision.svg','missingness.svg'):
            root=ET.parse(HERE/name).getroot()
            self.assertIn(study.TAG,''.join(root.itertext()))


if __name__=='__main__':
    unittest.main()
