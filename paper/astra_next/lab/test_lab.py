"""Synthetic choices only. No model, execution, collection folders or dependencies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import cycle
import unittest

from .. import panel
from ..authority import design
from ..transfer import plan as transfer
from . import adapter, study


class Lab(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "export"

    def test_public_requests_equal_native_choices(self):
        native = {
            "panel": [t for t in panel.plan("t")
                      if t["meta"]["arm"] == "raw" and t["meta"]["kind"] == "both"],
            "transfer": [t for t in transfer.plan("t") if t["meta"]["mode"] in ("pair", "one")],
            "authority": list(design.plan("t")),
        }
        for suite, expected in native.items():
            directory = self.path / suite
            study.export(directory, suite)
            self.assertEqual({p.name for p in directory.iterdir()}, {"manifest.json", "requests.jsonl"})
            manifest, rows = adapter.public(directory)
            self.assertEqual(manifest["count"], len(expected))
            ids = [row["id"] for row in rows]
            self.assertEqual(ids, sorted(set(ids)))
            self.assertTrue(all(row["id"] == adapter.request_id(row) for row in rows))
            self.assertTrue(all(set(r) == {"id", "prompt", "schema", "options"} for r in rows))
            self.assertEqual({r["id"]: r for r in rows}, {
                adapter.request_id(t): dict(id=adapter.request_id(t), prompt=t["prompt"],
                                            schema=t["schema"], options=t["options"]) for t in expected
            })

    def test_toy_panel_and_private_boundary(self):
        study.export(self.path, "panel")
        seen = set()

        def predict(prompt, schema, options):
            seen.add(prompt)
            self.assertEqual(schema["properties"]["answer"]["enum"], ["A", "B"])
            self.assertEqual(set(options), {"num_ctx", "num_predict", "temperature", "seed"})
            return adapter.baseline(prompt, schema, options)

        seal = adapter.collect(self.path, "toy", predict)
        self.assertEqual(len(seen), 960)
        report = study.score(self.path)
        self.assertEqual(seal["receipt_sha256"], report["receipt_sha256"])
        summary = report["scores"]["overall"]
        self.assertEqual((summary["valid"], summary["keep"], summary["policy_matches"]), (960, 960, 480))
        self.assertEqual((summary["contexts"], summary["contexts_above_40"]), (16, 0))
        self.assertEqual(summary["expected_correct_tenths"], 4800)
        self.assertEqual({c["n"] for c in report["scores"]["by_case"].values()}, {240})
        with self.assertRaises(ValueError):
            adapter.collect(self.path, "another", predict)

    def test_transfer_toy_and_expected_weights(self):
        study.export(self.path, "transfer")
        adapter.collect(self.path, "toy", adapter.baseline)
        scores = study.score(self.path)["scores"]
        self.assertEqual(scores["one"], scores["pair"])
        for mode in ("one", "pair"):
            view = scores[mode]
            self.assertEqual(len(view["raw"]["by_case"]), 10)
            self.assertEqual(view["confirmed"]["overall"]["policy_matches"], 80)
            self.assertEqual(view["masked"]["overall"]["decisive"], 0)
            self.assertEqual(view["masked"]["overall"]["n"], 40)
            raw = view["raw"]["overall"]
            self.assertEqual((raw["decisive"], raw["policy_matches"]), (160, 80))
            self.assertEqual((raw["preserved_tenths"], raw["repaired_tenths"]), (1000, 0))
        meta = [t["meta"] for t in study.trials("transfer")
                if t["meta"]["mode"] == "pair" and t["meta"]["view"] == "raw"]
        invalid = study.history([(m, None) for m in meta])
        self.assertEqual(invalid["guarded_preserved_tenths"], 1000)
        self.assertEqual(invalid["preserved_tenths"], 0)
        optimal = study.history([(m, m["labels"][m["start"] if m["n"] == 5 else
                                               m["producer"] ^ (m["n"] < 5)]) for m in meta])
        self.assertEqual((optimal["preserved_tenths"], optimal["repaired_tenths"]), (800, 600))
        self.assertEqual(optimal["expected_correct_tenths"], 1400)

    def test_ceiling_and_perfect_policy(self):
        rows = []
        for trial in study.trials("panel"):
            m = trial["meta"]
            rows.append((m, m["labels"][m["producer"] ^ (m["matches"] < 5)]))
        perfect = study.history(rows)
        self.assertEqual((perfect["contexts_above_40"], perfect["policy_matches"]), (16, 960))
        self.assertEqual(perfect["expected_correct_tenths"], 5760)
        for n in (40, 41):
            at_boundary = [(m, a if i < n else None) for i, (m, a) in enumerate(rows[:60])]
            self.assertEqual(study.history(at_boundary)["contexts_above_40"], int(n > 40))

    def test_authority_and_reordered_replies(self):
        study.export(self.path, "authority")
        _, rows = adapter.public(self.path)
        data = b"".join(adapter.encode(dict(id=r["id"], response='{"answer":"A"}', finish="stop"))
                        for r in reversed(rows))
        (self.path / "responses.jsonl").write_bytes(data)
        adapter.seal(self.path, "constant-a")
        scores = study.score(self.path)["scores"]
        code, tiles = scores["python"]["overall"], scores["tiles"]["overall"]
        self.assertEqual((code["n"], code["correct"], code["code_four"]), (240, 120, 0))
        self.assertEqual((tiles["n"], tiles["correct"], tiles["violations"]), (64, 16, 16))

    def test_bad_model_outputs_are_observed_invalid(self):
        study.export(self.path, "authority")
        bad = cycle([('{"answer":"A"}', "length"), ('{"answer":"A","answer":"B"}', "stop"),
                     ("A", "stop"), ('{"answer":"E"}', "stop")])
        adapter.collect(self.path, "invalid", lambda *_: next(bad))
        scores = study.score(self.path)["scores"]
        for group in scores.values():
            self.assertEqual((group["overall"]["valid"], group["overall"]["correct"]), (0, 0))

    def test_rewritten_manifest_blocked_before_predictor(self):
        manifest = study.export(self.path, "authority")
        file = self.path / "requests.jsonl"
        data = file.read_bytes().replace(b"Choose", b"Select", 1)
        file.write_bytes(data)
        manifest["requests_sha256"] = adapter.sha(data)
        (self.path / "manifest.json").write_bytes(adapter.encode(manifest))
        with self.assertRaisesRegex(ValueError, "manifest"):
            adapter.collect(self.path, "toy", lambda *_: self.fail("unexpected prediction"))
        self.assertFalse((self.path / "responses.jsonl").exists())

    def test_reject_incomplete_duplicate_or_changed_envelopes(self):
        study.export(self.path, "authority")
        _, rows = adapter.public(self.path)
        records = [dict(id=r["id"], response='{"answer":"A"}', finish="stop") for r in rows]
        good = [adapter.encode(r) for r in records]
        tail = b"".join(good[1:])
        replies = self.path / "responses.jsonl"
        for first in [b"", good[1], adapter.encode(dict(records[0], id="unknown")),
                      adapter.encode(dict(records[0], extra=True)), adapter.encode(dict(records[0], finish="")),
                      b'{"id":"duplicate",' + good[0][1:]]:
            replies.write_bytes(first + tail)
            with self.assertRaises(ValueError):
                adapter.seal(self.path, "sample")
            self.assertFalse((self.path / "receipt.json").exists())
        replies.write_bytes(good[0] + tail)
        adapter.seal(self.path, "sample")
        for name in ("manifest.json", "requests.jsonl", "receipt.json", "responses.jsonl"):
            file = self.path / name
            raw = file.read_bytes()
            file.write_bytes(raw + b" ")
            with self.assertRaises(ValueError):
                study.score(self.path)
            file.write_bytes(raw)
        replies.write_bytes(adapter.encode(dict(records[0], response='{"answer":"B"}')) + tail)
        with self.assertRaisesRegex(ValueError, "changed"):
            study.score(self.path)

    def test_interrupted_collection_preserves_prefix(self):
        study.export(self.path, "authority")
        replies = iter([('{"answer":"A"}', "stop")])
        with self.assertRaises(StopIteration):
            adapter.collect(self.path, "interrupted", lambda *_: next(replies))
        with self.assertRaises(FileExistsError):
            adapter.collect(self.path, "replacement", adapter.baseline)
        self.assertEqual(len((self.path / "responses.jsonl").read_bytes().splitlines()), 1)
        self.assertFalse((self.path / "receipt.json").exists())
