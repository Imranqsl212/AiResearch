"""Check realized work and control masses at each presentation position."""
from collections import Counter,defaultdict
from hashlib import shake_256
from itertools import combinations,product
import unittest
if __package__:
    from . import draw
else:
    import draw


def margins(group):
    left,right = [],[]
    for col in zip(*group,strict=True):
        left.append(sum(-25 if x is None else x for x in col))
        right.append(sum(-25 if x is None else 10-x for x in col))
    return left,right


def groups(orders,bits):
    result = defaultdict(list)
    for (pool,s,z),row in orders.items():
        if sorted(row)!=sorted(draw.ARMS):
            raise ValueError("incorrect presentations")
        layout = bits[pool]
        b = int(layout[0])
        work = [None if v=="masked" else int(v[3:]) if s==z else 10-int(v[3:]) for v in row]
        for name in [("all",),("pair",s,z),("relation",s==z),("letters",s^b,z^b),
                     ("indices",s,z,b),("layout",layout,s,z)]:
            result[name].append(work)
    return result


def roster(j,tape):
    return [(str(i),0,0,0,lab) for i,lab in enumerate(draw.layouts(j,tape))]


class Positions(unittest.TestCase):
    def bound(self,a,b,n):
        r = n%6
        for endpoint in (a,b):
            self.assertEqual(sum(endpoint),0)
            self.assertEqual(sum(max(0,x) for x in endpoint),5*r*(6-r))

    def test_positions(self):
        for j in [*range(2,196,2),480,4124,4200]:
            t = draw.Tape(shake_256(f"order-{j}".encode()).digest(800000))
            slots = roster(j,t)
            bits = {r[0]:r[4] for r in slots}
            orders = draw.primary_orders(slots,t)
            self.assertEqual(len(orders),4*j)
            for key,rows in groups(orders,bits).items():
                with self.subTest(j=j,key=key):
                    n = len(rows)
                    self.bound(*margins(rows),n)
                    for col in zip(*rows,strict=True):
                        counts = Counter(col)
                        self.assertTrue(all(n//6<=counts[u]<=(n+5)//6 for u in (1,4,5,6,9,None)))

    def test_subsets(self):
        wheel = [None,1,4,5,6,9]
        for n in range(1,7):
            for ids in combinations(range(6),n):
                rows = [wheel[i:]+wheel[:i] for i in ids]
                a,b = margins(rows)
                self.bound(a,b,n)
                points = [(sum(x for x,p in zip(a,policy) if p=="S"),
                           sum(y for y,p in zip(b,policy) if p=="D"))
                          for policy in product("SD-",repeat=6)]
                self.assertEqual(max(max(abs(x),abs(y)) for x,y in points),5*n*(6-n))

    def test_live_order_construction(self):
        # No service or actual project. Exercise both scheduling phases on
        # synthetic rosters and protect against bypassing primary_orders().
        for j in (12,42,72,96,480):
            t = draw.Tape(shake_256(f"synthetic-{j}".encode()).digest(200000))
            slots = roster(j,t)
            jobs = list(draw.assignments(slots,t))
            self.assertEqual(len(jobs),32*j)
            self.assertEqual(len(set(jobs)),len(jobs))
            orders = defaultdict(list)
            for stage,pool,_,_,_,_,s,z,v in jobs[:24*j]:
                self.assertEqual(stage,"primary")
                orders[pool,s,z].append(v)
            self.assertEqual(len(orders),4*j)
            for g in groups(orders,{r[0]:r[4] for r in slots}).values():
                self.bound(*margins(g),len(g))
            self.assertTrue(all(job[0]=="confirmation" for job in jobs[24*j:]))


if __name__=="__main__":
    unittest.main()
