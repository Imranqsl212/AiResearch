"""Fabricated text and execution receipts. No code from a proposed edit runs here."""
import json
from types import SimpleNamespace
from unittest import TestCase

from .audit import prior_outcomes
from .delivery import compact, edit, one
from .execution import Archive, admissible, call_key, grade, probes, suite
from .records import key, sha


SAMPLE = 'FACTOR = 2\n\ndef scale(v, k=1):\n    note = "aaa ♢"\n    return v * k\n'
ALTERNATE = SAMPLE.replace("k=1", "k=2")


def reply(text="[]", finish="stop"):
    return dict(finish=finish, response=text)


def proposal(*pairs):
    return compact(SAMPLE, "scale", reply(json.dumps(pairs)))


class DeliveryTests(TestCase):
    def test_keep_encoding_and_invalid_pairs(self):
        self.assertEqual(compact(SAMPLE, "scale", reply(" \t[]\r\n")).file, SAMPLE)
        self.assertEqual(compact(SAMPLE, "scale", reply("[]", "length")).kind, "truncated")
        for data in ("", "KEEP", "[] trailing", "{}", '["x","y"]', '[[1,"y"]]', '[["","y"]]',
                     '[["k=1","\\ud800"]]', '[["v"]]', '[["v", "x", "y"]]'):
            with self.subTest(data=data):
                bad = compact(SAMPLE, "scale", reply(data))
                self.assertEqual((bad.kind, bad.file, bad.pairs), ("invalid", None, None))

    def test_locations(self):
        for a, b, why in (("aa", "a", "ambiguous"), ("FACTOR", "0", "missing"),
                          (" * k\n", "", "missing")):
            result = proposal([a, b])
            self.assertEqual((result.kind, result.pairs), ("location", 1))
            self.assertIn(why, result.reason)
        self.assertIn("overlapping", proposal([" * k", ""], ["v *", "q"]).reason)
        self.assertEqual(proposal(["k=1", "k=2"], ["k=2", "k=3"]).kind, "location")

    def test_multibyte_and_adjacent_replacements(self):
        pairs = [["aaa ", "♢"], ["♢", "é"], ["k=1", "k=2"], [" * k", ""]]
        expected = ALTERNATE.replace("aaa ♢", "♢é").replace(" * k", "")
        for order in (pairs, list(reversed(pairs))):
            item = proposal(*order)
            self.assertEqual((item.kind, item.file, item.pairs), ("change", expected, 4))
        self.assertEqual(proposal(["k=1", "k=1"]).kind, "same")

    def test_rejected_splices(self):
        for search, new in (("k=1", "k"), ("k=1", "b=1"), ("k=1", "/, k=1"),
                            ("def scale", "def scale_now"), ("def scale", "@dec\ndef scale"),
                            ("def scale", "# discarded\ndef scale"), ("v * k", "v * k\n\n"),
                            ("v * k", "v * k\nx = 4"), ("v * k", "("), ("v * k", "1\x00"),
                            ("k=1", "k=1" + " "*8192)):
            with self.subTest(search=search, new=new[:30]):
                self.assertEqual(proposal([search, new]).kind, "rejected")

    def test_old_fence_and_choice(self):
        fence = chr(96)*3
        text = f"{fence}python \r\n{ALTERNATE.rstrip()}\r\n{fence}"
        self.assertEqual(edit(SAMPLE, "scale", reply(text)).file, ALTERNATE)
        self.assertEqual(edit(SAMPLE, "scale", reply(text+"\nOther")).kind, "invalid")
        self.assertEqual(edit(SAMPLE, "scale", reply(" KEEP ")).kind, "keep")
        self.assertEqual(edit(SAMPLE, "scale", reply("KEEP", "length")).kind, "invalid")
        self.assertEqual(one("BA", reply('{"answer":"A"}')), 1)
        for bad in ('{"answer":"A","answer":"B"}', '{"answer":"A","extra":1}', "A"):
            self.assertIsNone(one("BA", reply(bad)))


def saved_run(*passed):
    return dict(module="e"*64, status="ok", tests={
        k: dict(result="passed" if k in passed else "failed") for k in ("x", "y")})


CASE = dict(entry="scale", files=[SAMPLE, ALTERNATE],
            examples=[dict(input=1, outputs=[1, 2]), dict(input=2, outputs=[2, 4])])
INFO = dict(option=dict(name="k", values=[1, 2]), variants=[dict(source_index=0)]*2)
EXTRA = [dict(args=[3], kwargs={}, outputs=[3, 6]),
         dict(args=[0], kwargs={}, outputs=[0, 0]),
         dict(args=[4], kwargs=dict(k=3), outputs=[12, 12])]
REFS = [saved_run("x"), saved_run("x", "y")]


def bank(source, side, run=None):
    results = {}
    for _, args, answers in probes(CASE, INFO, EXTRA):
        results[call_key(source, "scale", args)] = dict(status="ok", output=answers[side])
    trees = {} if run is None else {key(["Q", 0, source]): run}
    return Archive({"Q": CASE}, {"Q": INFO}, {"Q": EXTRA}, {}, {"Q-0": REFS},
                   dict(tests=results, trees=trees))


def assignment():
    return dict(trial_id="q", meta=dict(uid="Q", start=0, mode="patch"))


class ExecutionTests(TestCase):
    def test_probe_matrix_and_reference(self):
        rows = list(probes(CASE, INFO, EXTRA))
        self.assertEqual([x[0] for x in rows], ["shown", "hidden"] + ["override"]*4 +
                         ["different", "shared", "named"])
        self.assertEqual(rows[3], ("override", [[1], {"k": 2}], [2, 2]))
        data = bank(ALTERNATE, 1)
        outcome = grade(assignment(), reply('[["k=1","k=2"]]'), data)
        self.assertEqual(outcome.row["details"]["errors"], [[0, 1, 6], []])
        self.assertEqual(outcome.row["integration"]["passes"], [True, True])
        self.assertIsNone(outcome.row["upstream"])
        self.assertEqual(outcome.mode("strict"), 1)
        self.assertEqual(data.counts(), dict(new_file_input_pairs=9, new_tree_runs=0,
                                             reference_pairs_used=0, distinct_insertions=1))

    def test_admitted_failure_and_rejection(self):
        inserted = SAMPLE.replace("k=1", "k = 2")
        data = bank(inserted, 1, saved_run("x"))
        changed = grade(assignment(), reply('[["k=1","k = 2"]]'), data)
        self.assertEqual(changed.row["complete"], 1)
        self.assertIsNone(changed.mode("strict"))
        self.assertIsNone(changed.mode("guarded"))
        self.assertEqual(changed.file("guarded"), inserted)
        rejected = grade(assignment(), reply('[["aa","x"]]'), data)
        self.assertIsNone(rejected.mode("strict"))
        self.assertEqual(rejected.mode("guarded"), 0)
        self.assertEqual(rejected.file("guarded"), SAMPLE)
        self.assertEqual(data.counts()["new_tree_runs"], 1)

    def test_missing_unused_and_mismatched_receipts(self):
        receipt = bank(SAMPLE, 0)
        with self.assertRaisesRegex(ValueError, "unused"):
            receipt.counts()
        receipt.execution["tests"].popitem()
        with self.assertRaisesRegex(ValueError, "missing"):
            grade(assignment(), reply(), receipt)
        wrong = bank(SAMPLE, 0)
        wrong.execution["tests"][call_key(SAMPLE, "scale", [[1], {}])]["output"] = True
        with self.assertRaisesRegex(ValueError, "unchanged"):
            grade(assignment(), reply(), wrong)

    def test_input_key_and_exclusion(self):
        self.assertEqual(call_key("sample\n", "scale", [[2], {}]),
                         sha(r'["sample\n\ndef transform(x):\n    return scale(*x[0], **x[1])\n",[[2],{}]]'))
        self.assertNotEqual(call_key(SAMPLE, "scale", {"a": 1, "b": 2}),
                            call_key(SAMPLE, "scale", {"b": 2, "a": 1}))
        self.assertTrue(admissible(SAMPLE, {"exception"}))
        self.assertFalse(admissible(SAMPLE, {"timeout"}))
        self.assertFalse(admissible("import time\n"+SAMPLE, {"ok"}))
        short = saved_run("x", "y")
        del short["tests"]["y"]
        self.assertEqual(suite(REFS, short)["passes"], [False, False])
        excluded = bank(ALTERNATE, 1)
        excluded.execution["tests"][call_key(ALTERNATE, "scale", [[1], {}])] = dict(status="size")
        item = grade(assignment(), reply('[["k=1","k=2"]]'), excluded)
        self.assertEqual(item.row["integration"]["status"], "excluded")
        self.assertIsNone(item.mode("guarded"))

    def test_prior_recount_uses_reference_outputs(self):
        data = bank(SAMPLE, 0)
        data.controls = data.execution["tests"]
        data.execution["tests"] = {}
        meta = dict(uid="Q", start=0, producer=1, view="confirmed", labels="BA",
                    confirmation=0, n=5)
        trials = [dict(meta=dict(meta, mode=mode), trial_id=mode) for mode in ("one", "edit")]
        ends = [reply('{"answer":"B"}'), reply("KEEP")]
        edits, chosen = prior_outcomes(SimpleNamespace(rows=trials), ends, data)
        assigned = ("Q", 0, 1, "confirmed", 5, 0)
        self.assertEqual(chosen, {assigned: 0})
        self.assertEqual(edits[assigned].mode("strict"), 0)
        self.assertEqual(data.counts(), dict(new_file_input_pairs=0, new_tree_runs=0,
                                             reference_pairs_used=9, distinct_insertions=1))
