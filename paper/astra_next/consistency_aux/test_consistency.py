"""Pair generated assignments with fabricated decisions. No actual logs or ticket grading."""
from copy import deepcopy
from fractions import Fraction
import gzip
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .. import authority as desks
from ..clarify import score as queries
from ..forecast import study as numbers
from .. import priors as beliefs
from ..recount_aux import authority, cards, clarify, forecast, priors
from ..recount_aux.__main__ import _number
from ..recount_aux.common import resources
from ..recount_aux.receipts import Choice, PINS
from . import __main__ as cli
from .check import Audit


def synthetic(study, tag, invalid=None):
    """Use the fixed design constructors only. All actions and timing data are invented."""
    name = study + "_" + tag
    modules = {"authority": (desks, authority), "clarify": (queries, clarify),
               "forecast": (numbers, forecast), "priors": (beliefs, priors)}
    primary, other = modules[study]
    rows, choices, pairs, panel = [], [], [], None
    rng = random.Random(name)
    for i, assignment in enumerate(primary.plan(tag)):
        row = dict(assignment, trial_id=f"synthetic-{i}")
        rows.append(row)
        if row["meta"].get("stage") == "ticket":
            continue
        label = rng.choice(row["schema"]["properties"]["answer"]["enum"])
        missing = rng.randrange(13) == 1 if invalid is None else invalid
        receipt = dict(response=json.dumps({"answer": label}), trial_id=row["trial_id"],
                       input_tokens=125+i%37, output_tokens=7, finish="length" if missing else "stop",
                       seconds=rng.randrange(1, 10000)/10**7)
        pairs.append((row, receipt))
        choices.append(Choice(row["meta"], None if missing else label,
                              receipt["input_tokens"], receipt["output_tokens"], receipt["seconds"]))
    if study in ("clarify", "forecast"):
        panel = {cards.context(c): c for c in queries.clients()}
        scores = other.summarize(choices, panel)
        if study == "forecast":
            source = numbers.compare(numbers.observations(pairs, panel))
        else:
            decisions = [dict(c.meta, action=c.value, trial_id=r["trial_id"])
                         for (r, _), c in zip(pairs, choices, strict=True)]
            # These invented implementation labels cannot alter ideal selector risk.
            orders = {}
            for r in rows:
                m = r["meta"]
                if m["stage"] == "ticket":
                    orders[m["uid"], m["start"], m["confirmation"]] = dict(
                        m, trial_id=r["trial_id"], valid=True, joint=None)
            source = queries.profile(decisions, orders, panel)
            usage = resources(choices)
            usage.update(assignments=1000, seconds=round(float(usage["seconds"]), 3))
            source["usage"] = dict(decision=usage, ticket=dict(assignments=40))
    else:
        scores = other.summarize(choices)
        source = primary.score(tag, pairs)
        if study == "authority":
            source.update(wave=name, plan_sha256="plan")
    independent = dict(assignments=len(rows), choices=len(choices), scores=scores,
                       seal={"synthetic": name}, freeze_file_sha256=PINS[name], model="test",
                       manifest="sample", plan_sha256="plan", resources=resources(choices),
                       invalid=sum(c.value is None for c in choices))
    independent = json.loads(json.dumps(independent, default=_number))
    return name, source, independent, rows, choices, panel


class TestConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = {study: synthetic(study, "g") for study in cli.COUNTS}

    def test_synthetic_agreement(self):
        for study, data in self.examples.items():
            with self.subTest(study=study):
                result = cli.reconcile(*data)
                self.assertEqual(result["discrepancies"], 0)
                self.assertGreater(result["scalar_checks"], 100)

    def test_all_invalid(self):
        for study in cli.COUNTS:
            with self.subTest(study=study):
                result = cli.reconcile(*synthetic(study, "t", invalid=True))
                self.assertEqual(result["discrepancies"], 0)

    def mismatch(self, study, side, path, pattern):
        data = list(self.examples[study])
        obj = data[side] = deepcopy(data[side])
        tokens = path.split(".")
        for key in tokens[:-1]:
            obj = obj[int(key) if isinstance(obj, list) else key]
        obj[tokens[-1]] += 1
        with self.assertRaisesRegex(ValueError, pattern):
            cli.reconcile(*data)

    def test_denominator_and_support(self):
        self.mismatch("clarify", 2, "choices", "roster.choices")
        self.mismatch("forecast", 1, "views.raw.projects.U04.valid", "U04.support.valid")

    def test_clarification_signs(self):
        for pair in ("cheap_to_standard", "standard_to_expensive", "open_to_standard"):
            self.mismatch("clarify", 1, f"comparisons.{pair}.added_ask", pair)
        self.mismatch("clarify", 1, "arms.open.by_task.U08.selection.never.kept", "U08.never.kept")
        self.mismatch("clarify", 1, "arms.open.realized.selection", "open.draw.selection")

    def test_authority_pairs(self):
        self.mismatch("authority", 2, "scores.python.code_advises.switches.both_wrong", "pairs.both_wrong")
        self.mismatch("authority", 1, "pilot.scope_minus_neutral.blocked.correct.both", "blocked.correct")

    def test_forecast_strata(self):
        self.mismatch("forecast", 2, "scores.matches.9.count.expected", "count.matches.1.expected")
        self.mismatch("forecast", 1, "views.raw.rates.1.expected_Brier", "raw.probability.1")
        self.mismatch("forecast", 1, "views.raw.all.calibration.0.realized", "calibration.0")

    def test_all_valid_paired_means(self):
        data = synthetic("forecast", "t", invalid=False)
        self.assertEqual(cli.reconcile(*data)["discrepancies"], 0)
        data[2]["scores"]["paired_delta"] += 0.001
        with self.assertRaisesRegex(ValueError, "changes.paired"):
            cli.reconcile(*data)

    def test_priors_recoding(self):
        self.mismatch("priors", 1, "families.persistence.leave_project_out.U02.pairs.same_keep",
                      "persistence.leave_project_out.U02")
        self.mismatch("priors", 2, "scores.families.miss.arm_pairs.same_letter", "miss.matched.same_letter")
        self.mismatch("priors", 1, "pooled.arms.0.keep", "pooled.arms.0.keep")

    def test_comparator(self):
        audit = Audit("example")
        audit.compare("fraction", 0.375, Fraction(3, 8))
        audit.compare("null", None, None)
        for path, x, y in (("null", 0, 0), ("malformed", True, 1), ("float", float("nan"), 0),
                           ("decimal", 0.1, 0.101), ("table", {"a": 1}, {"b": 1})):
            with self.subTest(path=path), self.assertRaises(ValueError):
                audit.compare(path, x, y)

    def test_exclusive_export_and_replay(self):
        # All readers are replaced, including the authority exporter.
        group = [*self.examples.values(), *(synthetic(study, "t") for study in cli.COUNTS)]
        archive = {w[0]: w for w in group}
        headers = {k: dict(wave=k, model="test", manifest="sample", plan_sha256="plan") for k in archive}
        fixtures = {"upstream/cases.json": [c[0] for c in queries.base.corpus().values()],
                    "clarify/clients.json": queries.clients()}

        def plan(name):
            return headers[name], archive[name][3], fixtures

        def sealed(h, rows):
            entry = archive[h["wave"]]
            self.assertEqual(len(entry[3]), len(rows))
            return entry[2]["seal"], entry[4]

        originals = {study: {t: archive[study+"_"+t][1] for t in cli.PROFILES} for study in cli.COUNTS}
        originals["clarify"] = dict(models=originals["clarify"])
        originals["recount"] = dict(mode="sealed", assignments=4448, choices=4368,
                                    waves={k: v[2] for k, v in archive.items()})
        with TemporaryDirectory(dir=Path(__file__).parent) as tmp:
            base = Path(tmp)
            for name, ref in cli.FILES.items():
                data = cli.encoded(originals[name])
                path = base / ref
                path.parent.mkdir()
                path.write_bytes(gzip.compress(data) if ref.endswith(".gz") else data)
            for folder in ("authority", "consistency_aux"):
                (base / folder).mkdir()
            for wave in archive:
                folder = base / "runs" / wave
                folder.mkdir(parents=True)
                (folder / "seal.json").write_bytes(cli.encoded(archive[wave][2]["seal"]))
            with (patch.object(cli, "ROOT", base), patch.object(cli, "read_plan", side_effect=plan),
                  patch.object(cli, "read_sealed", side_effect=sealed),
                  patch.object(cli, "score_wave", side_effect=lambda p: archive[p.name][1]),
                  patch("builtins.print"), patch.object(cli.argparse.ArgumentParser, "error",
                                                       side_effect=SystemExit(2))):
                cli.main(["--write"])
                report = json.loads((base / "consistency_aux/results.json").read_bytes())
                self.assertEqual(report["choices"], 4368)
                self.assertEqual(set(report["waves"]), set(archive))
                self.assertEqual(json.loads((base / "authority/results.json").read_bytes()),
                                 originals["authority"])
                cli.main([])
                with self.assertRaises(SystemExit):
                    cli.main(["--write"])
                (base / "authority/results.json").write_bytes(b"{}")
                with self.assertRaises(SystemExit):
                    cli.main([])

    def test_unsealed_fails_closed(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as temp:
            with (patch.object(cli, "ROOT", Path(temp)), patch.object(cli, "score_wave") as score,
                  patch.object(cli, "read_sealed") as reader):
                with self.assertRaisesRegex(ValueError, "all eight"):
                    cli.run()
                reader.assert_not_called()
                score.assert_not_called()


if __name__ == "__main__":
    unittest.main()
