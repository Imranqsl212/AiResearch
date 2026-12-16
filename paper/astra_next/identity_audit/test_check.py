"""Synthetic policies and complete independent prompt fixtures, no responses or run files."""
from itertools import product
import json
from pathlib import Path
import sys
import unittest

if __package__:
    from . import check as c
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check as c


def render():
    # Deliberately different project ordering. Generate only strings, with no schedule metadata.
    for idx, (project, record) in enumerate(sorted(c.catalog().items())):
        for shared, q, bg in product((False, True), (9, 1), "BA"):
            args, _, outputs = record[2+int(shared)]
            if idx % 2:
                outputs = outputs[::-1]
            table = {label: c.wire(x) for label, x in zip("AB", outputs, strict=True)}
            order = "BA" if idx >= 15 else "AB"
            for tag, truth in (("?", "A"), ("?", "B"), ("A", "A"), ("B", "B")):
                if shared and tag == "?" and truth == "B":
                    continue
                lines = dict(c.FIXED)
                lines[0] = "Package = " + project
                lines[2] = ("For either request, the runner executes the requested mode with probability "
                            f"{q}/10 and the other mode otherwise.")
                lines[4] = "Arguments (JSON array) = "+c.wire(args)
                for i, k in enumerate(order):
                    lines[5+i] = f"Mode {k} returns {table[k]}"
                lines[7] = "Current return = "+table[truth]
                offset = int(idx % 4 > 1)
                lines[10+offset] = "Current producer = "+tag
                lines[11-offset] = "Background producer = "+bg
                prompt = "\n".join(lines[k] for k in range(15))
                answer = "ASK" if shared and tag == "?" else "AB"["AB".index(truth) ^ int(q == 1)]
                yield prompt, answer


def received(choice):
    return {"status": "received", "finish": "stop", "response": json.dumps({"answer": choice})}


class TestIdentity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(render())
        cls.solved = [(s, received(k)) for s, k in cls.rows]

    def test_ideal(self):
        r = c.audit(reversed(self.solved))
        self.assertEqual(r["solved"], 29)
        self.assertEqual((r["stamp"]["six_solved"], r["stamp"]["both_solved"]), (58, 29))
        self.assertTrue(r["stamp"]["verdict"])
        for t in r["stamp"]["by_q"].values():
            self.assertEqual((t["actual"], t["reassigned"], t["difference"]), (116, 580, 464))
        self.assertTrue(r["directional"])
        self.assertEqual(r["differences"], dict(shared=[464]*2, distinct=[0]*2, interaction=[464]*2))
        self.assertEqual(r["owners"]["differences"]["interaction"], [896]*2)
        self.assertEqual(r["leave_one_out"]["extrema"]["shared"], [448]*2)
        self.assertEqual([r["by_q"][i]["differences"]["interaction"] for i in (1, 9)], [[232]*2]*2)
        self.assertEqual([r["edges"][k]["changed"] for k in ("background", "q", "shared_tag", "disclose")],
                         [0, 348, 116, 232])
        self.assertTrue(all(edge["both_optimal"] == edge["physical"] for edge in r["edges"].values()))
        for name, x in r["cells"].items():
            self.assertEqual(x["hits"], 232)
            self.assertEqual(x["cost"], x["optimal_cost"])
            self.assertEqual(x["physical"], 116 if name == "shared_hidden" else 232)
            self.assertEqual(x["ask"], 232 if name == "shared_hidden" else 0)

    def test_all_missing(self):
        r = c.audit((s, None) for s, _ in self.rows)
        self.assertIsNone(r["directional"])
        self.assertEqual(r["missing"], 812)
        self.assertEqual(r["differences"]["interaction"], [-4640, 4640])
        self.assertTrue(all(t["cost_bounds"] == [0, 2320] for t in r["cells"].values()))

    def test_one_missing_hidden(self):
        missing = next(i for i, (_, y) in enumerate(self.rows) if y == "ASK")
        pairs = list(self.solved)
        pairs[missing] = (pairs[missing][0], None)
        r = c.audit(pairs)
        self.assertIsNone(r["directional"])
        self.assertEqual(r["solved"], 28)
        self.assertEqual(r["cells"]["shared_hidden"]["cost_bounds"], [690, 710])
        self.assertEqual(r["cells"]["shared_hidden"]["hits_bounds"], [230, 232])
        self.assertEqual(r["differences"]["interaction"], [458, 478])

    def test_invalid(self):
        for response in ('{"answer":"a"}', '{"answer":"A","answer":"A"}', '{"answer":"B","x":1}',
                         "", '["A"]', '{"answer":["A"]}'):
            self.assertIsNone(c.answer(dict(received("A"), response=response)))
        self.assertIsNone(c.answer(dict(received("B"), status="pending")))
        self.assertIsNone(c.answer(dict(received("B"), finish="length")))
        self.assertEqual(c.answer(dict(received("A"), response=' \n{"answer":"ASK"}  ')), "ASK")
        r = c.audit((s, received("BAD")) for s, _ in self.rows)
        self.assertEqual(r["fallback"], r["controls"]["ask"])
        self.assertTrue(all(x["cost"] == 2320 and x["hits"] == 0 for x in r["cells"].values()))
        self.assertFalse(r["directional"])

    def test_owner_weights(self):
        result = c.audit((s, received("A") if c.facts(s)["case"].startswith("github.com/pallets/") else a)
                         for s, a in self.solved)
        self.assertEqual(result["differences"]["interaction"], [432]*2)
        self.assertEqual(result["owners"]["differences"]["interaction"], [864]*2)
        self.assertEqual(result["leave_one_out"]["extrema"]["interaction"], [416, 432])
        self.assertEqual(result["solved"], 27)

    def test_worlds_with_partial_returns(self):
        pairs = []
        expected = {k: dict(ask=0, hits=0, cost=0, missing_weight=0) for k in c.CELLS}
        for i, (prompt, y) in enumerate(self.rows):
            action = [None, "A", "B", "ASK", "bad", y, y][i % 7]
            pairs.append((prompt, None if action is None else received(action)))
            f = c.facts(prompt)
            slot = expected[c.cell(f)]
            latent = "AB" if f["producer"] == "?" else f["producer"]
            requests = [label if j < f["q"] else ("A" if label == "B" else "B")
                        for label in latent for j in range(10)]
            if action is None:
                slot["missing_weight"] += len(latent)
            elif action not in c.LABELS:
                slot["cost"] += len(requests)
            else:
                slot["ask"] += len(latent)*int(action == "ASK")
                slot["hits"] += len(latent)*int(action == y)
                slot["cost"] += 3*len(latent) if action == "ASK" else sum(k != action for k in requests)
        report = c.audit(pairs)
        for label, values in expected.items():
            for field, expected_count in values.items():
                self.assertEqual(report["cells"][label][field], expected_count)
        self.assertIsNone(report["directional"])
        self.assertIsNone(report["stamp"]["verdict"])

    def test_stamp_counterexample(self):
        # Shared hidden is precisely the class for which ASK is optimal.
        out = c.audit((s, received("A" if y == "ASK" else "ASK")) for s, y in self.rows)
        self.assertTrue(out["directional"])
        self.assertEqual(out["differences"], out["controls"]["oracle"]["differences"])
        self.assertFalse(out["stamp"]["verdict"])
        for t in out["stamp"]["by_q"].values():
            self.assertEqual((t["actual"], t["difference"]), (348, 0))

    def test_sparse_tag_user(self):
        # Use the current tag only on shared displays with tag A. No project lookup.
        def sparse(x):
            if x["shared"] and x["tag"] == "A":
                return "A" if x["q"] == 9 else "B"
            return "ASK"

        result = c.audit((s, received(sparse(c.facts(s)))) for s, _ in self.rows)
        self.assertTrue(result["directional"] and result["stamp"]["verdict"])
        self.assertEqual(result["stamp"]["six_solved"], 0)
        self.assertEqual(result["differences"]["interaction"], [232]*2)
        for r in result["stamp"]["by_q"].values():
            self.assertEqual((r["actual"], r["reassigned"], r["difference"]), (232, 464, 232))

    def test_minimum_tag_use(self):
        result = c.check_sparse(s for s, _ in self.rows)
        self.assertEqual(result["differences"], dict(shared=[4, 4], distinct=[0, 0], interaction=[4, 4]))
        self.assertEqual(result["solved"], 0)

    def test_stamp_strict_both_fidelities(self):
        inputs = [(c.facts(s), action) for s, action in self.rows]
        following = c.stamp([(x, "ASK" if x["tag"] == "?" else x["tag"]) for x, _ in inputs])
        self.assertEqual([following["by_q"][q]["difference"] for q in (1, 9)], [-464, 464])
        self.assertFalse(following["verdict"])
        for errors in (28, 29):
            bad = 0
            chosen = []
            for x, action in inputs:
                if x["shared"] and x["q"] == 9 and x["tag"] != "?" and bad < errors:
                    action = "B" if action == "A" else "A"
                    bad += 1
                chosen.append((x, action))
            r = c.stamp(chosen)
            self.assertEqual(r["by_q"][9]["actual"], 116+8*errors)
            self.assertTrue(r["by_q"][9]["difference"] > 0)
            self.assertEqual(r["verdict"], errors == 28)

    def test_bad_prompts(self):
        s, _ = self.rows[0]
        self.assertEqual(c.facts(s)["producer"], "A")
        with self.assertRaises(ValueError):
            c.facts(s.replace("Current producer = ?", "Current producer = B"))
        with self.assertRaises(ValueError):
            c.facts(s.replace("total cost of 3.", "total cost of 4."))
        with self.assertRaises(ValueError):
            c.audit(self.solved + self.solved[:1])
        with self.assertRaises(ValueError):
            c.audit((s.replace('{"z":3,"a":2}', '{"a":2,"z":3}'), a) for s, a in self.solved)

    def test_missing_producer(self):
        group = [c.facts(s) for s, y in self.rows if y == "ASK"]
        self.assertEqual(len(group), 116)
        self.assertTrue(all(x["producer"] == x["tag"] == "?" and x["shared"] for x in group))


if __name__ == "__main__":
    unittest.main()
