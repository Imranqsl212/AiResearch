from unittest import TestCase
from .schedule import grid
from .stability import compare,comparisons,placement,ordered_pair

class LayoutTests(TestCase):
    def setUp(self):
        self.q=[x for x in grid("P01",False) if x.arm in ("posterior","stated")]
        self.oracle={r:r.letter(r.truth()) for r in self.q}

    def test_vote_order(self):
        rows=[r for r in self.q if r.arm=="posterior"]
        perfect=placement(rows,self.oracle)
        self.assertEqual((perfect["n"],perfect["first_menu"],perfect["first_row"],
                          perfect["target_A"],perfect["correct"]),(32,16,16,16,32))
        order=placement(rows,{r:r.letter(r.first) for r in rows})
        self.assertEqual((order["first_menu"],order["first_row"],order["correct"]),(16,32,16))

    def test_row_direction_is_physical(self):
        first={r:r.letter(r.first) for r in self.q if r.arm=="posterior"}
        second={r:r.letter(1-r.first) for r in first}
        same={r:r.letter(1) for r in first}
        for r in first:
            if r.first:
                with self.assertRaises(ValueError):
                    ordered_pair(r,first)
                continue
            self.assertEqual(ordered_pair(r,first),(0,1))
            self.assertEqual(ordered_pair(r,second),(1,0))
            self.assertEqual(ordered_pair(r,same),(1,1))
            with self.assertRaises(ValueError):
                ordered_pair(r,{**first,r:"X"})

    def test_equal_display_groups(self):
        first={r:r.letter(r.truth() if r.first<=0 else 1-r.truth()) for r in self.q}
        table=list(comparisons(["P01"],["a"],dict(a=first)))
        self.assertEqual(len(table),9)
        for obs in table:
            n=16//obs["group_size"]
            self.assertEqual((obs["before"],obs["groups"]),(n,n))
            self.assertEqual(obs["lost"],0 if obs["posterior_first"]=="0" else n)
            self.assertEqual(obs["gained"],0)

    def test_swapped_subgroups(self):
        a=[True,False,False,True,True]
        b=[True,False,True,False,False]
        self.assertEqual(compare(a,b),dict(groups=5,before=3,after=2,gained=1,lost=2,retained=1,neither=1))
        with self.assertRaises(ValueError):
            compare(a,b[:-1])
        with self.assertRaises(ValueError):
            compare(a,[None]+b[1:])
