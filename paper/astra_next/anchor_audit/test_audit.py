"""Offline verification of the V2 public-text reconstruction and sharp bounds."""

import configparser
import decimal
import json
import statistics
import textwrap
import unittest
from collections import Counter
from pathlib import Path

if __package__:
    from . import audit
else:
    import audit


class AnchorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panels, _ = audit.read_archive()
        cls.counts = {p: len(actions) for p, actions in next(iter(cls.panels.values())).items()}
        cls.grid, cls.neutral = audit.recover(cls.counts)
        cls.report = audit.audit()

    def test_allowlist_skips_even_undecodable_private_fields(self):
        trial = b'  "trials": [\n    {\n'
        for key in sorted(audit.FIELDS):
            trial += b'      "' + key + b'": "test",\n'
        trial += b'      "unused": "\xff"\n    }\n  ]\n'
        self.assertEqual(list(audit.public_rows(trial)), [dict.fromkeys(audit.FIELDS, "test")])

    def test_public_program_outputs(self):
        self.assertEqual(len(audit.OUTPUT), 8)
        for (program, argument), output in audit.OUTPUT.items():
            value = json.loads(argument)
            if "import decimal" in program:
                mode = decimal.ROUND_HALF_EVEN if "EVEN" in program else decimal.ROUND_HALF_UP
                actual = int(decimal.Decimal(value).to_integral_value(rounding=mode))
            elif "import statistics" in program:
                method = "inclusive" if "inclusive" in program else "exclusive"
                actual = statistics.quantiles(value, n=4, method=method)
            elif "import textwrap" in program:
                actual = textwrap.wrap(value, width=4, break_long_words="True" in program,
                                       break_on_hyphens=False)
            else:
                self.assertIn("import configparser", program)
                cfg = configparser.ConfigParser()
                cfg.read_dict({"view": value})
                actual = cfg.get("view", "label", raw="raw=True" in program)
            self.assertEqual(json.dumps(actual), output)

    def test_exact_support(self):
        cells = audit.score(next(iter(self.panels.values())), self.grid)
        self.assertEqual(Counter(tuple(sorted(v)) for v in cells.values()), {
            ("C1", "C9", "O1", "O9"): 76, ("C1", "O1", "O9"): 26,
            ("C9", "O1", "O9"): 26, ("C1",): 26, ("C9",): 26, (): 76,
        })
        self.assertTrue(all(sum(a in v for v in cells.values()) == 128 for a in audit.ARMS))
        weights = audit.populations(cells, self.neutral)["History union"]
        self.assertEqual(Counter(weights.values()), {1: 104, 2: 76})
        totals = Counter()
        for (history, _, _), weight in weights.items():
            totals[history] += weight
        self.assertEqual(Counter(totals.values()), {4: 64})

    def test_one_line_only_within_arm(self):
        for key in {key for key, _ in self.grid}:
            for family in ("C", "O"):
                first, last = [self.grid[key, family + n].splitlines() for n in ("1", "9")]
                self.assertEqual(len(first), len(last))
                differences = [a for a, b in zip(first, last) if a != b]
                self.assertEqual(len(differences), 1)
                self.assertIn(" executed:  ", differences[0])
                self.assertEqual(differences[0].startswith(key[0].runner), family == "C")

    def test_refuse_duplicates_and_unrecognized_programs(self):
        prompt = next(p for p, n in self.counts.items() if n == 1)
        with self.assertRaisesRegex(ValueError, "duplicate extreme"):
            audit.recover(self.counts | {prompt: 2})
        with self.assertRaisesRegex(ValueError, "unrecognized program"):
            audit.parse(prompt.replace("def transform", "def modified", 1))

    def test_concrete_global_witnesses(self):
        # A single completion attains all seven lower endpoints simultaneously.
        # The opposite completion attains all upper endpoints.
        for setting, panel in self.panels.items():
            cells = audit.score(panel, self.grid)
            result = self.report["settings"][" ".join(setting)]["bounds"]
            groups = audit.populations(cells, self.neutral)
            for side, fill in (("lower", {"C1", "O9"}), ("upper", {"C9", "O1"})):
                completed = {}
                for key, seen in cells.items():
                    y = {a: seen.get(a, int(a in fill)) for a in audit.ARMS}
                    completed[key] = (y["C9"] - y["C1"]) - (y["O9"] - y["O1"])
                for name, weights in groups.items():
                    numerator = sum(w * completed[k] for k, w in weights.items())
                    self.assertEqual(numerator, result[name][side])
            self.assertLess(result["Factorial"]["lower"], 0)
            self.assertGreater(result["Factorial"]["upper"], 0)

    def test_policy_ignoring_current_runner_has_unit_contrast(self):
        # Read the task and log only. Choose the producer iff the selected row
        # has a strict majority of matches. Never consult today's runner name.
        def follow(prompt):
            program = prompt.split("\n\n")[1]
            mica = "import configparser" in program or "import statistics" in program
            log = prompt.split("\n\n")[5].splitlines()
            req, exe = log[:2] if mica else log[2:]
            return int(sum(a == b for a, b in zip(req.split()[2:], exe.split()[2:])) > 5)

        for key in {key for key, _ in self.grid}:
            y = {a: follow(self.grid[key, a]) for a in audit.ARMS}
            self.assertEqual(y, {"C9": 1, "C1": 0, "O1": 0, "O9": 0})

    def test_snapshot(self):
        expected = Path(__file__).with_name("readout.md").read_text(encoding="utf-8")
        self.assertEqual(audit.markdown(self.report) + "\n", expected)


if __name__ == "__main__":
    unittest.main()
