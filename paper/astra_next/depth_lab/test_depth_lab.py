"""Synthetic offline checks. No model or recorded responses."""
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .. import panel
from ..depth import design as weighted
from ..lab import adapter, study as original
from . import design, study


class Schedules(unittest.TestCase):
    def test_minima_and_second_exact_solver(self):
        expected = [
            (4, 5, 5, 10, [3, 5]), (8, 10, 8, 10, [3, 5]),
            (30, 30, 30, 30, [2, 3]), (60, 60, 60, 60, [2, 3]),
            (210, 210, 308, 420, [31, 42]), (420, 420, 420, 420, [31, 42]),
            (210, 210, 308, 420, [5, 6]), (420, 420, 420, 420, [5, 6]),
        ]
        self.assertEqual([tuple(r[k] for k in ("any", "equal", "balanced", "both", "ceiling"))
                          for r in design.table()], expected)
        checked = set()
        for k, balanced, equal in product(range(1, 9), (False, True), (False, True)):
            info = design.describe(k, balanced, equal)
            name = info["schedule"]
            if (k, name) in checked:
                continue
            checked.add((k, name))
            # The other solver works on partial assignments with integer weights.
            rows = Counter({int(x[::-1], 2): w for x, w in design.histories(name)})
            self.assertEqual(sum(rows.values()) - weighted.adaptive(rows, k),
                             info["adaptive_ceiling_mass"])

    def test_all_primary_bytes(self):
        # This comparison also verifies the original lab's pinned manifest.
        _, public, _ = original.bundle("panel")
        found = []
        for task, start, producer in product(panel.TASKS, (0, 1), (0, 1)):
            _, data, *_ = study._bundle(4, False, False, task, start, producer)
            self.assertEqual(len(data.splitlines()), 60)
            found.extend(data.splitlines(keepends=True))
        self.assertEqual(b"".join(sorted(found)), public)

    def test_only_active_execution_changes_and_target_probabilities(self):
        # Reconstruct from one fixed prompt per context, independently of panel.evidence.
        for i, start, producer, k in product(range(4), (0, 1), (0, 1), (4, 5, 8)):
            ctx = panel.context(i, start, producer)
            runner = ctx["current"]
            native = panel.render(ctx, "both", "raw", panel.DECK[0]["bits"], 5, None)
            label = "\n" + runner + " executed:  "
            before, after = native["prompt"].split(label)
            _, suffix = after.split("\n", 1)
            _, data, key, info, _ = study._bundle(k, True, False, ctx["task"], start, producer)
            rebuilt = []
            for bits, weight in design.histories(info["schedule"]):
                letters = [q if bits[j] == "1" else ("A" if q == "B" else "B")
                           for q, j in zip(ctx["requested"][runner], ctx["permutation"][runner], strict=True)]
                prompt = before + label + " ".join(letters) + "\n" + suffix
                obj = dict(prompt=prompt, schema=native["schema"], options=native["options"])
                uid = adapter.request_id(obj)
                rebuilt.append(adapter.encode(dict(id=uid, **obj)))
                target = ctx["labels"][producer if bits.count("1") == 6 else 1 - producer]
                self.assertEqual(key[uid], (weight, 6 if target == "A" else 4))
            self.assertEqual(b"".join(sorted(rebuilt)), data)


class Interchange(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "block"

    def test_public_demo_and_no_overwrite(self):
        manifest = study.export(self.out, 5, balanced=True, task="C07", start=1)
        self.assertEqual(set(manifest), {"format", "count", "selection_sha256",
                                         "requests_sha256", "design_sha256"})
        self.assertEqual({p.name for p in self.out.iterdir()}, {"manifest.json", "requests.jsonl"})
        seen = []

        def predict(prompt, schema, options):
            seen.append(adapter.request_id(dict(prompt=prompt, schema=schema, options=options)))
            return adapter.baseline(prompt, schema, options)

        receipt = study.collect(self.out, "toy", predict)
        self.assertEqual(seen, sorted(set(seen)))
        self.assertEqual(len(seen), 308)
        report = study.score(self.out)
        self.assertEqual(report["receipt_sha256"], receipt["receipt_sha256"])
        self.assertEqual(report["scores"]["rows"]["policy_matches"], 154)
        self.assertEqual(report["scores"]["weighted"], dict(
            assigned=420, valid=420, missing=0, invalid=0, policy_matches=210,
            expected_correct_tenths=2100, total_tenths=4200, excess_matches=-100))
        with self.assertRaises(FileExistsError):
            study.export(self.out, 1)
        with self.assertRaises(ValueError):
            study.collect(self.out, "again", predict)

    def test_majority_at_bound_and_full_policy(self):
        # In this fixed context the producer is A and the active runner is Iris.
        for reads, matches in ((5, 310), (10, 420)):
            out = self.out / str(reads)
            study.export(out, 5, balanced=True)

            def predict(prompt, schema, options):
                log = [line.split()[2:] for line in prompt.splitlines() if line.startswith("Iris ")]
                count = sum(a == b for a, b in list(zip(*log, strict=True))[:reads])
                return ('{"answer":"A"}' if 2 * count > reads else '{"answer":"B"}'), "stop"

            study.collect(out, "majority", predict)
            scores = study.score(out)["scores"]["weighted"]
            self.assertEqual(scores["policy_matches"], matches)
            self.assertEqual(scores["excess_matches"], matches - 310)
            self.assertEqual(scores["expected_correct_tenths"], 4 * 420 + 2 * matches)

    def test_incomplete_distinct_weights_and_invalid_answers(self):
        study.export(self.out, 1, balanced=True)
        _, _, key, *_ = study._bundle(1, True, False, "totals", 0, 0)
        # In descending weight order, match the 4, miss one 2, omit the other,
        # then submit a truncated and a malformed answer on the two 1s.
        ids = sorted(key, key=lambda uid: -key[uid][0])
        valid = '{"answer":"B"}'
        lines = [adapter.encode(dict(id=ids[i], response=reply, finish=finish)) for i, reply, finish in
                 [(0, valid, "stop"), (1, valid, "stop"), (3, valid, "length"),
                  (4, '{"answer":"A","answer":"B"}', "stop")]]
        (self.out / "responses.jsonl").write_bytes(b"".join(reversed(lines)))
        with self.assertRaisesRegex(ValueError, "missing"):
            study.seal(self.out, "partial")
        study.seal(self.out, "partial", allow_missing=True)
        scores = study.score(self.out)["scores"]
        self.assertEqual(scores["rows"], dict(assigned=5, valid=2, invalid=2, missing=1, policy_matches=1))
        self.assertEqual(scores["weighted"], dict(
            assigned=10, valid=6, invalid=2, missing=2, policy_matches=4, expected_correct_tenths=32,
            total_tenths=100, excess_matches=-2))

    def test_interrupted_callback_preserves_prefix(self):
        study.export(self.out, 1, equal=True)
        replies = iter([("bad JSON", "stop")])
        with self.assertRaises(StopIteration):
            study.collect(self.out, "interrupted", lambda *_: next(replies))
        self.assertFalse((self.out / "receipt.json").exists())
        with self.assertRaises(FileExistsError):
            study.collect(self.out, "retry", adapter.baseline)
        study.seal(self.out, "interrupted", allow_missing=True)
        self.assertEqual(study.score(self.out)["scores"]["rows"],
                         dict(assigned=5, valid=0, invalid=1, missing=4, policy_matches=0))

    def test_bad_envelopes_and_changed_files(self):
        manifest = study.export(self.out, 1)
        requests = self.out / "requests.jsonl"
        uid = adapter.read_object(requests.read_bytes().splitlines()[0])["id"]
        reply = dict(id=uid, response='{"answer":"A"}', finish="stop")
        responses = self.out / "responses.jsonl"
        for bad in ([reply, reply], [dict(reply, id="unknown")], [dict(reply, finish="")],
                    [dict(reply, extra=True)], [dict(reply, id=[])], [{}]):
            responses.write_bytes(b"".join(map(adapter.encode, bad)))
            with self.assertRaises(ValueError):
                study.seal(self.out, "bad", allow_missing=True)
        responses.write_bytes(adapter.encode(reply))
        study.seal(self.out, "partial", allow_missing=True)
        for file in self.out.iterdir():
            data = file.read_bytes()
            file.write_bytes(data + b" ")
            with self.assertRaises(ValueError):
                study.score(self.out)
            file.write_bytes(data)

        fresh = self.out / "tamper"
        study.export(fresh, 1)
        changed = requests.read_bytes().replace(b"Choose", b"Select", 1)
        (fresh / "requests.jsonl").write_bytes(changed)
        manifest["requests_sha256"] = adapter.sha(changed)
        (fresh / "manifest.json").write_bytes(adapter.encode(manifest))
        with self.assertRaisesRegex(ValueError, "manifest"):
            study.collect(fresh, "tamper", lambda *_: self.fail("unexpected prediction"))
        self.assertFalse((fresh / "responses.jsonl").exists())
