"""Finite controls for thresholds, group copying, and deliberately broken assumptions."""
from fractions import Fraction as F
from itertools import combinations
import json
from unittest import TestCase

from .proof import choose, count_likelihoods, direct, hidden_pair, optimum, rank, rows
from ..record import ROOT


class OddGroups(TestCase):
    def test_identity(self):
        for m in range(1,34,2):
            for k in range(m+1):
                self.assertEqual(optimum(m,k),count_likelihoods(m,k))
                if k>0 and k%2==0:
                    self.assertEqual(optimum(m,k),optimum(m,k-1))
        for m,k in ((2,1),(3,4),(5,-1)):
            with self.assertRaises(ValueError):
                optimum(m,k)

    def test_agreement_masks_match_schedule(self):
        data = json.loads((ROOT/"balanced_history/schedules.json").read_bytes())
        request = data["requested"]
        order = sorted(range(10),key=request.__getitem__)
        sets = {sum((word[j]==request[j])<<i for i,j in enumerate(order))
                for word in data["blocks"]["cycle40"]}
        self.assertEqual(sets,set(rows(5,(0,3))))
        self.assertEqual(direct(5,list(sets)),[optimum(5,i) for i in range(6)])
        # All one- and three-column majorities are monotone on every exchange.
        for k,wanted in ((1,4),(3,8),(5,20)):
            for mask in choose(5,k):
                for group in (mask,mask<<5):
                    votes = {z:(z&group).bit_count()>k//2 for z in sets}
                    diff = sum(v if z.bit_count()==6 else -v for z,v in votes.items())
                    self.assertEqual(diff,wanted)
                    for x,y in combinations(sets,2):
                        if x&y==x:
                            self.assertLessEqual(votes[x],votes[y])
                        if x&y==y:
                            self.assertLessEqual(votes[y],votes[x])

    def test_wrong_shift(self):
        # With shift three on nine positions, the set {0,3,6} is invariant.
        # Copying those B positions back into A yields a perfect mixed reader.
        observed = sum(1<<i for i in (1,2,4,5,7,8,9,12,15))
        self.assertTrue(all((v&observed).bit_count()*2==v.bit_count()
                            for v in rows(9,(0,3))))
        lo,hi = hidden_pair(observed,9)
        self.assertEqual(lo&observed,hi&observed)
        self.assertNotEqual(lo.bit_count(),hi.bit_count())
        for group in (0,511,511<<9):
            with self.assertRaises(ValueError):
                hidden_pair(group,9)

    def test_rank(self):
        self.assertEqual([rank(m)["rank"] for m in (3,5,7,9)],[2,14,62,242])
