"""SYNTHETIC DATA. Enumerate literal A/B functions without using the margin recurrence."""
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import information as x
sys.path.pop(0)


def exhaustive(tasks, rows):
    """All shared verdicts, all missing replies, all A/B rules on the body strings.

    Leave singleton request bodies in the search. Never group by a file name or
    use the chronology bits for scoring. The reference is for tiny examples only.
    """
    facts = {t.code: t for t in tasks}
    bits = [(t.code, k) for t in tasks for k in (0, 1) if t.verdicts[k] is None]
    gaps = [r.uid for r in rows if r.reply is None]
    cells = {"withheld": [], "shown": []}
    for r in rows:
        key, arm, _ = r.uid.split(".")
        msg = json.loads(r.body)["messages"][0]["content"]
        data = json.loads(msg.split("\n", 1)[1])
        mapping = {c["label"]: facts[key].sources.index(c["source"]) for c in data["candidates"]}
        cells[arm].append((key, r, mapping))
    all_scores = []
    for values in product((0, 1), repeat=len(bits)):
        losses = {k: list(t.verdicts) for k, t in facts.items()}
        for (k, i), b in zip(bits, values, strict=True):
            losses[k][i] = b
        floors = []
        for rows_arm in cells.values():
            bodies = sorted({r.body for _, r, _ in rows_arm})
            assert len(bodies) <= 12
            attainable = []
            for letters in product("AB", repeat=len(bodies)):
                policy = dict(zip(bodies, letters, strict=True))
                attainable.append(sum(losses[k][m[policy[r.body]]] for k, r, m in rows_arm))
            floors.append(min(attainable))
        h, s = floors
        for seq in product(("A", "B", "invalid"), repeat=len(gaps)):
            fill = dict(zip(gaps, seq, strict=True))
            costs = []
            for rows_arm in cells.values():
                total = 0
                for k, row, m in rows_arm:
                    choice = row.reply if row.reply is not None else fill[row.uid]
                    total += 1 if choice == "invalid" else losses[k][m[choice]]
                costs.append(total)
            a, b = costs
            all_scores.append(dict(identity=sum(4*min(y) for y in losses.values()),
                                   min_W=h, min_S=s, reduction_in_minimum=h-s,
                                   recorded_W=a, recorded_S=b, recorded_contrast=a-b,
                                   difference_W=a-h, difference_S=b-s,
                                   residual_contrast=(a-h)-(b-s)))
    return {k: [min(row[k] for row in all_scores), max(row[k] for row in all_scores)]
            for k in all_scores[0]}


def primary(panel):
    """Also consult the unmodified A-KG file scorer for the recorded contrast."""
    c = x.j.ledger.switches.c
    states = {0: c.P, 1: c.M, None: None, x.INVALID: c.I}
    totals = [0, 0]
    for code, task in panel.tasks.items():
        choices = {arm: [states[k] for k in panel.choices[code, arm]] for arm in x.ARMS}
        bounds = c.bounds(task.verdicts, choices)[c.PRIMARY]
        totals = [r+4*b for r, b in zip(totals, bounds, strict=True)]
    return totals


def values(result):
    return {k: v["counts"] for k, v in result["bounds"].items()}


def panel(tasks, rows):
    return x.prepare(tasks, rows, domain="SYNTHETIC DATA")


class Information(unittest.TestCase):
    def check(self, tasks, rows):
        body = panel(tasks, rows)
        result = x.report(body)
        actual = values(result)
        self.assertEqual(actual, exhaustive(tasks, rows))
        self.assertEqual(actual["recorded_contrast"], primary(body))
        return actual

    def test_enumerate_two_histories(self):
        # Every ternary verdict for all four physical files, both nesting
        # patterns and both chronology alignments. Vary the stopped suffix.
        checked = 0
        for v in product((0, 1, None), repeat=4):
            for end, rev in product(("left", "right"), ((), (1,))):
                t, rows = x.example([v[:2], v[2:]], ["left", end], reverse=rev)
                length = len(rows) - checked % 3
                filled = tuple(replace(r, reply=("invalid", "A", "A", "B")[(i+checked) % 4])
                               if i < length else r for i, r in enumerate(rows))
                self.check(t, filled)
                checked += 1
        self.assertEqual(checked, 324)

    def test_nontrivial_children_and_uncertainty(self):
        pairs = [(0, 1), (1, None), (1, 0), (0, None)]
        t, rows = x.example(pairs, ["a", "a", "b", "b"])
        filled = tuple(replace(r, reply="B" if i % 5 else "invalid") if i < len(rows)-3 else r
                       for i, r in enumerate(rows))
        bounds = self.check(t, filled)
        self.assertEqual(bounds["reduction_in_minimum"], [0, 4])
        # In group a the first file costs 0+1 and the second 1+u.
        # In group b the first costs 1+0 and the second 0+v.
        # Group a always costs one failure per layout, even when u=0.
        minima = [4*(min(0+1, 1+u)+min(1+0, 0+v)) for u, v in product((0, 1), repeat=2)]
        self.assertEqual(minima, [4, 8, 4, 8])
        self.assertEqual(bounds["min_S"], [min(minima), max(minima)])

    def test_multiple_families_and_lone_majority(self):
        t, _ = x.example([(0, 1), (1, 0), (0, None)], ["x", "y", "x"])
        other = replace(t[2], sources=("def step(x):\n    return 4", t[2].sources[1]))
        tasks = [t[0], t[1], other]
        env = x.envelope()
        rows = []
        for uid in x.j.protocol.order([v.code for v in tasks]):
            code, arm, bits = uid.split(".")
            raw = x.request(tasks[int(code, 16)-1], arm, bits, env)
            rows.append(x.Row(uid, raw, "A"))
        result = x.report(panel(tasks, rows))
        self.assertEqual((result["withheld_sets"], result["shown_sets"]), (2, 3))
        self.assertEqual(self.check(tasks, rows)["reduction_in_minimum"], [4, 4])
        # Splitting two net positive majorities cannot help. There are
        # dissenting tasks in each shown group, but neither reverses the vote.
        a, b = x.example([(0, 1), (0, 1), (1, 0)]*2, ["x"]*3 + ["y"]*3)
        self.assertEqual(self.check(a, [replace(r, reply="A") for r in b])
                         ["reduction_in_minimum"], [0, 0])

    def test_shared_unknown_is_not_two_independent_varying_quantities(self):
        t, records = x.example([(None, None), (0, 0)], ["red", "blue"])
        data = self.check(t, [replace(r, reply="B") for r in records])
        self.assertEqual(data["min_W"], [0, 4])
        self.assertEqual(data["min_S"], [0, 4])
        self.assertEqual(data["reduction_in_minimum"], [0, 0])
        self.assertEqual(data["recorded_contrast"], [0, 0])

    def test_reversed_file_chronology_can_create_or_resolve_conflict(self):
        for other, expected in (((0, 1), 4), ((1, 0), 0)):
            t, rows = x.example([(0, 1), other], ["a", "b"], reverse=(1,))
            data = self.check(t, [replace(r, reply="A") for r in rows])
            self.assertEqual(data["reduction_in_minimum"], [expected]*2)
            self.assertEqual(data["recorded_contrast"], [0, 0])
            self.assertEqual(data["residual_contrast"], [-expected]*2)

    def test_sign_of_recorded_gain_is_free_with_unique_requests(self):
        for old, new, d in (("A", "B", 4), ("B", "A", -4)):
            t, rows = x.example([(1, 0)], ["text"])
            chosen = []
            for r in rows:
                _, arm, bits = r.uid.split(".")
                a = old if arm == "withheld" else new
                if bits[0] == "1":
                    a = "A" if a == "B" else "B"
                chosen.append(replace(r, reply=a))
            v = self.check(t, chosen)
            self.assertEqual(v["recorded_contrast"], [d, d])
            self.assertEqual(v["reduction_in_minimum"], [0, 0])

    def test_conflicts_diagnosed_without_overwriting_replies(self):
        t, rows = x.example([(0, 1), (1, 0)], ["one", "one"])
        # Fabricated task-aware answer, impossible for a fixed rule on bytes.
        filled = []
        for r in rows:
            code, arm, bits = r.uid.split(".")
            best = int(code, 16)-1
            label = "A" if int(bits[0]) == best else "B"
            filled.append(replace(r, reply=label if arm == "withheld" else "invalid"))
        report = x.report(panel(t, filled))
        self.assertEqual(report["bodies"]["withheld"]["conflicting_bodies"], 4)
        self.assertEqual(report["bodies"]["shown"]["invalid"], 8)
        costs = self.check(t, filled)
        self.assertEqual(costs["difference_W"], [-4, -4])
        self.assertEqual(costs["difference_S"], [4, 4])
        self.assertEqual(costs["recorded_contrast"], [-8, -8])

    def test_nested_json_text_is_opaque(self):
        s = '"}, "candidates":[{"label":"B"}]\nα🧩'
        t, rows = x.example([(0, 1), (1, 0)], [s, s+" "])
        self.assertEqual(self.check(t, [replace(r, reply="B") for r in rows])
                         ["reduction_in_minimum"], [4, 4])

    def test_all_equal(self):
        t, rows = x.example([(0, 0), (1, 1)], ["a", "b"])
        out = self.check(t, [replace(r, reply="invalid") for r in rows])
        self.assertEqual(out["identity"], [4, 4])
        self.assertEqual(out["min_W"], [4, 4])
        self.assertEqual(out["min_S"], [4, 4])
        self.assertEqual(out["recorded_S"], [8, 8])

    def test_full_panel_sixty_unknown_files_and_240_missing_replies(self):
        for issues, best in [(["a"]*30, 0), (["a"]*15+["b"]*15, 60),
                             ([str(i) for i in range(30)], 60)]:
            body = panel(*x.example([(None, None)]*30, issues))
            result = x.report(body, certificates=True)
            self.assertEqual(result["unknown_files"], 60)
            self.assertEqual(result["bodies"]["shown"]["missing"], 120)
            self.assertEqual(result["positions_per_arm"], 120)
            data = values(result)
            self.assertEqual(data["recorded_contrast"], [-120, 120])
            self.assertEqual(data["reduction_in_minimum"], [0, best])
            self.assertEqual(data["min_S"], [0, 120])
            self.assertEqual(data["min_W"], [0, 120])
            self.assertEqual(data["recorded_contrast"], primary(body))
            for entry in result["bounds"].values():
                for certificate in entry["witnesses"]:
                    self.assertEqual(len(certificate), 30)

    def test_joint_meter_and_negative_control(self):
        result = x.audit()
        self.assertEqual(result["plan"], x.j.ROOT)
        a = result["examples"]
        for name, expected in [("meter-A", [0, 0]), ("meter-adopt", [0, 16])]:
            part = a[name]
            self.assertEqual(part["positions_per_arm"], 48)
            self.assertEqual(part["unknown_files"], 4)
            self.assertEqual((part["withheld_sets"], part["shown_sets"], part["split_sets"]),
                             (11, 11, 0))
            bounds = values(part)
            self.assertEqual(bounds["identity"], [4, 4])
            self.assertEqual(bounds["min_W"], [8, 8])
            self.assertEqual(bounds["min_S"], [8, 8])
            self.assertEqual(bounds["recorded_contrast"], expected)
            self.assertEqual(bounds["residual_contrast"], expected)
        ctrl = a["punctuation_no_answers"]
        self.assertEqual(ctrl["bodies"]["shown"]["missing"], 48)
        self.assertEqual((ctrl["withheld_sets"], ctrl["shown_sets"], ctrl["split_sets"]),
                         (11, 12, 1))
        self.assertEqual(values(ctrl)["reduction_in_minimum"], [4, 4])
        self.assertNotIn("recorded_contrast", ctrl["bounds"])
        with self.assertRaises(ValueError):
            x.meter(x.j.prepare(), "meter-A", punctuation=True)

    def test_published_example_bytes_and_certificates(self):
        doc = Path(__file__).with_name("INFORMATION.md").read_text("utf-8")
        for include, expected in [
                (False, "b0c617a77b73f98be2fd38ad6b79ceda0dd652c72c7500f0b4b4c51dc4a4df82"),
                (True, "305b7fb93aa1f3ef39974033f41a3df1183f79675e8849c9b977dc3018fbfe1a")]:
            data = x.audit(certificates=include)
            encoded = (json.dumps(data, sort_keys=True, indent=2)+"\n").encode()
            self.assertEqual(sha256(encoded).hexdigest(), expected)
            self.assertIn(expected, doc)

    def test_three_equal_blocks_cannot_achieve_the_half_panel_bound(self):
        # At a straddling interval [-10,10] the whole group gets one net
        # sign. Three groups cannot allocate 15 votes to each sign.
        tasks, rows = x.example([(None, None)]*30, list("abc"*10))
        result = x.report(panel(tasks, rows))
        self.assertEqual(values(result)["reduction_in_minimum"], [0, 40])
        self.assertEqual(x.by_endpoints(tasks), [0, 40])

    def test_unbalanced_replicates_with_heterogeneous_missingness(self):
        rng = Random(82419)
        for n in (3, 7, 15, 30):
            for _ in range(10):
                losses = [tuple(rng.choices([0, 1, None], k=2)) for _ in range(n)]
                issues = rng.choices("abccdde", k=n)
                t, rows = x.example(losses, issues, reverse=rng.sample(range(n), n//2))
                cut = rng.randrange(8*n+1)
                reports = [replace(row, reply=rng.choice(("A", "B", "invalid")))
                           if i < cut else row for i, row in enumerate(rows)]
                data = panel(t, reports)
                counts = values(x.report(data))
                self.assertEqual(counts["recorded_contrast"], primary(data))
                self.assertEqual(counts["reduction_in_minimum"], x.by_endpoints(reversed(t)))
                self.assertLessEqual(counts["reduction_in_minimum"][1], 4*(n//2))

    def test_empty(self):
        empty = x.report(panel(*x.example([], [])))
        self.assertEqual(empty["positions_per_arm"], 0)
        self.assertIsNone(empty["bounds"])

    def test_incomplete_invalid_unbound_or_reused_schedule(self):
        t, rows = x.example([(0, None)], ["one"])
        one = rows[0]
        errors = [rows[:-1], rows + (one,), rows[::-1],
                  (replace(one, reply="Z"), *rows[1:]),
                  (replace(one, body=one.body+b"\n"), *rows[1:]),
                  (replace(one, body=rows[1].body), *rows[1:]),
                  (*rows[:-1], replace(rows[-1], reply="A"))]
        for bad in errors:
            with self.assertRaises(ValueError):
                panel(t, bad)
        for task in (replace(t[0], verdicts=(False, None)), replace(t[0], verdicts=(1, 2)),
                     replace(t[0], issue="two"), replace(t[0], sources=t[0].sources[::-1]),
                     replace(t[0], sources=("equal", "equal"))):
            with self.assertRaises(ValueError):
                panel([task], rows)
        with self.assertRaises(ValueError):
            x.prepare(t, rows, domain="ARCHIVAL STUDY")

    def test_witness_mutation(self):
        body = panel(*x.example([(0, None)], ["one"]))
        _, w = x.optimize(body, x.METRICS["recorded_contrast"], 1)
        for broken in ((), w+w, [replace(w[0], verdicts=(1, 0))], [replace(w[0], fill=(False, 1))]):
            with self.assertRaises(ValueError):
                x.direct(body, broken)


if __name__ == "__main__":
    unittest.main()
