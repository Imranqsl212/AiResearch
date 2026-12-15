"""Offline menu-order tests. All answers and seals are synthetic."""
import gzip
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .. import record
from ..record import dump
from . import design as d
from . import run, score

AT = "2026-12-16T17:10:00.000000+00:00"


def fake(row, action):
    return dict(request_sha256=row["request_sha256"], response=dump(dict(answer=action)),
                finish="stop", input_tokens=500, output_tokens=9, seconds=0.125,
                started_utc=AT, finished_utc=AT)


def sealed(root, p, pairs):
    """Build a temporary replay fixture, including the complete receipt hash chain."""
    model, manifest = score.PROFILES[p]
    wave = "menu_" + p
    trials = [{k: r[k] for k in ("meta", "options", "prompt", "schema")} for r, _ in pairs]
    with patch.object(record, "utc", return_value=AT):
        h = record.freeze(wave, model, manifest, trials, [], "synthetic", root)
    events = []
    previous = record.obj_hash(h)
    for row, reply in pairs:
        start = record.started(h, row, previous, AT)
        end = dict(start, **reply, status="received", reported=model,
                   response_sha256=record.digest(reply["response"]))
        previous = record.obj_hash(end)
        events.extend([start, end])
    data = record.lines(events)
    path = root / "runs" / wave
    record.create(path / "events.jsonl.gz", gzip.compress(data, mtime=0))
    seal = dict(freeze=record.obj_hash(h), events=record.digest(data), count=len(pairs))
    record.create(path / "seal.json", dump(seal))


class ScoreTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()

    def pairs(self, choose, p="t"):
        return [(r, fake(r, choose(r["meta"]))) for r in self.plans[p]]

    def test_optimal_choices(self):
        for p in "gt":
            pairs = self.pairs(lambda m: "ASK" if m["arm"] == "standard" else "AB"[m["producer"]], p)
            out = score.summarize(p, pairs)
            self.assertEqual(out["total"], dict(n=640, ASK=320, LOG=0, A=160, B=160, invalid=0,
                                                optimal=640, loss=25600))
            self.assertEqual(out["by_arm"]["standard"]["loss"], 9600)
            self.assertEqual(out["by_arm"]["unavailable"]["loss"], 16000)
            self.assertEqual(out["availability"]["all"], dict(
                n=320, added=320, removed=0, both=0, neither=0, net=320, rate="1", both_optimal=320))
            self.assertEqual(out["primary"]["net"], -160)
            self.assertEqual(out["primary"]["patterns"]["001"], 160)
            self.assertFalse(out["primary"]["prediction"])
            self.assertEqual(out["wire"]["repeated"]["n"], 8)
            self.assertEqual(out["wire"]["fresh"]["n"], 632)
            for key, n in out["total"].items():
                self.assertEqual(sum(t[key] for t in out["wire"].values()), n)
                self.assertEqual(sum(t[key] for cells in out["cells"].values() for t in cells.values()), n)
            self.assertEqual(out["usage"]["total"], dict(
                calls=640, input_tokens=320000, output_tokens=5760, length=0, invalid=0,
                reaches_context=0, client_us=80000000, first_start=AT, last_finish=AT))
            self.assertEqual(out["usage"]["by_project"]["U07"]["calls"], 64)

    def test_shared_answer_and_owner_weights(self):
        def choose(m):
            return "ASK" if m["uid"] == "U02" and m["description"] and m["arm"] == "unavailable" else "A"
        out = score.summarize("t", self.pairs(choose))
        focus = out["primary"]
        self.assertEqual((focus["order"]["added"], focus["availability"]["removed"]), (16, 16))
        self.assertEqual((focus["net"], focus["rate"], focus["prediction"]), (32, "1/5", True))
        self.assertEqual(focus["patterns"]["100"], 16)
        self.assertEqual(out["by_project"]["U02"]["rate"], "2")
        self.assertEqual(out["by_project"]["U06"]["rate"], "0")
        self.assertEqual(out["equal_owner"], dict(
            order="1/18", availability="-1/18", rate="1/9", prediction=True))
        self.assertEqual(len(out["omit_owner"]), 9)
        for owner, tab in out["omit_owner"].items():
            expected = (128, "0", False) if owner == "pallets" else (144, "2/9", True)
            self.assertEqual((tab["n"], tab["rate"], tab["prediction"]), expected)

    def test_independent_ending_and_schema(self):
        def choose(m):
            ask = m["ending"] if m["arm"] == "standard" else 1 - m["schema"]
            return "ASK" if ask else "B"
        pairs = self.pairs(choose)
        out = score.summarize("t", pairs)
        self.assertEqual(out, score.summarize("t", pairs[::-1]))
        for factor, tab in out["order"].items():
            self.assertEqual(tab["standard"]["net"], 160 if factor == "ending" else 0)
            self.assertEqual(tab["unavailable"]["net"], -160 if factor == "schema" else 0)
        avail = out["availability"]
        self.assertEqual(avail["all"], dict(n=320, added=80, removed=80, both=80, neither=80,
                                             net=0, rate="0", both_optimal=80))
        for f in ("schema", "ending"):
            self.assertEqual([avail[f][b]["net"] for b in "01"], [-80, 80])
        for arm, cells in out["cells"].items():
            self.assertEqual(len(cells), 8)
            for b, cell in cells.items():
                ask = b[1] == "1" if arm == "standard" else b[2] == "0"
                self.assertEqual((cell["n"], cell["ASK"]), (40, 40 if ask else 0))

    def test_invalid_and_log(self):
        pairs = self.pairs(lambda m: "ASK")
        for row, end in pairs:
            m = row["meta"]
            if m["arm"] == "unavailable":
                if m["description"] == 0:
                    end["response"] = '{"answer":"LOG"}'
                elif m["ending"]:
                    end["finish"] = "length"
                    end["input_tokens"] = 4087
                else:
                    end["response"] = '{"answer":"ASK","answer":"ASK"}'
        out = score.summarize("t", pairs)
        self.assertEqual(out["total"], dict(n=640, A=0, B=0, ASK=320, LOG=160, invalid=160,
                                            optimal=320, loss=28800))
        self.assertEqual(out["usage"]["total"]["length"], 80)
        self.assertEqual(out["usage"]["total"]["reaches_context"], 80)
        self.assertEqual(out["primary"]["order"]["neither"], 160)
        self.assertEqual(out["primary"]["availability"]["added"], 160)
        self.assertEqual(out["availability"]["all"]["both_optimal"], 0)

    def test_exact_triplets_and_strict_prediction(self):
        for a, b, c in product(range(2), repeat=3):
            letters = tuple("ASK" if bit else "A" for bit in (a, b, c))
            result = score.primary([letters])
            self.assertEqual(result["patterns"][f"{a}{b}{c}"], 1)
            self.assertEqual(result["net"], 2*a-b-c)
            self.assertEqual(result["prediction"], a-b > 0 and a-b > c-a)
        # Both margins increase by one. A tie fails the directional prediction.
        tie = score.primary([("ASK", "A", "ASK"), ("A", "A", "ASK")])
        self.assertEqual((tie["order"]["net"], tie["net"], tie["prediction"]), (1, 0, False))

    def test_wrong_grid_and_missing_receipts(self):
        pairs = self.pairs(lambda m: "A")
        row, end = pairs[0]
        duplicate = pairs[1][0]["request_sha256"]
        broken = [pairs[1:], [pairs[1], *pairs[1:]], [(row, None), *pairs[1:]],
                  [(row, dict(end, request_sha256="wrong")), *pairs[1:]],
                  [(dict(row, request_sha256=duplicate), dict(end, request_sha256=duplicate)), *pairs[1:]]]
        for k, v in (("uid", "U11"), ("profile", "g"), ("description", True), ("ending", 2),
                     ("schema", -1), ("n", 6), ("price", 5), ("availability", 4), ("arm", "open"),
                     ("block", 8), ("labels", "BB"), ("start", 0.0), ("producer", 2)):
            other = dict(row, meta=dict(row["meta"], **{k: v}))
            broken.append([(other, end), *pairs[1:]])
        for change in broken:
            self.assertRaises(ValueError, score.summarize, "t", change)

    def test_seals_and_replay(self):
        with patch.object(score, "regular", side_effect=[True, True, ValueError("missing seal")]), \
                patch.object(score, "finished") as read:
            self.assertRaisesRegex(ValueError, "missing seal", score.report)
            read.assert_not_called()
        with TemporaryDirectory() as tmp, patch.object(d, "ROSTERS", Path(tmp) / "runs"), \
                patch.object(run, "admission", return_value=AT):
            for p in "gt":
                sealed(Path(tmp), p, self.pairs(lambda m: "B", p))
            report = score.report()
            self.assertEqual(report["status"], "complete")
            self.assertEqual(set(report["profiles"]), {"g", "t"})
            with patch.object(score, "report", return_value=report), \
                    patch.object(score, "RESULTS", Path(tmp) / "results.json"):
                self.assertEqual(score.score(True), score.score())
                self.assertRaises(FileExistsError, score.score, True)
                score.RESULTS.write_bytes(dump(report).encode())  # Missing canonical newline
                self.assertRaisesRegex(ValueError, "changed", score.score)
            (d.ROSTERS / "menu_t" / "seal.json").write_text("{}")
            self.assertRaisesRegex(ValueError, "receipt drift", score.report)
