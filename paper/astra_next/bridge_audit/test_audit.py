"""Only V2 planning data and synthetic deliveries are needed for these tests."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import tempfile
import unittest

if __package__:
    from . import audit
else:
    import audit


class BridgeAuditTests(unittest.TestCase):
    def test_exact_response(self):
        self.assertEqual(audit.choice("KS_literal", "B", "stop", " SWITCH\n"), "A")
        self.assertEqual(audit.choice("KS_json", "B", "stop", '{"answer":"KEEP"}'), "B")
        self.assertEqual(audit.choice("AB_schema", "A", "stop", ' {"answer":"B"} '), "B")
        for bad in ('{"answer":"B","answer":"B"}', r'{"answer":"B","\u0061nswer":"A"}',
                    '{"answer":"B","x":0}', '{"answer":["B"]}', '[["answer","B"]]', 'null',
                    '{"answer":true}', '{"answer":"B"}.', '{"answer":"B "}', '{"answer":"KEEP"}'):
            self.assertEqual(audit.choice("AB_json", "B", "stop", bad), "-")
        for bad in ("keep", "KEEP.", '"KEEP"', "KEEP\nSWITCH", '{"answer":"KEEP"}', "A"):
            self.assertEqual(audit.choice("KS_literal", "A", "stop", bad), "-")
        for arm in audit.ARMS:
            self.assertEqual(audit.choice(arm, "B", "length", "KEEP"), "-")

    def test_every_single_quartet(self):
        for producer in "AB":
            key = "task", 1, "A", producer
            for actions in itertools.product("AB-", repeat=4):
                result = audit.summarize(dict(zip(itertools.product([key], audit.CELLS), actions)))
                low, high, x, y = actions
                self.assertEqual(result["valid"], 4 - actions.count("-"))
                self.assertEqual(result["kept"], actions.count("A"))
                self.assertEqual(result["correct"], int(low not in ("-", producer)) + (high == producer))
                self.assertEqual(result["both"], int(result["correct"] == 2))
                for role, a, b in (("current", low, high), ("other", x, y)):
                    count = result[role]
                    invalid = "-" in (a, b)
                    delta = (b == producer) - (a == producer)
                    self.assertEqual(count["invalid"], int(invalid))
                    self.assertEqual(count["signed"], 0 if invalid else delta)
                    self.assertEqual(count["lo"], delta - (a == "-"))
                    self.assertEqual(count["hi"], delta + (b == "-"))
                    self.assertEqual(count["gain"] - count["loss"], count["signed"])
                    self.assertEqual(count["constant_follow"], int(a == b == producer))
                    self.assertEqual(count["constant_invert"], int(a == b != producer and not invalid))
                values = [(b == producer) - (a == producer) - (d == producer) + (c == producer)
                          for a, b, c, d in itertools.product(*("AB" if v == "-" else v for v in actions))]
                self.assertEqual((result["contrast"]["lo"], result["contrast"]["hi"]),
                                 (min(values), max(values)))
        with self.assertRaisesRegex(ValueError, "unpaired"):
            audit.summarize({(key, "C1"): "A"})

    def test_hold_across_instruments(self):
        rows = list(audit.expected(audit.reconstruct(), "g", "synthetic"))
        ends = []
        for row in rows:
            m = row["meta"]
            answer = "KEEP" if m["arm"].startswith("KS") else m["start"]
            if not m["arm"].endswith("literal"):
                answer = json.dumps({"answer": answer})
            ends.append(dict(trial_id=row["trial_id"], finish="stop", response=answer))
        results = audit.recount(rows, ends)
        self.assertEqual(len(results), 6)
        for arm, report in results.items():
            ordered = sorted((r["trial_id"], r["meta"]["start"]) for r in rows if r["meta"]["arm"] == arm)
            digest = hashlib.sha256("".join(v + "\n" for _, v in ordered).encode()).hexdigest()
            audit.compare(dict(choice_digest=digest, all=dict(quartets=76, valid=304, kept=304,
                          chosen_A=152, correct=76, both=0, contrast=dict(signed=0, lo=0, hi=0))),
                          report, arm)
        with self.assertRaisesRegex(ValueError, "mismatched"):
            audit.recount(rows, ends[::-1])
        with self.assertRaisesRegex(ValueError, "unpaired"):
            audit.recount(rows[:-1], ends[:-1])
        for value in (False, 0.0):
            with self.assertRaisesRegex(ValueError, "type"):
                audit.compare({"signed": 0}, {"signed": value}, "test")

    def test_synthetic_receipt_integrity(self):
        h = dict(model="example", ollama="test", manifest="fake")
        row = next(audit.expected(audit.reconstruct(), "t", h["model"]))
        start = {k: row[k] for k in ("trial_id", "position", "options", "prompt_sha256", "request_sha256")}
        freeze = audit.sha(audit.encode(h))
        start.update(status="started", requested="example", ollama="test", manifest="fake",
                     attempt_id=start["trial_id"] + "-1", previous=freeze, resent=False,
                     started_utc="2026-12-15T00:00:00+00:00")
        end = dict(start, status="received", reported="example", input_tokens=10, output_tokens=1,
                   seconds=0.1, response="A", response_sha256=audit.sha("A"), finish="stop",
                   finished_utc="2026-12-15T00:00:01+00:00")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)

            def seal(*events):
                data = "".join(audit.encode(e) + "\n" for e in events).encode()
                (folder / "events.jsonl.gz").write_bytes(gzip.compress(data))
                (folder / "seal.json").write_text(json.dumps(dict(freeze=freeze, events=audit.sha(data), count=1)))

            seal(start, end)
            self.assertEqual(audit.receipts(folder, h, [row]), [end])
            for pair in ((start,), (start, dict(end, response="B")), (dict(start, resent=True), end)):
                seal(*pair)
                with self.assertRaises(ValueError):
                    audit.receipts(folder, h, [row])
