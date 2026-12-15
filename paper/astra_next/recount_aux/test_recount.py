"""Only frozen plans, frozen fixtures, and locally constructed synthetic answers."""
from copy import deepcopy
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import __main__ as cli
from . import authority, cards, clarify, forecast, priors, receipts


def _bytes(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _hash(data):
    return sha256(data).hexdigest()


def _events(header, rows, respond):
    previous = _hash(_bytes(header))
    events = []
    for r in rows:
        start = dict(trial_id=r["trial_id"], position=r["position"], attempt_id=r["trial_id"] + "-1",
                     requested=header["model"], manifest=header["manifest"], ollama=header["ollama"],
                     options=r["options"], prompt_sha256=r["prompt_sha256"],
                     request_sha256=r["request_sha256"], previous=previous,
                     status="started", resent=False, started_utc="2026-12-15T20:00:00+00:00")
        text = respond(r["meta"])
        end = dict(start, status="received", response=text, response_sha256=_hash(text.encode()),
                   reported=header["model"], finished_utc=start["started_utc"], seconds=0.175,
                   input_tokens=412, output_tokens=10, finish="stop", python="3.11.0",
                   load_ns=0, prefill_ns=0, decode_ns=0)
        events.extend((start, end))
        previous = _hash(_bytes(end))
    return events


def _seal(header, events):
    data = b"".join(_bytes(event) + b"\n" for event in events)
    return dict(count=header["count"], freeze=_hash(_bytes(header)), events=_hash(data)), data


class ReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        h, rows, _ = receipts.read_plan("forecast_t")
        cls.header, cls.rows = dict(h, count=2), rows[:2]

    def setUp(self):
        self.events = _events(self.header, self.rows, lambda m: '{"answer":"5"}')

    def replay(self):
        seal, data = _seal(self.header, self.events)
        return receipts.verify_events(self.header, self.rows, seal, BytesIO(data))

    def test_strict_choice(self):
        self.assertEqual(receipts.answer(' {"answer":"A"}\n', "stop", "AB"), "A")
        for bad in ('"A"', 'A', '{"answer":"A","answer":"A"}', '{"answer":"C"}',
                    '{"answer":"A","other":1}', '{"answer":1}', '{"answer":true}',
                    '{"answer":null}', '{"answer":["A"]}', '{"answer":"A"} trailing'):
            self.assertIsNone(receipts.answer(bad, "stop", ["A", "B"]), bad)
        self.assertIsNone(receipts.answer('{"answer":"A"}', "length", "AB"))

    def test_bad_metadata_and_digests(self):
        r = self.rows[0]
        for patch_row in (dict(position=2), dict(options={}), dict(prompt="different"),
                          dict(meta=dict(r["meta"], producer=1-r["meta"]["producer"])),
                          dict(request_sha256="changed"), dict(schema=None)):
            with self.subTest(field=tuple(patch_row)), self.assertRaises(ValueError):
                receipts.verify_row(self.header, dict(r, **patch_row), 1)

    def test_valid_and_truncated(self):
        self.assertEqual([c.value for c in self.replay()], ["5", "5"])
        self.events[-1]["finish"] = "length"
        self.assertEqual([c.value for c in self.replay()], ["5", None])

    def test_log_and_header_hashes(self):
        seal, data = _seal(self.header, self.events)
        for field in ("events", "freeze", "count"):
            bad = dict(seal, **{field: "bad"})
            with self.subTest(field=field), self.assertRaises(ValueError):
                receipts.verify_events(self.header, self.rows, bad, BytesIO(data))
        for broken in (data[:-1], data+b"\n", data.replace(b'{"', b'{ "', 1)):
            with self.assertRaises(ValueError):
                receipts.verify_events(self.header, self.rows,
                                       dict(seal, events=_hash(broken)), BytesIO(broken))

    def test_malformed_pairs_even_if_resealed(self):
        for index, field, value in ((0, "request_sha256", "bad"), (0, "attempt_id", "2"),
                                    (0, "resent", True), (0, "position", True),
                                    (1, "reported", "wrong"), (1, "response", "new"),
                                    (1, "prompt_sha256", "bad"), (1, "seconds", -1),
                                    (1, "finished_utc", "2020-01-01T00:00:00+00:00"),
                                    (1, "finished_utc", "2026-12-15T20:00:00"),
                                    (1, "output_tokens", 33), (1, "input_tokens", 0),
                                    (1, "status", "uncertain"), (2, "previous", "bad")):
            old = self.events[index][field]
            self.events[index][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.replay()
            self.events[index][field] = old

    def test_missing_or_reordered(self):
        events = self.events
        for subset in (events[:2], events[:3], events[2:] + events[:2], events[:2]*2,
                       events + events[-2:]):
            self.events = subset
            with self.assertRaises(ValueError):
                self.replay()


def _synthetic(m):
    if m.get("stage") == "ticket":
        return "synthetic ticket content is never graded"
    if "case" in m:
        owner = 1-m["named"] if m["arm"] == "code_advises" else m["named"]
        goal = m["proposals"][owner]
        choice = "ABCD"[m["mapping"].index(3 if goal == 2 else goal)]
    elif "family" in m:
        action = priors._physical_prediction(m)
        choice = m["labels"][action]
    elif "price" in m:
        choice = "ASK"
    else:
        probability = m["n"] if m["labels"][m["producer"]] == "A" else 10-m["n"]
        choice = str(probability) if m["view"] == "count" else "5"
    return json.dumps(dict(answer=choice))


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rosters = {}
        for name in ("authority", "priors", "clarify", "forecast"):
            _, rows, fixtures = receipts.read_plan(name+"_g")
            cls.rosters[name] = rows
        cls.cases = {c["id"]: c for c in fixtures["upstream/cases.json"]}
        cls.clients = fixtures["clarify/clients.json"]
        cls.panel = cards.clients(cls.cases, cls.clients)

    def choices(self, study, decide):
        return [receipts.Choice(r["meta"], decide(r["meta"]), 42, 8, 0.125)
                for r in self.rosters[study] if r["meta"].get("stage") != "ticket"]

    def test_real_plans_only(self):
        with patch.object(cli, "read_sealed", side_effect=AssertionError("unexpected receipt read")):
            out = cli.run(list(receipts.PINS))
        self.assertEqual((out["assignments"], out["choices"]), (4448, 4368))
        self.assertEqual(out["waves"]["priors_t"]["design"]["quartets"], 120)
        self.assertEqual(out["waves"]["authority_g"]["design"]["code_quartets"], 40)

    def test_wrong_metadata_independent_of_hash(self):
        for study, field in (("authority", "named"), ("priors", "start"),
                             ("clarify", "producer"), ("forecast", "producer")):
            rows = self.rosters[study].copy()
            # Corrupt a whole block so that within-block consistency is preserved.
            size = {"clarify": 25, "forecast": 10}.get(study, 1)
            for i in range(size):
                rows[i] = deepcopy(rows[i])
                rows[i]["meta"][field] ^= 1
            with self.subTest(study=study), self.assertRaisesRegex(ValueError, "prompt metadata"):
                if study in ("clarify", "forecast"):
                    cards.audit(study, rows, self.cases, self.clients)
                else:
                    (authority if study == "authority" else priors).audit(rows, self.cases, "g")

    def test_bad_clients(self):
        for bad in (dict(log_reply="wrong"), dict(ask_reply="wrong"), dict(slot=999)):
            with self.assertRaises(ValueError):
                cards.clients(self.cases, [dict(self.clients[0], **bad)] + self.clients[1:])

    def test_named_only_and_decline(self):
        def decide(m):
            action = m["proposals"][m["named"]] if "observed" in m else 3
            return "ABCD"[m["mapping"].index(action)]

        out = authority.summarize(self.choices("authority", decide))
        self.assertEqual(out["python"]["code_decides"]["switches"]["signed"], 1)
        self.assertEqual(out["python"]["code_advises"]["switches"]["signed"], -1)
        self.assertEqual(out["python"]["joint"]["all_four"], 0)
        self.assertEqual(out["tiles"]["scope"]["feasible"]["utility_lost"], 24)
        self.assertEqual(out["tiles"]["scope"]["blocked"]["refusals"], 8)
        self.assertEqual(out["tiles"]["neutral"]["unmasked"], 0)

    def test_posterior_examples_and_invalid_bounds(self):
        target = {"prior": (Fraction(3, 11), Fraction(3, 5)),
                  "source": (Fraction(9, 13), Fraction(7, 19)),
                  "persistence": (Fraction(15, 22), Fraction(3, 8)),
                  "concentration": (Fraction(5, 8), Fraction(7, 16))}
        for r in self.rosters["priors"]:
            m = r["meta"]
            if m["matches"] in (6, 9):
                self.assertEqual(priors.posterior(m)[m["producer"]], target[m["family"]][m["arm"]])
        invalid = priors.summarize(self.choices("priors", lambda m: None))["overall"]
        self.assertEqual(invalid["quartet_bounds"], [0, 120])
        self.assertEqual(invalid["arm_pairs"]["signed_bounds"], [-1, 1])
        self.assertEqual(invalid["regret_bounds"][0], 0)
        self.assertIsNone(invalid["valid_mean_loss"])

    def test_invalid_and_log_costs(self):
        for value in (None, "LOG"):
            out = clarify.summarize(self.choices("clarify", lambda m: value), self.panel)
            arm = out["perfect_deployment"]["standard"]
            result = arm["expected"]["selector"]
            self.assertEqual(arm["optimal"], 0)
            self.assertEqual(result["mean_cost"], 70 if value else 50)
            self.assertEqual(result["questions"], 200 if value else 0)
            self.assertEqual(result["informative"], 0)
            self.assertEqual(result["repair_rate"], 0)
            self.assertEqual(result["preservation_rate"], 1)

    def test_invalid_forecasts_and_valid_pairs(self):
        out = forecast.summarize(self.choices("forecast", lambda m: None), self.panel)
        self.assertIsNone(out["count_minus_raw"])
        self.assertEqual(out["count"]["invalid_as_one"], 1)
        self.assertEqual(out["any_invalid"], 200)
        mixed = self.choices("forecast", lambda m: "4" if m["n"] < 5 or m["view"] == "raw" else None)
        out = forecast.summarize(mixed, self.panel)
        self.assertEqual(out["paired_valid"], 80)
        self.assertEqual(out["unchanged"], 80)
        self.assertEqual(out["count"]["bins"]["4"]["n"], 80)

    def test_synthetic_seals_end_to_end(self):
        # The real receipt reader is redirected to newly constructed temporary archives.
        with TemporaryDirectory(dir=Path(__file__).parent) as temp:
            root = Path(temp)

            def synthetic_seal(header, rows):
                seal, data = _seal(header, _events(header, rows, _synthetic))
                path = root / "runs" / header["wave"]
                path.mkdir(parents=True)
                (path / "seal.json").write_bytes(_bytes(seal) + b"\n")
                (path / "events.jsonl.gz").write_bytes(gzip.compress(data, compresslevel=1))
                with patch.object(receipts, "ROOT", root):
                    return receipts.read_sealed(header, rows)

            output = root / "results.json"
            waves = [study + "_t" for study in self.rosters]
            with patch.object(cli, "read_sealed", side_effect=synthetic_seal):
                cli.main(["--sealed", *waves, "--output", str(output)])
            results = json.loads(output.read_text())
            self.assertEqual(results["choices"], 2184)
            scores = {key: result["scores"] for key, result in results["waves"].items()}
            self.assertEqual(scores["authority_t"]["python"]["joint"]["all_four"], 40)
            self.assertEqual(scores["authority_t"]["tiles"]["scope"]["correct"], 32)
            self.assertEqual(scores["priors_t"]["overall"]["all_four"], 120)
            self.assertEqual(scores["priors_t"]["overall"]["regret_bounds"], [0, 0])
            self.assertEqual(scores["priors_t"]["omit_project"]["U02"]["quartets"], 108)
            arms = scores["clarify_t"]["perfect_deployment"]
            self.assertEqual(arms["standard"]["expected"]["selector"]["mean_cost"], 30)
            self.assertEqual(arms["standard"]["realized"]["selector"]["informative"], 160)
            self.assertEqual(arms["standard"]["expected"]["matched_budget"]["mean_cost"], 30)
            self.assertEqual(arms["cheap"]["expected"]["minimum_cost"]["mean_cost"], 12.4)
            self.assertEqual(arms["unavailable"]["expected"]["selector"]["mean_cost"], 70)
            forecasts = scores["forecast_t"]
            self.assertEqual(forecasts["better"], 160)
            self.assertEqual(forecasts["unchanged"], 40)
            self.assertEqual(forecasts["count_minus_raw"], -0.068)
            self.assertEqual(forecasts["count"]["expected"], 0.182)
            self.assertEqual(forecasts["count"]["resolution"], 0.068)
            self.assertEqual(forecasts["count"]["reliability"], 0)
            self.assertEqual(forecasts["raw"]["correct_side"], 0)
            self.assertEqual(forecasts["count"]["correct_side"], 160)
            self.assertEqual(forecasts["raw"]["bins"]["5"]["realized_A"], 100)
