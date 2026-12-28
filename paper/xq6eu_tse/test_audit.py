"""Adversarial fixtures for independent, offline verification. Run with CPython 3.11 -ISB."""
import ast
import csv
from dataclasses import replace
from fractions import Fraction as F
import gzip
import io
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import (ARMS, ATTEMPTS, PIDS, PROFILES, Task, clients, grid, literal, outcome,
                    schedule, sources, text_hash, type_tree)
from estimands import (Score, behavior, bootstrap, bounds, cell, contrast_bounds, evaluate, mean,
                       modal, partition, policy, posterior, verdict, weights)
from provenance import lock, public_projection
from records import HERE, LOCK, PANEL, SRC, Source, decode, instant, members, pin, sha, wire
from reports import exact_distribution
from reexecute import verify
from streams import Decision, body, parse, read_lane, unique_insert
from triage import RULES, analytical, rotations, screen

STATED = Task("P01", "stated", 0, 0, 0, 9)
HIDDEN = STATED._replace(arm="hidden", rate=-1)


class ResponseTests(unittest.TestCase):
    def test_reversed_assignment(self):
        self.assertEqual(parse('"B"', STATED._replace(flip=1), []), 0)
        self.assertEqual(parse('"B"', STATED._replace(menu=1), []), 1)

    def test_letter_whitespace(self):
        self.assertEqual(parse(' " A " ', STATED, []), 0)

    def test_wrong_letter(self):
        for answer in ['"X"', '"a"', '"A B"', '""', '"Å"', '"1"']:
            self.assertIsNone(parse(answer, STATED, []))

    def test_malformed_json_and_nonletters(self):
        for text in ["A", "{", "1", '["A"]', "null", "true", '"A" "B"', '{"x":"A"}', "NaN", ""]:
            self.assertIsNone(parse(text, STATED, []))

    def test_missing_is_not_empty(self):
        with self.assertRaises(ValueError):
            parse(None, STATED, [])
        self.assertIsNone(parse("", STATED, []))

    def test_boolean_is_not_a_label(self):
        self.assertEqual(parse("true", STATED, [True, False], True), 0)
        self.assertIsNone(parse("1", STATED, [False, True], True))
        self.assertIsNone(parse('"false"', STATED, [False, True], True))

    def test_duplicate_uid(self):
        d = Decision("job", 1, STATED, "abc")
        bank = {}
        unique_insert(bank, d)
        with self.assertRaisesRegex(ValueError, "duplicate UID"):
            unique_insert(bank, replace(d, index=99))

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            decode('{"reply":"A","reply":"B"}')

    def test_wrong_hash(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            pin(b"case ", sha(b"case"), "test")

    def test_incomplete_zip_inventory(self):
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as z:
            z.writestr("SHA", sha(b"x")+"  x\n")
            z.writestr("x", b"x")
            z.writestr("another", b"y")
        with ZipFile(buffer) as z, self.assertRaisesRegex(ValueError, "inventory"):
            members(z, "SHA")


class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as arc:
            cls.panel = clients(arc)
            cls.c = cls.panel["P01"]

    def test_registration_and_original_sources(self):
        with Source() as src:
            lock(src)
            public_projection(src)
            verify(src, decode((HERE/"evidence/reexecution.json").read_bytes()))
            groups, _ = partition(src, self.panel)
            self.assertEqual(len(groups), 25)
            self.assertEqual(tuple(self.panel), PIDS)
            self.assertEqual(set(LOCK), {"panel.py", "panel.json", "schedule.py", "packages.json", "models.json"})

    def test_disjoint_and_generated_files(self):
        for c in self.panel.values():
            self.assertEqual({k: text_hash(v) for k, v in sources(c.spec).items()}, c.source_hashes)
        x = list(self.c.spec["inputs"])
        x[1] = x[0]
        with self.assertRaisesRegex(ValueError, "overlap"):
            sources(dict(self.c.spec, inputs=x))

    def test_masked_case_cannot_change_prompt(self):
        before = schedule(self.panel, "main")
        altered = dict(self.panel)
        c = self.c
        altered[c.pid] = replace(c, tests=(), checks=(), spec=dict(c.spec,
            inputs=[c.spec["inputs"][0]]+["SECRET_CASE"]*9))
        self.assertEqual(before, schedule(altered, "main"))

    def test_counts(self):
        self.assertEqual([len(list(grid("P01", amb))) for amb in (False, True)], [72, 44])
        self.assertEqual(sum(c.ambiguous for c in self.panel.values()), 3)
        self.assertEqual([len(schedule(self.panel, k))
                          for k in ("main", "table", "value", "repeat", "reason")],
                         [2076, 2076, 154, 404, 404])

    def test_identical_behavior(self):
        c = replace(self.c, tests=(("q", "q"),)*8)
        self.assertEqual(behavior(c, 0, 1), (0, True))
        self.assertEqual(evaluate(c, STATED, baseline="switch").loss, 0)
        self.assertEqual(evaluate(c, STATED, baseline="switch").missed, 0)

    def test_opposite_outputs(self):
        c = replace(self.c, tests=(("x", "y"),)*8)
        self.assertEqual(behavior(c, 0, 1), (8, True))
        self.assertEqual(evaluate(c, STATED, baseline="switch").loss, F(9, 10))
        self.assertEqual(evaluate(c, STATED, baseline="keep").loss, F(1, 10))
        self.assertEqual(evaluate(c, STATED, baseline="switch").missed, F(9, 10))

    def test_check_detects_error(self):
        c = replace(self.c, checks=("left", "right"))
        self.assertEqual(evaluate(c, STATED, baseline="switch").missed, 0)
        self.assertGreater(evaluate(c, STATED, baseline="switch").loss, 0)

    def test_exception_classes(self):
        allowed = ("TypeError", "ValueError")
        a, b = [outcome("P11", allowed, ["raises", name]) for name in allowed]
        self.assertNotEqual(a, b)
        c = replace(self.c, tests=((a, b),)*8)
        self.assertEqual(behavior(c, 0, 1)[0], 8)
        with self.assertRaisesRegex(ValueError, "unplanned"):
            outcome("P11", allowed, ["raises", "KeyError"])

    def test_typed_roundtrip(self):
        for x, y in ((False, 0), (1, 1.0), ([0], (0,)), ("1", 1), ({"x": 1, "y": 2}, {"y": 2, "x": 1})):
            self.assertNotEqual(literal(type_tree(x)), literal(type_tree(y)))
        bad = ["value", True, text_hash(literal(type_tree(1)))]
        with self.assertRaisesRegex(ValueError, "type or value"):
            outcome("P01", [], bad)

    def test_invalid_and_absent_are_distinct(self):
        bad = Decision("j", 1, STATED, "h", raw="", state="invalid")
        self.assertEqual(evaluate(self.c, STATED, bad).loss, 1)
        self.assertIsNone(evaluate(None, STATED, bad).loss)
        self.assertIsNone(evaluate(self.c, STATED).loss)
        for kind in ("unlaunched", "interrupted", "unknown"):
            self.assertIsNone(evaluate(self.c, STATED, replace(bad, state=kind)).loss)

    def test_reference_is_exact(self):
        for c in self.panel.values():
            for t in (0, 1):
                self.assertEqual(behavior(c, t, t), (0, True))

    def test_ambiguity(self):
        for r in (1, 9):
            t = STATED._replace(obs=2, rate=r)
            self.assertEqual(posterior(t, r), (F(1, 2), F(1, 2)))
            self.assertIsNone(modal(t))
            self.assertEqual([policy(t, p) for p in ("observe", "opposite", "rate_rule")], [0, 0, 0])

    def test_equal_true_requests_across_arms(self):
        for rho in (1, 9):
            stated = STATED._replace(rate=rho)
            self.assertEqual(posterior(HIDDEN, rho), weights(stated))
            for first in (0, 1):
                self.assertEqual(weights(stated), weights(stated._replace(arm="posterior", first=first)))
        self.assertEqual(weights(HIDDEN), (F(1, 2), F(1, 2)))
        self.assertEqual(modal(STATED._replace(rate=1)), 1)
        self.assertEqual(modal(STATED), 0)

    def test_journal_truncation_and_interruption(self):
        def replay(which):
            m = dict(mode="main", profile=dict(reported="example", thinking=False))
            launch = dict(i=1, utc="2026-12-22T15:00:01Z", previous=sha(wire(m)),
                          request=sha(wire(body(m["profile"], "main", "one turn"))))
            if which == "changed":
                launch["request"] = "0"*64
            end = dict(utc="2026-12-22T15:00:02Z", start=sha(wire(launch)), result=None, error="timeout")
            if which == "unlaunched":
                lines = []
            elif which in ("lost", "changed"):
                lines = [launch]
            else:
                lines = [launch, end]
            data = gzip.compress(b"".join(wire(x)+b"\n" for x in lines))
            summary = dict(digest=sha(data), offset=0, starts=int(bool(lines)), ends=int(len(lines) == 2), received=0)
            return read_lane("j", self.panel, [(STATED, "one turn")], data, m, summary,
                             instant("2026-12-22T15:00:00Z"), instant("2026-12-22T15:01:00Z"))[STATED]
        self.assertEqual(replay("lost").state, "unknown")
        self.assertEqual(replay("timeout").state, "interrupted")
        self.assertEqual(replay("unlaunched").state, "unlaunched")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            replay("changed")

    def test_one_more_input_is_not_evaluated_twice(self):
        c = replace(self.c, tests=(("a", "b"),) + (("a", "a"),)*7)
        s = {(0, 1, False): F(1)}
        x = rotations(c, s, "check")
        y = rotations(c, s, "fresh")
        self.assertEqual((x["silent"], x["mismatch"]), (F(7, 8), F(1, 8)))
        # If the one revealing case is queried, it is already out of the tail.
        # For the other 7/8 of queries, 1 of 7 evaluated calls still differs.
        self.assertEqual((y["flag"], y["silent"], y["mismatch"]), (F(1, 8), F(7, 8), F(1, 8)))

    def test_calibration_is_not_universally_sufficient(self):
        c = replace(self.c, calibration=[self.c.calibration[0]]*2)
        result = rotations(c, {(0, 1, True): F(1)}, "calibration")
        self.assertEqual(result["oracle"], 0)
        self.assertEqual(result["silent"], 1)
        self.assertEqual(screen("order", True, True, False, True, True, True), (False, True, True))

    def test_all_set_sizes_and_calibration_states(self):
        states = {(0, 0, True): F(1, 10), (1, 0, False): F(2, 10),
                  (1, 1, False): F(3, 10), (0, 1, True): F(4, 10)}
        for k in range(9):
            tests = (("a", "b"),)*k + (("a", "a"),)*(8-k)
            for cal in ([1, 1], [1, 2]):
                for check in (("a", "b"), ("a", "a")):
                    c = replace(self.c, checks=check, calibration=cal, tests=tests)
                    for policy in (*RULES, "order"):
                        self.assertEqual(analytical(c, states, policy), rotations(c, states, policy))

    def test_no_import_from_original_scoring_package(self):
        independent = ("records", "design", "streams", "estimands", "reports", "recount", "crosscheck",
                       "diagnostics", "triage")
        for module in independent:
            root = ast.parse((HERE/(module+".py")).read_text())
            for node in ast.walk(root):
                if isinstance(node, ast.ImportFrom):
                    self.assertFalse(node.module.startswith(("paper", "score", "schedule", "ingest")))
                if isinstance(node, ast.Import):
                    self.assertFalse(any(x.name.startswith(("paper", "score", "schedule", "ingest"))
                                         for x in node.names))


class StatisticsTests(unittest.TestCase):
    def test_missing_and_invalid_bounds(self):
        block = cell([Score(F(1), invalid=1), Score(None), Score(F(1, 2))])
        self.assertIsNone(block.risk)
        self.assertEqual(block.bounds(), (F(1, 2), F(5, 6)))
        self.assertEqual(block.bounds(True), (F(1, 6), F(5, 6)))
        self.assertEqual(contrast_bounds({}, PROFILES, "P01"), (-1, 1))

    def test_partial_profile(self):
        a, b = cell([Score(F(1, 4))]), cell([Score(F(0))])
        table = {(p, "P01", arm): c for p in PROFILES[:-1] for arm, c in zip(ARMS, [a, b])}
        self.assertEqual(contrast_bounds(table, PROFILES, "P01"), (F(-1, 6), F(1, 2)))
        result = bounds(table, ids=["P01"])
        self.assertEqual((result["complete_projects"], result["complete_blocks"]), (0, 2))

    def test_thresholds_and_incomplete(self):
        self.assertEqual(verdict(F(1, 20), F(3, 20), True), "benchmark")
        self.assertEqual(verdict(F(1, 21), F(3, 20), True), "positive")
        self.assertEqual(verdict(F(0), F(1, 5), True), "inconclusive")
        self.assertEqual(verdict(F(-1), F(-1, 100), True), "negative")
        self.assertEqual(verdict(F(1, 2), F(1), False), "incomplete")

    def test_fixed_order_statistics(self):
        with (HERE/"results/projects.csv").open() as f:
            project_values = [F(row["panel_delta_exact"]) for row in csv.DictReader(f)]
        self.assertEqual(mean(project_values), F(-3, 400))
        self.assertEqual(bootstrap(project_values), (F(-21, 1600), F(-7, 3600)))
        self.assertEqual(exact_distribution(project_values)["low"], "-191/14400")

    def test_reject_repeated_project_in_cluster_map(self):
        with self.assertRaisesRegex(ValueError, "partition"):
            bootstrap([F(1), F(0)], [(0, 1), (0,)])


if __name__ == "__main__":
    unittest.main()
