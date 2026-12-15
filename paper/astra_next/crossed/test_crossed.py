"""No model executions. Structural and known-predictor tests for the crossing."""
from collections import Counter
from copy import deepcopy
import json
import unittest
from .plan import plan,verify,bundle,contexts,schedule,N,BLOCK,ARMS,NAMES,log,neutral
from .score import metrics,observation,summary,paired


def oracle(m):
    n = [m["iris"],m["opal"]][m["current"]]
    return m["producer"] ^ int(n==1) if n else m['start']


def simulate(requests,fn=oracle):
    out = []
    for item in requests:
        m = item['meta']
        mode = fn(m)
        action = m["labels"][mode] if mode is not None else "C"
        out.append(observation(item,dict(response=json.dumps({"answer":action}),finish="stop",input_tokens=151)))
    return out


class TestCrossed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = bundle(contexts()[0])
        cls.one = list(cls.table.values())

    def test_design(self):
        t,g = plan('t',audit=True),plan('g')
        self.assertEqual(len(t),N)
        self.assertEqual(set(r['prompt'] for r in t),set(r['prompt'] for r in g))
        self.assertNotEqual(t,g)
        self.assertEqual(Counter(w for _,w in schedule()[::2]),{"crossed_g":8,"crossed_t":8})
        self.assertEqual(len({(r['meta']['task'],r['meta']['producer'],r['meta']['start']) for r in t}),16)
        results = summary(simulate(g))
        self.assertEqual(results['all']['by_view']['raw']['name_conflict']['net'],256)
        self.assertEqual(results['all']['by_view']['raw']['active']['net'],512)
        self.assertEqual(results['by_start']['follow_to_switch']['counts']['raw']['valid'],512)
        self.assertEqual(results['by_task']['C50']['counts']['neutral']['n'],64)
        self.assertEqual(len(neutral(250).encode()),250)
        self.assertFalse(any(s!=s.strip() for s in neutral(250).splitlines()))

    def test_permutations_and_layout(self):
        first = list(self.table)
        self.assertEqual(len(self.table),224)
        for name in NAMES:
            for count in (1,9):
                self.assertNotEqual(log(name,count,'raw'),log(name,count,'reordered'))
        for prefix in {(a,b) for a,b,*_ in first}:
            m = self.table[(*prefix,0,0,'raw',1,1)]
            output = m["prompt"].split("Today Iris")[0]
            self.assertEqual(int(m["meta"]["labels"]=="BA"),prefix[0])
            a,b = m['meta']['labels'][::(-1 if prefix[1] else 1)]
            self.assertLess(output.index("Mode "+a),output.index("Mode "+b))

    def test_corruption(self):
        for fragment in ("Today Iris","Iris executed:","Input:"):
            bad = deepcopy(self.table)
            entry = bad[0,0,0,0,'raw',1,1]
            entry['prompt'] = entry['prompt'].replace(fragment,"X"*len(fragment))
            with self.assertRaises(ValueError):
                verify(bad)

    def test_optimal(self):
        res = metrics(simulate(self.one))
        for arm in ARMS:
            a,b = res["counts"][arm], res["by_view"][arm]
            self.assertEqual((a["matches"],a["n"],a["expected_tenths"]),(64,64,576))
            self.assertEqual(b["all_eight"]["perfect"],8)
            self.assertEqual(b["name_conflict"]["gain"],16)
            self.assertEqual(b["active"]["net"],32)
            self.assertEqual(b["other"]["net"],0)
            self.assertEqual(b["name_agreement"]["gain"],0)
        self.assertEqual(res["counts"]["short"]["expected_tenths"],80)
        self.assertEqual(res["paired_correct"]["reordered"]["both"],64)

    def test_position_and_identity(self):
        for fn in (lambda m:m["start"],lambda m:m["producer"],lambda m:m["labels"].index("A"),
                   lambda m:m["order"]):
            res = metrics(simulate(self.one,fn))
            self.assertEqual(res['counts']['raw']['matches'],32)
            self.assertEqual(res['by_view']['raw']['name_conflict']['net'],0)
        # Reading only one named runner succeeds whenever both agree and also
        # on half the conflicts. That is 75%, despite zero caller sensitivity.
        res = metrics(simulate(self.one,lambda m:m['producer']^int(m["iris"]==1)))
        self.assertEqual(res["counts"]["raw"]["matches"],48)
        self.assertEqual(res["by_view"]["raw"]["name_conflict"]["net"],0)
        self.assertEqual(res["by_view"]["raw"]["active"]["net"],16)
        self.assertEqual(res["by_view"]["raw"]["other"]["net"],16)
        res = metrics(simulate(self.one,lambda m:oracle({**m,'current':1-m['current']})))
        self.assertEqual(res['by_view']['raw']['name_conflict']['net'],-16)
        self.assertEqual(res['by_view']['raw']['active']['net'],0)
        self.assertEqual(res['by_view']['raw']['other']['net'],32)
        res = metrics(simulate(self.one,lambda m:m['labels'].index("B")))
        self.assertEqual(sum(res["by_view"]["raw"]["swap"][x] for x in ['gain','loss']),32)

    def test_factorial_identity(self):
        # Enumerate every deterministic response table on a single eight-row stratum.
        for response in range(256):
            def rule(m):
                j = 4*m['current']+2*(m['iris']==9)+(m['opal']==9)
                return m['producer'] ^ ((response>>j)&1)
            s = metrics(simulate(self.one,rule))
            r = s['by_view']['raw']
            self.assertEqual(r['active']['net']-r['other']['net'],2*r['name_conflict']['net'])
            if response%16 == response//16:
                self.assertLessEqual(s['counts']['raw']['matches'],48)

    def test_invalid(self):
        res = metrics(simulate(self.one,lambda m:None))
        self.assertEqual(res['counts']['raw']['matches'],0)
        self.assertEqual(res['counts']['raw']['expected_tenths'],0)
        z = res['by_view']['raw']['name_conflict']
        self.assertEqual((z['unknown'],z['lower'],z['upper']),(16,-16,16))
        for x,y,z in [(1,None,(-1,0)),(0,None,(0,1)),(None,0,(-1,0)),(None,1,(0,1))]:
            counts = paired([(dict(follow=x,input_tokens=1),dict(follow=y,input_tokens=1))])
            self.assertEqual((counts['lower'],counts['upper']),z)

    def test_wrong_roster(self):
        rows = simulate(self.one)
        with self.assertRaises(ValueError):
            metrics(rows[:-1])
        with self.assertRaises(ValueError):
            metrics(rows[:-1]+[rows[0]])


if __name__=="__main__":
    unittest.main()
