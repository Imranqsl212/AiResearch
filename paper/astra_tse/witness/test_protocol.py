"""Artificial counterexamples for the buffer experiment. No dependency code."""
from copy import deepcopy
from unittest import TestCase

from paper.astra_next.record import obj_hash
from .plan import expected,task
from .score import score


class Protocol(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design,cls.rows = expected()
        cls.pairs = []
        link = obj_hash(cls.design)
        for row in cls.rows:
            probe,route,choice = row["probe"],row["route"],row["choice"]
            start = dict(utc="2026-01-01T00:00:00+00:00",task=row,previous=link,
                         request=obj_hash(task(row)))
            flag = (row["side"]=="new")!=row["edit"] if choice is None else bool(choice)
            binary = ("920102","9201a132","9201c40132" if flag else "9201a132")[probe]
            call = dict(probe=probe,choice=choice,route=route,python_packer=True,
                        seen=[[route,"bool",str(flag)]],observation=["ok","bytes",binary])
            reply = dict(start=obj_hash(start),utc=start["utc"],call=call,
                         usage=dict(cpu=.01,wall=.05,peak_kib=1000))
            cls.pairs.append([start,reply])
            link = obj_hash(reply)

    def assess(self,pairs):
        return score(self.design,self.rows,pairs)

    def test_predicted_case(self):
        data,obs,tests = self.assess(self.pairs)
        self.assertEqual((72,54,72,[]),(len(obs),len(tests),data["usable"],data["format_disagreements"]))
        for name,row in data["comparisons"].items():
            if name in ("omit-True","omit-False","False-omit","True-omit"):
                self.assertEqual(row["detections"],["new/bytes","old/bytes"])
            else:
                self.assertEqual(row["detections"],[])

    def test_suspension(self):
        a,b = self.pairs[0]
        summary,obs,table = self.assess([[a,None]])
        self.assertEqual((len(obs),summary["unresolved"]),(0,1))
        self.assertTrue(all(r["detects"] is None for r in table))
        with self.assertRaisesRegex(ValueError,"unresolved"):
            self.assess([[a,None],[a,b]])

    def test_repeat_or_wrong_bytes(self):
        with self.assertRaisesRegex(ValueError,"task"):
            self.assess(self.pairs[:2]+self.pairs[1:2])
        pairs = deepcopy(self.pairs)
        pairs[0][1]["call"]["observation"][2] = "00"
        with self.assertRaisesRegex(ValueError,"predecessor"):
            self.assess(pairs)
        data,obs,_ = self.assess(pairs[:1])
        self.assertEqual(data["format_disagreements"],[1])
        self.assertEqual(obs[0]["observed"],"00")

    def test_wrong_operand_or_type(self):
        pairs = deepcopy(self.pairs[:1])
        call = pairs[0][1]["call"]
        call["seen"][0][0] = "packb"
        self.assertEqual(self.assess(pairs)[0]["unavailable"],[1])
        call["seen"] = [["buffer","int","0"]]
        self.assertEqual(self.assess(pairs)[0]["usable"],0)
        call["choice"] = True
        with self.assertRaisesRegex(ValueError,"wrong operand"):
            self.assess(pairs)
