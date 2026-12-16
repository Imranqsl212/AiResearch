"""Synthetic 320-assignment study with hand-specified expected counts."""
from collections import Counter
from copy import deepcopy
from unittest import TestCase

from .estimates import (bounds, check_profile, choices, difference, losses, requirements,
                        table, tool_table)
from .execution import Outcome
from .plans import ARMS, cell
from .records import sha


def fake(m, mode, receipt="[]", file="installed"):
    kind = "invalid" if file is None else "keep" if file == "installed" else "change"
    return Outcome(dict(m, joint=mode, valid=file is not None, kind=kind),
                   ("stop", receipt), "installed", file)


class EstimateTests(TestCase):
    def test_all_loss_types(self):
        first = fake({}, 0)
        cases = [(first, first, [1, 0, 0, 0]),
                 (first, fake({}, 0, "[ ]"), [0, 1, 0, 0]),
                 (first, fake({}, 0, "other", "different"), [0, 0, 1, 0]),
                 (fake({}, 1, "other", "different"), first, [0, 0, 0, 2])]
        for left, right, expect in cases:
            self.assertEqual(list(losses({"ctx": {0: left, 1: right}}, "strict").values()), expect)
        same_text = fake({"start": 0}, None, file=None)
        same_text.receipt = ("length", "[]")
        self.assertEqual(losses({"ctx": {0: first, 1: same_text}}, "strict")["receipt"], 0)

    def test_weights_and_reused_table(self):
        m = dict(uid="U", start=1, producer=0, view="raw", n=9, confirmation=None)
        d = fake(m, 1)
        self.assertEqual(requirements(m).count(1), 1)
        self.assertEqual(requirements(dict(m, view="masked", n=None)).count(1), 5)
        self.assertEqual(requirements(dict(m, view="confirmed", confirmation=1)), (1,))
        context = cell(m)[:3]
        book = {context: {0: fake(m, 1), 1: fake(m, 0, "other", "other")}}
        for policy in ("strict", "guarded"):
            a = choices(d, {cell(m): d}, {cell(m): 1}, book, {context: True}, policy)
            self.assertEqual((a["one_lookup"], a["optimal_lookup"]), (0, 1))
            b = choices(d, {cell(m): d}, {cell(m): None}, book, {context: False}, policy)
            self.assertEqual(b["one_lookup"], 1 if policy == "guarded" else None)
            self.assertEqual(b["one_tool"], b["one_lookup"])
            self.assertEqual((a["optimal_tool"], b["optimal_tool"]), (0, 1))

    def test_tool_uses_single_displayed_candidate(self):
        cases = {"Q": dict(files=["zero", "one"])}
        rows = [dict(uid="Q", start=s, source_sha256=sha(cases["Q"]["files"][s]),
                     probes=[dict(index=0, producer=0, eligible=["a"]),
                             dict(index=0, producer=1, eligible=["a", "b"]),
                             dict(index=1, producer=1, eligible=["a"])],
                     alternatives={"a": dict(complete=1-s, tree=dict(passes=[True, True]))})
                for s in range(2)]
        self.assertEqual(tool_table(cases, rows), {("Q", s, p): p == 0
                                                   for s in (0, 1) for p in (0, 1)})
        rows[1]["alternatives"]["a"]["tree"]["passes"][0] = False
        with self.assertRaisesRegex(ValueError, "tool integration"):
            tool_table(cases, rows)

    def test_synthetic_profile(self):
        direct, prior, decisions, info = [], {}, {}, {}
        for i in range(10):
            uid = str(i)
            info[uid] = dict(repository=f"{max(i, 1)}/project")
            for s in (0, 1):
                for producer in (0, 1):
                    for view, n, side in ARMS:
                        m = dict(uid=uid, start=s, producer=producer, view=view, n=n,
                                 confirmation=side, trial_id=str(len(direct)))
                        retained = fake(m, s)
                        direct.append(retained if side in (s, None) else fake(m, side, "go", "other"))
                        prior[cell(m)] = (fake(m, None, "bad", None)
                                          if side == s and i >= 8 else retained)
                        decisions[cell(m)] = s
        self.assertEqual(len(table(direct)), 40)
        saved = synthetic_report(direct, info)
        tools = dict.fromkeys(table(direct), True)
        checked = check_profile("g", direct, prior, decisions, info, tools, saved)
        self.assertEqual(checked["primary"], dict(improved=True, repair_delta=40, preserve_delta=8))
        bad = deepcopy(saved)
        bad["estimates"]["all"]["strict"]["raw"]["direct"]["repair"] = 1
        with self.assertRaisesRegex(ValueError, "strict raw"):
            check_profile("g", direct, prior, decisions, info, tools, bad)

    def test_rule_boundary(self):
        old = dict(preserve=28, repair=0)
        for kept, repaired, expected in ((29, 0, False), (27, 1, False), (28, 1, True)):
            new = dict(preserve=kept, repair=repaired)
            self.assertEqual(difference(dict(edit=old, direct=new))["improved"], expected)


def synthetic_report(direct, info):
    # Every direct confirmation succeeds. All unconfirmed requests keep the installation.
    # Edit retains all but two projects under strict delivery. Every One choice retains.
    def counts(rows):
        n = len(rows)
        changes = sum(r.row["kind"] == "change" for r in rows)
        return dict(n=n, cutoff=0, kinds=dict(Counter(r.row["kind"] for r in rows)),
                    behaviors=dict(Counter(["installed"]*(n-changes)+["alternative"]*changes)))

    def sheets(uids, policy):
        num = len(uids)
        old = 4*sum(int(u) < 8 or policy == "guarded" for u in uids)
        out = {}
        for v, size, denom in (("raw", 20, 100), ("masked", 4, 20), ("confirmed", 8, 4)):
            d = num*denom
            keep = dict(n=size*num, denominator=d, preserve=d, repair=0)
            cur = dict(keep, repair=d) if v == "confirmed" else keep
            before = dict(keep, preserve=old) if v == "confirmed" else keep
            best = dict(keep, preserve=80*num, repair=60*num) if v == "raw" else cur
            out[v] = dict(direct=cur, edit=before, one_lookup=keep, one_perfect=keep, keep=keep,
                          optimal_lookup=best, ideal_choice=best, one_tool=keep, optimal_tool=best,
                          selection_by_delivery=dict(right_served=d, wrong_failed=d))
            if v == "confirmed":
                out[v]["paired"] = dict(
                    preserve=dict(n=d, both=old, gain=d-old, loss=0, neither=0, delta=d-old),
                    repair=dict(n=d, both=0, gain=d, loss=0, neither=0, delta=d))
        return out

    owners = {u: v["repository"].split("/")[0] for u, v in info.items()}
    policies = ("strict", "guarded")
    estim = dict(all={p: sheets(info, p) for p in policies},
                 projects={u: {p: sheets([u], p) for p in policies} for u in info},
                 owner_omissions={}, losses={p: dict.fromkeys(
                     ["receipt", "insertion", "behavior", "assignment"], 0) for p in policies},
                 primary=dict(improved=True, repair_delta=40, preserve_delta=8),
                 pairs=40, same_text=0, same_receipts=0, text_ceiling=80)
    for org in set(owners.values()):
        estim["owner_omissions"][org] = {}
        for p in policies:
            tab = sheets([u for u in info if owners[u] != org], p)["confirmed"]
            row = {k: tab[k] for k in ("direct", "edit", "paired")}
            estim["owner_omissions"][org][p] = dict(row, comparison=difference(row))
    return dict(grades=[g.row for g in direct], observed=counts(direct), estimates=estim,
                by_project={u: counts([g for g in direct if g.row["uid"] == u]) for u in info},
                by_view={v: counts([g for g in direct if g.row["view"] == v])
                         for v in ("raw", "masked", "confirmed")},
                bounds={p: {v: bounds(tab) for v, tab in estim["all"][p].items()} for p in policies})
