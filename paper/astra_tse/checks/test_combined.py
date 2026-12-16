"""Exhaust both task orientations, labeling changes and binary response vectors."""
from itertools import product
from unittest import TestCase

from ..analysis.archive import Answer, Block
from ..analysis.combined import ARMS, KEYS, TIE_DISPLAY, TIE_OTHER, grade, row, summarize
from .combined import maximize


def fixture(task,base,shown,first,second):
    b = Block("pick_mock","local",base,shown,{}, {})
    for action,word in enumerate((first,second)):
        arm, = [a for a in ARMS[task] if b.target(a) == (action ^ shown)]
        for f,x in zip((shown,1-shown),word,strict=True):
            value = f ^ (x=="B")
            b.answers[f,arm] = Answer('"'+x+'"',value,value,"stop",1,"",1)
    return b


class Combined(TestCase):
    def test_each_possible_letter_pattern(self):
        for task,base,shown,x,y in product(ARMS,(0,1),(0,1),KEYS,KEYS):
            rec = row(fixture(task,base,shown,x,y),task)
            self.assertEqual([rec["display_letters"],rec["other_letters"]],[x,y])
            tally = lambda w: int(w[0]=="A")+int(w[1]=="B")
            count = (tally(x),tally(y))
            self.assertEqual(rec["text"],x!=y)
            self.assertEqual(rec["parsed"],x!=y)
            self.assertEqual(rec["votes"],count[0]!=count[1])
            report = summarize(task,[rec])
            self.assertEqual(report["fitted"]["votes"]["hits"], maximize(count))
            self.assertEqual(report["fitted"]["text"]["hits"], maximize((x,y)))
            rules = report["shared"]["rules"]
            for tie,threshold in [(TIE_DISPLAY,1),(TIE_OTHER,2)]:
                self.assertEqual(rules[tie]["hits"],int(count[0]>=threshold)+int(count[1]<threshold))
            self.assertEqual(len(rules),16)
            self.assertEqual(report["shared"]["all_best"]["complete"]["max"],x!=y)

    def test_perfect_B_target_implies_zero_agreed_errors(self):
        cases = [row(fixture("direct",0,1,x,y),"direct") for x in ("AB","BB") for y in ("BA","BB")]
        table = summarize("direct",cases)["shared"]
        self.assertEqual(table["label_hits"]["B"],8)
        self.assertEqual(table["agreed_correct"],4)
        self.assertEqual(table["agreed_wrong"],0)

    def test_rule_can_reverse_on_the_next_case(self):
        cases = [row(fixture("evidence",0,1,x,y),"evidence") for x,y in (("AB","BB"),("BB","AB"))]
        table = summarize("evidence",cases)
        self.assertEqual(table["fitted"]["text"]["mean_pct"],90)
        self.assertEqual(table["shared"]["all_best"]["hits"]["max"],2)
        self.assertEqual(table["shared"]["all_best"]["complete"]["max"],1)

    def test_rejections_can_discard_a_distinction(self):
        b = fixture("evidence",1,0,"AA","BB")
        b.code = "literal"
        for slot,a in b.answers.items():
            b.answers[slot] = Answer(a.raw,-1,-1,a.end,a.tokens,a.trial,a.position)
        r = row(b,"evidence")
        self.assertEqual([r[k] for k in ("text","parsed","votes")],[1,0,0])

    def test_uninterpretable_letter_and_invalid_score(self):
        b = fixture("direct",0,1,"BB","AA")
        b.answers[1,"keep"] = Answer("bad",-1,-1,"",1,"",1)
        with self.assertRaises(ValueError):
            row(b,"direct")
        with self.assertRaises(ValueError):
            grade("evidence",2,4,1)
