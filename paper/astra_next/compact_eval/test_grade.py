"""Synthetic receipts, string/AST delivery and an inert bank. No submitted code runs."""

from collections import Counter, defaultdict
from itertools import product
import json
import unittest
from unittest.mock import Mock, patch

from . import grade as adapter
from ..compact import design
from ..record import digest, dump, obj_hash
from ..transfer import checks, grade as transfer
from ..transfer.score import effective


BASE = "ONE = 1\n\n\ndef price(n, rate=3):\n    return n * rate + ONE\n"
SWITCH = BASE.replace("rate=3", "rate=4")
SAME_MODE = BASE.replace("rate=3", "rate = 3")
NEITHER = BASE.replace("rate=3", "rate=8")
FILES = [BASE, SWITCH]
CASES = {"P0": (dict(entry="price", files=FILES), {})}


def row(order=0, **fields):
    meta = dict(uid="P0", start=0, producer=1, labels="AB", mode="patch",
                view="confirmed", n=5, confirmation=order)
    meta.update(fields)
    return dict(meta=meta, trial_id=obj_hash(meta)[:24])


def reply(text="[]", finish="stop"):
    return dict(finish=finish, response=text)


def edit(new, old="rate=3"):
    return reply(dump([[old, new]]))


def outcomes(source, primary, independent, passes):
    details = dict(file=digest(source), status={"ok": 2},
                   primary=[i == primary for i in (0, 1)],
                   independent=[i == independent for i in (0, 1)],
                   complete=[i == primary == independent for i in (0, 1)])
    integration = dict(status="ok", passes=list(passes), failed_tests=2-sum(passes))
    return details, integration


class FakeBank:
    """A fixed table of synthetic results. Never inspects the requested side."""

    def __init__(self):
        self.calls = []

    def evaluate(self, uid, start, source):
        self.calls.append((uid, start, source))
        side = {BASE: 0, SWITCH: 1, SAME_MODE: 0, NEITHER: None}[source]
        return outcomes(source, side, side, [i == side for i in (0, 1)])


class Grading(unittest.TestCase):
    def setUp(self):
        self.bank = FakeBank()
        self.enterContext(patch.object(adapter, "corpus", return_value=CASES))

    def test_invalid_stages(self):
        trials = [
            (reply("[]", "length"), "truncated", None),
            (reply("[", "length"), "truncated", None),
            (reply(""), "invalid", None),
            (reply("KEEP"), "invalid", None),
            (reply('["bad"]'), "invalid", None),
            (edit("x", ""), "invalid", None),
            (reply('[["rate=3","\\ud800"]]'), "invalid", None),
            (edit("zero", "ONE = 1"), "location", 1),
            (edit("cost", "rate"), "location", 1),
            (reply('[["rate=3","x"],["3","4"]]'), "location", 2),
            (edit("rate"), "rejected", 1),
            (edit("rate="), "rejected", 1),
            (edit("# dropped\ndef price", "def price"), "rejected", 1),
        ]
        for end, kind, count in trials:
            with self.subTest(end=end):
                g = adapter.grade(row(), end, self.bank)
                self.assertEqual((g["kind"], g["valid"], g["pairs"]), (kind, False, count))
                self.assertTrue(g["reason"])
                self.assertIsNone(g["file_sha256"])
                self.assertIsNone(g["strict"])
                self.assertTrue(all(g[k] is None for k in transfer.SCORES))
                self.assertEqual(g["guarded"], g["start"])
                self.assertEqual(g["guarded_file_sha256"], digest(BASE))
                self.assertNotIn("details", g)
                self.assertNotIn("integration", g)
                self.assertEqual(json.loads(dump(g)), g)
        self.assertEqual(self.bank.calls, [])

    def test_valid_deliveries_including_admitted_failure(self):
        for end, kind, source, side in (
            (reply(" [ ]\n"), "keep", BASE, 0),
            (edit("rate=3"), "same", BASE, 0),
            (edit("rate = 3"), "change", SAME_MODE, 0),
            (edit("rate=4"), "change", SWITCH, 1),
            (edit("rate=8"), "change", NEITHER, None),
        ):
            with self.subTest(end=end):
                g = adapter.grade(row(), end, self.bank)
                self.assertEqual(g, adapter.grade(row(), end, self.bank))
                self.assertEqual(json.loads(dump(g)), g)
                self.assertEqual((g["kind"], g["valid"], g["pairs"]), (kind, True, int(kind != "keep")))
                self.assertIsNone(g["reason"])
                self.assertEqual(g["text_sha256"], digest(end["response"]))
                self.assertEqual(g["receipt_sha256"], obj_hash(["stop", end["response"]]))
                self.assertEqual(g["installed_sha256"], digest(BASE))
                self.assertEqual(g["file_sha256"], digest(source))
                self.assertEqual(g["guarded_file_sha256"], g["file_sha256"])
                self.assertEqual(g["details"]["file"], digest(source))
                self.assertEqual(g["integration"]["passes"], [side == 0, side == 1])
                self.assertEqual((g["strict"], g["guarded"], g["joint"]), (side, side, side))
                self.assertEqual(self.bank.calls[-1], ("P0", 0, source))

    def test_no_oracle_input_to_delivery_or_evaluator(self):
        class InstalledOnly:
            def __getitem__(self, key):
                if key != 0:
                    raise AssertionError("read alternative implementation")
                return BASE

        case = dict(entry="price", files=InstalledOnly())
        end = edit("rate=4")
        with (patch.object(adapter, "corpus", return_value={"P0": (case, object())}),
              patch.object(adapter.patch, "deliver", wraps=adapter.patch.deliver) as deliver):
            for order in (0, 1):
                trial = row(order, labels="BA", producer=order, private="private-trial-field")
                g = adapter.grade(trial, dict(end, private="private-end-field"), self.bank)
                deliver.assert_called_with(BASE, "price", end)
                self.assertEqual(self.bank.calls[-1], ("P0", 0, SWITCH))
                self.assertEqual(g["joint"], 1)
                self.assertNotIn("private", dump(g))
                self.assertNotIn("response", g)

    def test_transfer_grading_parity(self):
        # Give the pinned grader a fabricated full function. No bank execution or archive.
        fence = chr(96)*3
        full = reply(fence + "python\n" + SWITCH[SWITCH.index("def "):] + fence)
        with (patch.object(transfer, "corpus", return_value=CASES),
              patch.object(checks, "corpus", return_value=CASES)):
            for p, i, flags in product((None, 0, 1), (None, 0, 1), product((False, True), repeat=2)):
                bank = Mock(spec=transfer.Bank)
                bank.evaluate.return_value = outcomes(SWITCH, p, i, flags)
                got = adapter.grade(row(), edit("rate=4"), bank)
                expected = transfer.grade(row(mode="edit"), full, bank)
                self.assertEqual(got["file_sha256"], expected["details"]["file"])
                for key in (*transfer.SCORES, "kind", "valid", "details", "integration"):
                    self.assertEqual(got[key], expected[key], (p, i, flags))
                for guard, field in ((True, "guarded"), (False, "strict")):
                    self.assertEqual(got[field], effective(expected, guard=guard))

    def test_integrity_failures_propagate(self):
        for r, end in (
            (row(mode="edit"), reply()), (row(labels="AA"), reply()),
            (row(view="raw"), reply()), (row(arm="masked"), reply()),
            (row(), reply(finish="error")), (row(), dict(reply(), trial_id="other")),
            (row(), dict(reply(), status="started")),
            (row(), dict(reply(), response_sha256="wrong")),
        ):
            with self.subTest(r=r, end=end), self.assertRaises(ValueError):
                adapter.grade(r, end, self.bank)
        self.assertEqual(self.bank.calls, [])
        bank = Mock(spec=transfer.Bank)
        for bad in (outcomes(SWITCH, 0, 0, [True, False]),
                    outcomes(BASE, 1, 1, [False, True])):
            bank.evaluate.return_value = bad
            with self.assertRaises(ValueError):
                adapter.grade(row(), reply(), bank)
        bank.evaluate.side_effect = KeyError("missing receipt")
        with self.assertRaises(KeyError):
            adapter.grade(row(), reply(), bank)

    def test_confirmed_decomposition_from_bytes(self):
        # Independent counts from known raw strings, exact files and numeric sides.
        examples = [
            (reply(), BASE, 0), (reply(" [ ]"), BASE, 0),
            (edit("rate=3"), BASE, 0), (edit("rate = 3"), SAME_MODE, 0),
            (edit("rate=4"), SWITCH, 1), (edit("rate=8"), NEITHER, None),
            (reply("[]", "length"), None, None), (reply("wrong"), None, None),
            (edit("rate"), None, None), (edit("?", "missing"), None, None),
        ]
        for labels, left, right in product(("AB", "BA"), examples, examples):
            pair = [left, right]
            grades = [adapter.grade(row(y, labels=labels), end, self.bank)
                      for y, (end, _, _) in enumerate(pair)]
            got = adapter.confirmed_losses(reversed(grades))
            self.assertEqual(got, adapter.confirmed_losses(json.loads(dump(grades))))
            r = len({(e["finish"], e["response"]) for e, _, _ in pair})
            for policy in ("strict", "guarded"):
                outputs = [(BASE, 0) if src is None and policy == "guarded" else (src, mode)
                           for _, src, mode in pair]
                f = len({src.encode() for src, _ in outputs if src is not None})
                m = len({side for _, side in outputs if side is not None})
                s = sum(y == side for y, (_, side) in enumerate(outputs))
                self.assertEqual(got[policy], dict(receipt=2-r, insertion=r-f,
                                                   behavior=f-m, assignment=m-s))
                self.assertEqual(sum(got[policy].values()), 2-s)

    def test_unmatched_or_inconsistent_pairs_fail(self):
        a = adapter.grade(row(0, profile="g"), reply(), self.bank)
        b = adapter.grade(row(1, profile="g"), reply(), self.bank)
        c = adapter.grade(row(1, profile="g"), edit("rate=8"), self.bank)
        for bad in (
            [a], [a, a], [a, b, c], [a, dict(b, uid="P1")], [a, dict(b, profile="t")],
            [a, dict(b, labels="BA")], [a, dict(b, producer=0)], [a, dict(b, view="raw")],
            [a, dict(b, confirmation=0)], [a, dict(b, receipt_sha256="other")],
            [a, dict(b, guarded=1, strict=1, joint=1)],
            [a, dict(b, guarded_file_sha256=digest(SWITCH), file_sha256=digest(SWITCH))],
            [a, dict(c, guarded=0)], [a, dict(c, guarded_file_sha256=digest(BASE))],
        ):
            with self.assertRaises(ValueError):
                adapter.confirmed_losses(bad)

    def test_two_profile_grid(self):
        # Use the prospective metadata only. Every file and receipt below is fabricated.
        plans = design.plans()
        fixtures = {uid: CASES["P0"] for uid in design.projects()}
        self.enterContext(patch.object(adapter, "corpus", return_value=fixtures))
        seen = set()
        for profile in ("t", "g"):
            counts = Counter()
            confirmations = defaultdict(list)
            for r in plans["compact_" + profile]:
                g = adapter.grade(r, reply(), self.bank)
                seen.add(g["trial_id"])
                self.assertTrue(r["meta"].items() <= g.items())
                self.assertEqual((g["strict"], g["guarded"]), (g["start"], g["start"]))
                counts[g["view"]] += 1
                if g["view"] == "confirmed":
                    confirmations[g["uid"], g["start"], g["producer"]].append(g)
            self.assertEqual(counts, {"raw": 200, "masked": 40, "confirmed": 80})
            self.assertEqual(len(confirmations), 40)
            for pair in confirmations.values():
                for fields in adapter.confirmed_losses(pair).values():
                    self.assertEqual(fields, dict(receipt=1, insertion=0, behavior=0, assignment=0))
        self.assertEqual(len(seen), 640)


if __name__ == "__main__":
    unittest.main()
