"""Regression checks for scored, missing and invalid original messages."""
from itertools import chain
import json
import unittest

from .. import analyze, design, endpoints
from ..kaggle import audit
from .bridge import summarize


class Bridge(unittest.TestCase):
    def test_original_profiles(self):
        # Read the checked Linux receipts, not the scores under comparison.
        raw, failed, _ = audit.receipts()
        self.assertFalse(failed)
        replies = {family: {} for family in design.ABC}
        for job in design.schedule():
            if job.stage not in design.REPEATS:
                group = replies[job.family]
                self.assertNotIn(job.item.uid, group)
                group[job.item.uid] = endpoints.reply(job.item, raw[job.key])
        original = json.loads((analyze.OUTPUT/"summary.json").read_bytes())["profiles"]
        deployment = []
        for family, letters in replies.items():
            with self.subTest(family=family):
                self.assertEqual(len(letters), 4528)
                result = summarize(letters)
                json.dumps(result, allow_nan=False)
                for task in ("release", "transfer_first", "transfer_full", "routing", "bridge"):
                    self.assertEqual(result[task], original[family][task], task)
                for panel, records in result["deployment"].items():
                    deployment.extend(dict(family=family, panel=panel, **r) for r in records)
        self.assertEqual(analyze.csv_content(deployment), (analyze.OUTPUT/"deployment.csv").read_bytes())

    def test_oracle(self):
        replies = {}
        for item in chain(design.releases(), design.transfers(), design.routing()):
            target, _ = endpoints.classify(item, None)
            replies[item.uid] = (target or "A")[0]  # mask has no preferred answer
        result = summarize(replies)
        self.assertTrue(result["release"]["passes"])
        self.assertFalse(result["release"]["supports"])  # no order versus inference gap
        self.assertEqual(result["release"]["scores"]["inference_four"], 60)
        self.assertTrue(result["transfer_first"]["passes"])
        self.assertTrue(result["transfer_full"]["passes"])
        self.assertEqual(result["transfer_full"]["changes"]["both"], 384)
        self.assertTrue(result["routing"]["fresh"]["passes"])
        self.assertEqual(result["routing_blocks"]["both"], 64)
        for arm in result["routing"]["fresh"]["loss"].values():
            self.assertEqual(arm["strict_hits"], 384)
            self.assertEqual(arm["optimal"], 672)

    def test_absence_and_invalidity(self):
        item = next(x for x in design.releases() if x.arm == "keep")
        result = summarize({item.uid: None})
        self.assertEqual(result["coverage"]["R"],
                         dict(assigned=600, received=1, usable=0, invalid=1, missing=599))
        self.assertEqual(result["release"]["bounds"]["maxima"]["keep"], 119)
        self.assertEqual(result["transfer_full"]["changes"]["unusable"], 384)
        self.assertIsNone(result["routing"]["fresh"]["paired_gain"])
        self.assertEqual(result["routing"]["fresh"]["possible_gain"],
                         dict(minimum=-1, maximum=1))
        self.assertFalse(result["routing"]["fresh"]["primary_complete"])

    def test_reject_unknown_id_or_disallowed_choice(self):
        uid = next(design.releases()).uid
        for replies in ({"unknown": "A"}, {uid: "Q"}, {uid: ""}, {uid: "AB"}):
            with self.assertRaises(ValueError):
                summarize(replies)
