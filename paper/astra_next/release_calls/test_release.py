"""Offline checks of execution records, grade rules and paired client interventions."""
from collections import Counter
from copy import deepcopy
import gzip
import json
from unittest import TestCase

from ..record import obj_hash
from .material import HERE
from .oracle import matches
from .run import read
from .score import study
from .caller import analyze, GRID, REPORT, HOSTS, ALPHABET


class Released(TestCase):
    def test_recount(self):
        d = study(read())
        separate = json.loads((HERE.parent/"default_audit/totals.json").read_bytes())
        for own,other in (("keep","unchanged"),("release","target"),("global","global"),
                          ("local","local"),("tool","tool")):
            self.assertEqual(d["summary"][own+"_pass"],separate[other]["pass"])
            if own!="tool":
                self.assertEqual(d["summary"][own+"_legacy_damage"],separate[other]["omitted_legacy_changes"])
                self.assertEqual(d["summary"][own+"_explicit_damage"],separate[other]["explicit_legacy_changes"])
        self.assertEqual(d["summary"]["tool_supported"],separate["tool"]["available"])
        self.assertEqual(len(d["differences"]),0)
        self.assertEqual([d["all_references"],d["executions"],d["directions"]],[648,3618,12])
        self.assertEqual(separate["global"]["omitted_legacy_returns_to_raises"],13)

    def test_order_denominator_and_values(self):
        for t in range(4):
            data = read()
            rows = data["receipts"]
            if t==0:
                rows.pop()
            if t==1:
                rows[1],rows[2] = rows[2],rows[1]
            if t==2:
                rows[0]["outcomes"][0]={"raises":"TypeError"}
            if t==3:
                rows.append(deepcopy(rows[-1]))
            data["sha256"] = obj_hash(rows)
            with self.assertRaisesRegex(ValueError,"digest"):
                study(data)

    def test_typed_equality(self):
        self.assertTrue(matches({"return":100},{"return":100.0}))
        self.assertFalse(matches({"return":1},{"return":True}))
        self.assertFalse(matches({"return":{"a":1}},{"return":{"a":True}}))
        self.assertFalse(matches({"raises":"X"},{"return":"X"}))

    def test_internal_argument(self):
        rows = json.loads(gzip.decompress(GRID.read_bytes()))
        d = analyze(rows)
        self.assertEqual(d,json.loads(REPORT.read_bytes()))
        self.assertEqual([d["passing"],d["programs"],sum(d["totals"].values())],[12,24,13008])
        grouped = Counter()
        conflicts = sum(a!=b and a.lower()==b.lower() for a in ALPHABET for b in ALPHABET)
        self.assertEqual(conflicts,10)
        for row in d["table"]:
            x,y,h = row["lookup"],row["merge"],row["helper"]
            risk = x if h is None else h
            multiplier = 1 if y else 2
            self.assertEqual(row["misses"],{} if not risk else
                             {"direct":9*multiplier, "cross":conflicts*multiplier,"upstream":1})
            grouped[row["host"],risk]+=1
        self.assertEqual(sorted(grouped.values()),[6]*4)
        for cost in d["changes"]:
            x,y,h = HOSTS[cost["host"]]
            corrections = (cost["lookup"]!=x)+(cost["merge"]!=y)+(h is None and cost["lookup"])
            self.assertEqual(cost["minimum"],corrections)

    def test_common_grid_sources(self):
        observations = read()["receipts"]
        main = {(r["trial"]["side"],r["trial"]["source"]):r["outcomes"]
                for r in observations if r["trial"]["event"]==1 and not r["trial"]["client"]}
        grid = json.loads(gzip.decompress(GRID.read_bytes()))
        linked = 0
        for row in grid:
            pair = row["host"],row["source"]
            if pair in main:
                self.assertEqual(main[pair],row["outputs"][:108])
                linked += 1
        self.assertEqual(linked,8)
