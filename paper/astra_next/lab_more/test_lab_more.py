"""Synthetic answers and immutable plans only. No recorded model observations."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from ..clarify import plan as ask
from ..clarify import score as selector
from ..forecast import study as forecasts
from ..priors import design
from ..lab import adapter as original
from . import adapter, study


def answer(uid, value, finish="stop"):
    return dict(id=uid, response=json.dumps({"answer": value}), finish=finish)


class LabMoreTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = {suite: study.bundle(suite) for suite in adapter.MANIFESTS}

    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.path = Path(work.name) / "unit"

    def prepare(self, suite):
        self.path.mkdir()
        manifest, data, key = self.templates[suite]
        (self.path / "manifest.json").write_bytes(adapter.encode(manifest))
        (self.path / "requests.jsonl").write_bytes(data)
        return key

    def issue(self, rows):
        with (self.path / "responses.jsonl").open("xb") as stream:
            for row in rows:
                stream.write(adapter.encode(row))

    def test_frozen_order_and_public_boundary(self):
        self.assertTrue(set(adapter.MANIFESTS).isdisjoint(original.MANIFESTS))
        for suite, n in (("clarify", 1000), ("forecast", 400), ("priors", 480)):
            manifest, data, key = self.templates[suite]
            self.assertEqual(len(key), n)
            self.assertEqual((manifest, data), study.bundle(suite, "g")[:2])
            rows = [json.loads(line) for line in data.splitlines()]
            self.assertEqual([r["id"] for r in rows], sorted(key))
            for r in rows:
                self.assertEqual(set(r), {"id", "prompt", "schema", "options"})
                self.assertEqual(r["id"], original.request_id(r))
            plan = {"clarify": ask.plan, "forecast": forecasts.plan, "priors": design.plan}[suite]
            expected = [r for r in plan("t") if r["meta"].get("stage") != "ticket"]
            self.assertEqual([original.request_id(r) for r in expected], list(key))

    def test_public_callback_and_demo(self):
        manifest = study.export(self.path, "clarify")
        self.assertEqual(manifest["count"], 1000)
        self.assertEqual({p.name for p in self.path.iterdir()}, {"manifest.json","requests.jsonl"})
        prompts = set()

        def predictor(prompt, schema, options):
            self.assertNotIn("Implementation order.", prompt)
            self.assertEqual(set(schema["properties"]["answer"]["enum"]), {"ASK","LOG","A","B"})
            self.assertEqual(set(options), {"seed","num_ctx","temperature","num_predict"})
            prompts.add(prompt)
            return adapter.baseline(prompt, schema, options)

        result = adapter.collect(self.path, "synthetic", predictor)
        self.assertEqual(len(prompts), 1000)
        report = study.score(self.path)
        self.assertEqual(result["receipt_sha256"], report["receipt_sha256"])
        standard = report["scores"]["arms"]["standard"]["all"]
        self.assertEqual((standard["optimal"], standard["questions"], standard["rows"]), (40,0,200))
        self.assertEqual(standard["selection"]["observed"]["mean_loss"], 50)
        self.assertNotIn("implementation", standard)
        with self.assertRaises(FileExistsError):
            study.export(self.path, "clarify")
        with self.assertRaises(ValueError):
            adapter.collect(self.path, "second", predictor)

    def test_selector_matches_native_on_synthetic_records(self):
        rows = [r["meta"] for r in self.templates["clarify"][2].values() if r["meta"]["arm"]=="standard"]
        actions = ("ASK","LOG","A","B",None)
        data = [dict(m, action=actions[i%5]) for i,m in enumerate(rows)]
        # Native direct_coverage counts implemented outcomes, so compare against ideal tickets.
        ideal = {(m["uid"],m["start"],1-m["start"]):dict(valid=True,joint=1-m["start"]) for m in rows}
        target = selector.summary(data,ideal)
        actual = study._selectors(data)
        for k in ("rows", "optimal", "questions", "actions", "selection"):
            self.assertEqual(actual[k],target[k])
        self.assertEqual(actual["selection_direct_coverage"],target["direct_coverage"])
        self.assertEqual(actual["matched_budget"],target["matched_budget"]["selection"])
        self.assertEqual(actual["actions"]["invalid"],40)

    def test_client_value_and_timeout(self):
        key = self.prepare("clarify")
        self.issue(answer(uid,"ASK") for uid in reversed(key))
        adapter.seal(self.path,"ask")
        arms = study.score(self.path)["scores"]["arms"]
        for name,expected in (("standard",22), ("cheap",12.4), ("expensive",30), ("unavailable",30)):
            arm = arms[name]["all"]
            self.assertEqual(arm["selection"]["threshold"]["mean_loss"],expected)
            self.assertEqual(arm["questions"],200)
        self.assertEqual(arms["standard"]["all"]["selection"]["observed"]["mean_loss"],30)
        self.assertEqual(arms["unavailable"]["all"]["selection"]["observed"]["mean_loss"],70)

    def test_perfect_forecast_and_bad_number(self):
        key = self.prepare("forecast")
        self.issue(answer(uid, str(forecasts.probability(t["meta"])) if t["meta"]["view"]=="raw" else 5)
                   for uid,t in key.items())
        adapter.seal(self.path,"synthetic-grid")
        scores = study.score(self.path)["scores"]
        raw = scores["views"]["raw"]["all"]
        self.assertEqual((raw["exact"],raw["expected_Brier"],raw["excess"]),(200,.182,0))
        filled = scores["views"]["count"]["all"]
        self.assertEqual((filled["invalid"],filled["expected_Brier"],filled["coverage_penalized"]),
                         (200,None,1))
        self.assertEqual(scores["pairs"],{"missing":200})

    def test_overwritten_or_extra_response_ids(self):
        key = self.prepare("forecast")
        items = [answer(uid,"5") for uid in key]
        self.issue(items)
        adapter.seal(self.path,"constant")
        scores = study.score(self.path)["scores"]["views"]["raw"]["all"]
        self.assertEqual((scores["exact"],scores["expected_Brier"],scores["excess"]),(40,.25,.068))
        path = self.path/"responses.jsonl"
        for changes in (items[:-1],items+[items[0]],items+[answer("extra","5")],
                        items[:-1]+[answer(items[-1]["id"],"6")]):
            path.write_bytes(b"".join(adapter.encode(r) for r in changes))
            with self.assertRaises(ValueError):
                adapter.verify(self.path)

    def test_priors_use_physical_modes_without_external_attribution(self):
        key = self.prepare("priors")
        self.issue(answer(uid, m["labels"][design.predict(m).optimal[0]])
                   for uid,t in key.items() for m in (t["meta"],))
        adapter.seal(self.path,"other-model")
        report = study.score(self.path)
        self.assertEqual(report["receipt"]["model"],"other-model")
        self.assertNotIn("profile",report["scores"])
        summary = report["scores"]["pooled"]
        self.assertEqual(summary["choices"]["optimal"],480)
        self.assertEqual(summary["physical"]["all_four_optimal"],120)
        self.assertEqual(summary["renaming"]["same_mode"],240)
        self.assertEqual(summary["choices"]["mean_regret_bounds"],[0,0])

    def test_invalid_or_truncated_response_cannot_score(self):
        self.prepare("priors")
        adapter.collect(self.path,"truncated",lambda *_: ('{"answer":"B"}',"length"))
        result = study.score(self.path)
        combined = result["scores"]["pooled"]
        self.assertEqual(result["truncated"],480)
        self.assertEqual(combined["choices"]["invalid"],480)
        self.assertEqual(combined["pairs"]["signed_bounds"],[-1,1])
        self.assertEqual(combined["choices"]["optimal"],0)

    def test_manifest_and_prompt_changes_block_collection(self):
        self.prepare("forecast")
        for name in ("manifest.json","requests.jsonl"):
            path = self.path/name
            raw = path.read_bytes()
            path.write_bytes(raw+b"\n")
            with self.assertRaises(ValueError):
                adapter.collect(self.path,"never",lambda *_: self.fail("called after drift"))
            self.assertFalse((self.path/"responses.jsonl").exists())
            path.write_bytes(raw)

    def test_failure_keeps_partial_unsealed_file(self):
        self.prepare("priors")

        def interrupted(*args):
            raise RuntimeError("synthetic interruption")

        with self.assertRaises(RuntimeError):
            adapter.collect(self.path, "unit", interrupted)
        self.assertFalse((self.path/"receipt.json").exists())
        with self.assertRaises(ValueError):
            adapter.seal(self.path,"unit")
        with self.assertRaises(FileExistsError):
            adapter.collect(self.path,"never",adapter.baseline)
