"""Domain, coverage, exact-minimum and score-binding checks. No submitted files run."""
from itertools import product
import unittest

from ..extra_checks.test_extra import trials
from ..extra_checks.study import profile_patch, clarify
from ..independent.properties import alias, help_text
from ..transfer.grade import Bank
from ..transfer.plan import plan
from .controls import controls
from .design import (ALIAS, HELP, HERE, PROBES, TABLE, LOADING, audit, features,
                     compatible, translate, separators, reference, shortest, missing, explanation)
from .replay import revise, edit, ask


class VersionTests(unittest.TestCase):
    def test_domains(self):
        for n in range(1,6):
            for s in product("aP7_", repeat=n):
                text = "".join(s)
                self.assertEqual(alias(text,{}),[reference(ALIAS,text,q) for q in (0,1)])
        for x in PROBES[HELP]+(LOADING,"", "Go\n\nfar.", "\b\nNo dots"):
            self.assertEqual(help_text(x,{}),[reference(HELP,x,q) for q in (0,1)])
        self.assertEqual(len(PROBES[HELP][0]),46)

    def test_coverage(self):
        for r in audit()["alias"]:
            self.assertEqual([r["rules"][s] for s in ("shown","first13","standalone",
                             "required","augmented","completed")], [2**k for k in (40,26,14,12,9,0)])
            self.assertEqual(len(set(t for t in r["gaps"]["required"] if t.endswith("$"))),2)
        base, first, last = separators(0), *PROBES[ALIAS]
        for x in [first,last]:
            changed = {t for t in TABLE if translate(x, base ^ {t}) != translate(x, base)}
            self.assertEqual(features(x),changed)
        self.assertEqual(missing([]),TABLE)
        self.assertEqual(sum(map(len,(first,last))),24)

    def test_smallest(self):
        self.assertEqual(shortest([]), [])
        self.assertEqual(shortest(["DUL"]),["DUL"])
        self.assertEqual(shortest(["DU$","DU_"]),["DU_DU"])
        self.assertEqual(sum(map(len,shortest(["LU_","LL$","LU$"]))),7)
        with self.assertRaises(ValueError):
            list(compatible([("x","x")]))

    def test_help(self):
        for r in audit()["help"]:
            self.assertEqual([len(r[k]) for k in ("standalone","augmented","with_length_only","completed")],
                             [6,3,2,1])

    def test_six_signatures(self):
        xs = ("x"*46,"x"*47,".. x")
        self.assertEqual(sum(map(len,xs)),97)
        for target in audit()["help"]:
            replies = {tuple(explanation(x,c) for x in xs) for c in target["standalone"]}
            self.assertEqual(len(replies),6)
            for k in range(3):
                self.assertLess(len({s[:k]+s[k+1:] for s in replies}),6)

    def test_costs_with_feedback(self):
        from .queries import costs
        for r in audit()["help"]:
            self.assertEqual(set(costs(r["standalone"])),{(3,97,16,488),(3,139,14,566),(3,139,13,602)})

    def test_live_receipts(self):
        data = controls()
        self.assertEqual(data["counts"]["new_tree_runs"],36)
        self.assertEqual(data["counts"]["new_file_input_pairs"],798)
        tests = data["executions"]
        self.assertEqual(sum(all(t["tree"]) for t in tests),18)
        self.assertEqual(sum(not t["failed_extra"] for t in tests),10)
        self.assertEqual(sum(not t["failed_extra"] and all(t["new_probes"]) for t in tests),4)

    def test_scores(self):
        bank = Bank(receipt=HERE/"controls.json.gz")
        rows,pairs = trials(r for r in plan("g") if r["meta"]["mode"]=="edit")
        revised,meta = revise(rows,pairs,set(),bank)
        self.assertEqual(meta["accepted_release_rows"],144)
        self.assertEqual(meta["accepted_unique_files"],4)
        self.assertFalse(meta["failures"])
        earlier = profile_patch([dict(r,tight=r["joint"],all_extra=r["joint"]) for r in rows], {})
        views = edit(revised,earlier)
        self.assertEqual(views["releases"]["plus71"]["by_view"]["raw"]["preservation"],1)
        self.assertEqual(views["all"]["plus71"],views["all"]["joint"])
        with self.assertRaises(ValueError):
            revise(rows,pairs,{"not-a-trial"},bank)

    def test_tickets(self):
        roster = clarify.plan("g")
        chosen = [r for r in roster if r["meta"]["stage"]=="ticket"]
        rows,pairs = trials(chosen)
        pairs = [(dict(r, trial_id=g["trial_id"]),end)
                 for r,(g,end) in zip(chosen,pairs,strict=True)]
        i = next(j for j,r in enumerate(rows) if r["kind"]=="change" and r["uid"]==HELP)
        trial = rows[i]["trial_id"]
        revised,meta = revise([rows[i]],[pairs[i]],{trial},lambda src,x:{"status":"exception"})
        self.assertEqual(len(meta["failures"]),1)
        self.assertTrue(meta["failures"][0]["in_68"])
        self.assertEqual([revised[0][k] for k in ("plus3","plus68","plus71")],[None]*3)
        changed = dict(rows[i], details={"file":"incorrect"})
        with self.assertRaises(ValueError):
            revise([changed],[pairs[i]],set(),None)
        bank = Bank(receipt=HERE/"controls.json.gz")
        revised,meta = revise(rows,pairs,set(),bank)
        self.assertEqual(meta["accepted_release_rows"],8)
        decisions = [r for r in clarify.plan("g") if r["meta"]["stage"]=="decision"]
        pairs += [(r,dict(response='{"answer":"ASK"}',finish="stop")) for r in decisions]
        orders = {(r["uid"],r["start"],r["confirmation"]):r for r in rows}
        original = {a:clarify.summary([dict(r["meta"],action="ASK") for r in decisions
                                       if r["meta"]["arm"]==a],orders)["implementation"]
                    for a in clarify.PANELS}
        results = ask(revised,pairs,{"levels":{"joint":original,"all_extra":original}})
        self.assertEqual(results["joint"],results["plus71"])
