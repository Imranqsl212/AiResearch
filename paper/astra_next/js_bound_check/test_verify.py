"""Authored controls and synthetic callers, with no model receipt reads."""
from copy import deepcopy
from dataclasses import replace
import gzip
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from ..recount_other import archive, decode, design
from ..recount_other.tally import Outcome
from . import controls, verify
from .controls import Switch
from .verify import Assignment, cell


class Controls(TestCase):
    def test_authored(self):
        switches, _, _ = controls.verify()
        self.assertEqual(len(switches), 28)
        self.assertEqual(sum(v.declined for v in switches.values()), 5)
        for (_, start), v in switches.items():
            self.assertEqual(v.eight, v.nine)
            self.assertEqual(v.eight == start, v.declined)

    def test_literal_boundaries(self):
        self.assertEqual(controls.changed("{a:\tfalse , b: 2}"), "{a:\ttrue , b: 2}")
        for source in ("{a: false, b: true}", "{a:false}", "{a: truex}", "{a: true\n}", "{a: 123}"):
            self.assertIsNone(controls.changed(source))

    def test_controls_detect_corruption_without_hash_pin(self):
        blob = (archive.ROOT / "js_handoff/controls.json.gz").read_bytes()
        original = archive.loads(gzip.decompress(blob))["data"]
        cases, _, _ = controls.examples()
        for part in ("manifest", "results", "entries", "unused", "input"):
            data = deepcopy(original)
            probes = deepcopy(cases)
            if part == "manifest":
                data[part]["C09/1"]["reference"] = True
            elif part == "results":
                data[part]["C09/1"]["ninth"] = False  # a JSON boolean cannot stand for 0
            elif part == "entries":
                data[part][next(iter(data[part]))] = {"status": "ok", "output": ["wrong"]}
            elif part == "unused":
                data["entries"]["unused"] = {"status": "memory"}
            else:
                probes["C09"]["examples"][8]["input"] = ["changed"]
            with self.subTest(part=part), self.assertRaises((ValueError, KeyError)):
                controls.grades(data, probes)

    def test_two_seals_before_receipts(self):
        with patch.object(archive, "check_closed", side_effect=archive.AuditError("blocked")) as gate, \
             patch.object(archive, "events") as read:
            with self.assertRaisesRegex(ValueError, "blocked"):
                verify.verify(sealed=True)
            gate.assert_called_once_with(archive.ROOT, ("js_transfer_t", "js_transfer_g"))
            read.assert_not_called()


class Decoder(TestCase):
    def setUp(self):
        self.switches = {("C08", 0): Switch(1, None, False)}
        self.a = Assignment(("C08", 0, 0), 1, None, 1, 1, "x", "stop")
        self.b = replace(self.a, matches=9, choice=0)

    def test_compare_lookup_to_exhaustive_decoders(self):
        # For a pair of distinct replies enumerate all four assignments of
        # those replies to the two possible modes. Constrain equal strings.
        for producer, text in product((0, 1), ("x", "x ", "X")):
            context = ("C08", 0, producer)
            rows = [replace(self.a, context=context), replace(self.b, context=context, reply=text)]
            table = cell(rows, self.switches, False)
            weights = (1, 9) if producer == 0 else (9, 1)
            best = max(sum(w if y == 0 else 10-w for w, y in zip(weights, actions))
                       for actions in product((0, 1), repeat=2) if text != "x" or actions[0] == actions[1])
            self.assertEqual(table["bound"]["text_cap"], best)
            self.assertEqual(table["bound"]["gap"], sum(table["tool"])-best)
            self.assertEqual(table["bound"]["gap_ninth"], sum(table["tool_ninth"])-best)
            self.assertEqual(table["tool_ninth"][1], 0)

    def test_finish_and_delivery(self):
        x = cell([self.a, replace(self.b, finish="length", delivery=0)], self.switches, False)
        self.assertEqual(x["bound"], dict(pairs=1, same=1, same_finish=0, different_delivery=1,
                         text_cap=10, finish_cap=18, gap=8, gap_ninth=-1,
                         intrinsic=2, ambiguity=0, delivery=0))
        # Varying finish alone cannot contribute to delivery if the behavior stays fixed.
        y = cell([self.a, replace(self.b, finish="length")], self.switches, False)
        self.assertEqual(y["bound"]["ambiguity"], 8)
        z = cell([replace(self.a, delivery=None), replace(self.b, delivery=None)], self.switches, False)
        self.assertEqual(z["edit"], [0, 0])
        self.assertEqual(z["bound"]["delivery"], 10)
        with self.assertRaisesRegex(ValueError, "nondeterministic"):
            cell([self.a, replace(self.b, delivery=0)], self.switches, False)
        with self.assertRaisesRegex(ValueError, "missing low"):
            cell([self.a, self.b, self.a, self.b], self.switches, False)

    def test_read_physical_inputs_only(self):
        switches, _, _ = controls.verify()
        for k in ("t", "g"):
            plan = archive.plan(archive.ROOT, "js_transfer_"+k)
            grid = design.transfer(plan, decode.fixtures(archive.ROOT))
            outcomes, ends = [], []
            for r in grid.problems:
                # One always requests a switch. Invalid Edit always retains the start.
                valid = r.mode == "one"
                outcomes.append(Outcome(r, 1-r.start if valid else None, 1, "choice" if valid else "invalid"))
                ends.append({"response": "bad answer", "finish": "stop"})
            paired = verify.assignments(outcomes, ends)
            result = verify.profile(paired, switches)
            for name in ("raw", "posterior", "confirmed"):
                x = result[name]["all"]
                scale = 1 if name == "confirmed" else 2
                self.assertEqual(x["one"], [0, 280*scale])
                self.assertEqual(x["edit"], [280*scale, 0])
                self.assertEqual(x["tool"], [50*scale, 230*scale])
                self.assertEqual(x["declined"], 10*scale)
                if name == "confirmed":
                    self.assertNotIn("bound", x)
                    self.assertEqual(x["direct"], [280, 230])
                else:
                    self.assertEqual(x["bound"]["text_cap"], 560)
                    self.assertEqual(x["bound"]["gap"], 0)
                for p in controls.PAIRS:
                    included = result[name]["by_package"][p]
                    excluded = result[name]["leave_out"][p]
                    self.assertEqual([a+b for a, b in zip(included["tool"], excluded["tool"])], x["tool"])
            with self.assertRaisesRegex(ValueError, "missing interface"):
                verify.assignments(outcomes[1:], ends[1:])
            with self.assertRaisesRegex(ValueError, "duplicate interface"):
                verify.assignments(outcomes + outcomes[:1], ends + ends[:1])

    def test_typed_report(self):
        document = {"p": {"bounds": [1, 0]}}
        for corrupt in ({"p": {"bounds": [True, 0]}}, {"p": {"bounds": [1, 0.0]}},
                        {"p": {"bounds": [0, 1]}}, {"p": {"bounds": [1]}}, {"p": {}}):
            with self.assertRaises(ValueError):
                verify.compare(document, corrupt)
