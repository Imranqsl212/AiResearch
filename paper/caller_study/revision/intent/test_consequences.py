from fractions import Fraction as F
from unittest import TestCase
from .consequences import exact_draws, paired

class ConsequenceTests(TestCase):
    def fixture(self,reply="B",condition="stated"):
        example=dict(selected=["left","right"],explicit=["left","right"])
        check=dict(selected=["same","same"],explicit=["same","same"])
        record=dict(letter="A",sequence="32",prompt_sha256="id1",physical="0",flip="0")
        other=dict(record,sequence="46",letter=reply,physical="1" if reply=="B" else "",
                   prompt_sha256="id2")
        rate=-1 if condition=="hidden" else 9
        return (("olmo","P01",condition,"menu"),{(0,0,0,rate,-1):record,(0,1,0,rate,-1):other},
                [example,check]+[example]*8,[dict(native_equal=False,keys_ignored_equal=True)]*10)

    def test_full_movement(self):
        row,trail,_=paired(*self.fixture())
        self.assertEqual(row["masked"],1)
        self.assertEqual(row["introduced10"],9)
        self.assertEqual(row["resolved10"],1)
        self.assertEqual((row["outputs"],row["parsed"],row["content"]),(8,8,0))
        self.assertEqual(trail[0]["prob_request_before"],.9)

    def test_uninformative(self):
        row,_,_=paired(*self.fixture(condition="hidden"))
        self.assertEqual(row["introduced10"],row["resolved10"])
        data=self.fixture()
        data[2][1]=data[2][0]
        row,_,_=paired(*data)
        self.assertEqual(row["masked"],0)
        self.assertEqual(row["switched"],1)

    def test_missing_and_invalid(self):
        for letter,col in (("?","missing"),("X","invalid")):
            row,trail,_=paired(*self.fixture(letter))
            self.assertFalse(trail)
            self.assertEqual(row["valid"],0)
            self.assertEqual(row[col],1)

    def test_exact_bootstrap(self):
        self.assertEqual(exact_draws([F(-1,12)]*30),[F(-1,12)]*2)
