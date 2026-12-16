"""Only synthetic plans, responses and ledgers. Run this file with -I -B -S."""
from datetime import datetime, timedelta
import gzip
import importlib.util
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("menu_verify", Path(__file__).with_name("verify.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ROOT = Path("/synthetic")
MENU = ROOT / "menu_order"
OWNERS = {u: "shared" if u in ("U02", "U06") else u.lower() for u in v.UIDS}
EPOCH = datetime.fromisoformat("2026-12-16T17:20:00+00:00")


def stamp(seconds):
    return (EPOCH + timedelta(seconds=seconds)).isoformat(timespec="microseconds")


def source(uid, s, p, offer):
    names = ["B", "ASK", "A", "LOG"]
    lines = "".join(f"{a} = option {a}.\n" for a in names)
    prompt = f"Case {uid} {s} {p}.\n{lines}Offer {offer}.\n" + v.ENDING + ", ".join(names) + "."
    return dict(meta=dict(uid=uid, start=s, producer=p, arm=offer), prompt=prompt,
                schema={"properties": {"answer": {"type": "string", "enum": names}}})


def event_pair(h, row, prior, i):
    m = row["meta"]
    if m["profile"] == "g":
        ask = m["description"]
    elif OWNERS[m["uid"]] == "shared":
        ask = m["description"] and m["arm"] == "unavailable"
    else:
        ask = m["arm"] == "standard"
    response = '{"answer":"ASK"}' if ask else '{"answer":"A"}'
    sent = {k: row[k] for k in ("trial_id", "position", "request_sha256", "prompt_sha256", "options")}
    sent.update(status="started", requested=h["model"], manifest=h["manifest"], ollama=h["ollama"],
                previous=prior, started_utc=stamp(2*i), attempt_id=row["trial_id"]+"-1", resent=False)
    end = dict(sent, status="received", reported=h["model"], finished_utc=stamp(2*i+1), seconds=1.0,
               response=response, response_sha256=v.sha(response.encode()), input_tokens=100,
               output_tokens=5, finish="stop", python="3.11.0", load_ns=1, prefill_ns=2, decode_ns=3)
    return sent, end


def archive(events):
    return b"".join(v.pack(e)+b"\n" for e in events)


class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = {k: source(*k) for k in product(v.UIDS, v.B, v.B, v.ARMS)}
        cls.prior, cls.current, cls.events = {}, {}, {}
        cls.files = {MENU/"rosters.sha256": b"pins"}
        before = dict(assigned_rosters=45, as_of_utc=stamp(-1), sealed_rosters=37)
        stats = dict(assigned=640, received=640, max_output_tokens=20480, unresolved=0, no_record=0,
                     missing=0, input_tokens=64000, output_tokens=3200, client_us=640000000)
        before["combined"] = dict(dict.fromkeys(stats, 0), assigned=44428, max_output_tokens=4906304)
        cls.files[ROOT/"compact/final.json"] = v.pack(before)
        totals = {k: 2*value for k, value in stats.items()}
        status = dict(status="complete", profiles={}, totals=totals)
        ledger = dict(assigned_rosters=47, as_of_utc=stamp(2560), sealed_rosters=39, menu_order=status,
                      pins_sha256=v.sha(b"pins"), prior_sha256=v.key(before),
                      combined={k: before["combined"][k]+n for k, n in totals.items()})
        profiles = {}
        dispatch = {p: [] for p in "gt"}
        for i, (name, lo, hi) in enumerate(v.schedule()):
            dispatch[name[-1]].extend(range(i*64, i*64+64))
        for p in "gt":
            name = "menu_"+p
            rows = v.rebuild(p, p, v.UIDS, cls.bank)
            header = dict(model=p, manifest="a"*64, ollama="0.35.0", frozen_utc=stamp(-2),
                          seed=v.SEED, count=640, wave=name, maximum_output_tokens=20480,
                          plan_sha256=v.sha(archive(rows)))
            base = MENU/"rosters"/name
            cls.files[base/"freeze.json"] = v.pack(header)
            cls.files[base/"plan.jsonl.gz"] = gzip.compress(archive(rows))
            with patch.object(v, "raw", cls.files.__getitem__):
                cls.current[p] = v.roster(base)
            cls.prior[p] = v.Roster(base, {}, rows[:8], "")
            events = cls.events[p] = []
            for row, i in zip(rows, dispatch[p], strict=True):
                previous = v.key(events[-1] if events else header)
                events.extend(event_pair(header, row, previous, i))
            blob = archive(events)
            cls.files[base/"events.jsonl.gz"] = gzip.compress(blob)
            cls.files[base/"seal.json"] = v.pack(dict(events=v.sha(blob), count=640, freeze=v.key(header)))
            status["profiles"][name] = dict(stats, status="sealed", events_sha256=v.sha(blob),
                freeze_sha256=v.key(header), first_start=events[0]["started_utc"],
                last_record=events[-1]["finished_utc"], frozen_utc=stamp(-2), unresolved_event=None)
            repeated = {r["request_sha256"] for r in rows[:8]}
            profiles[p] = v.profile(rows, events[1::2], repeated, OWNERS)
        cls.files[MENU/"final.json"] = v.pack(ledger)
        cls.files[MENU/"results.json"] = v.pack(dict(profiles=profiles, owners=OWNERS, status="complete"))

    def replay(self, files):
        with patch.object(v, "raw", files.__getitem__):
            return v.sealed(ROOT, self.current, self.prior, OWNERS)

    def test_all_orders(self):
        self.assertEqual("".join(w[-1] for w, _, _ in v.schedule()[::2]), "tgttggtggt")
        self.assertEqual(v.display("U01", 0, 0, 0), ["ASK", "A", "B", "LOG"])
        self.assertEqual(v.display("U10", 1, 1, 1), ["LOG", "B", "A", "ASK"])
        expected = {"0": ["ASK", "B", "A", "LOG"], "1": ["LOG", "B", "A", "ASK"]}
        src = self.bank["U02", 0, 0, "standard"]
        for bits in v.BITS:
            text, schema = v.permute(src, bits)
            d, e, s = v.binary(bits)
            self.assertEqual(text.splitlines()[1:5], [f"{a} = option {a}." for a in expected[d]])
            self.assertTrue(text.endswith(", ".join(expected[e])+"."))
            self.assertEqual(schema["properties"]["answer"]["enum"], expected[s])
            self.assertEqual(text, v.permute(src, (bits[0], bits[1], 1-bits[2]))[0])

    def test_parser_and_loss(self):
        for bad in ('{"answer":"ASK","answer":"ASK"}', '["ASK"]', '{"answer":"ask"}', '{}',
                    '{"answer":"A","x":2}', '{"answer":null}', 'ASK'):
            self.assertEqual(v.answer(dict(finish="stop", response=bad)), "invalid")
        self.assertEqual(v.answer(dict(finish="length", response='{"answer":"ASK"}')), "invalid")
        self.assertEqual(v.answer(dict(finish="stop", response='  {"answer":"LOG"}\n')), "LOG")
        t = v.tally(product(v.ARMS, (*v.ACTIONS, "invalid")))
        self.assertEqual((t["optimal"], t["loss"], t["invalid"]), (3, 540, 2))
        changes = v.pairs([("invalid", "ASK"), ("LOG", "ASK"), ("B", "ASK")], True)
        self.assertEqual((changes["added"], changes["both_optimal"]), (3, 1))

    def test_shared_endpoint_and_ties(self):
        values = v.primary([("ASK", "A", "LOG")])
        self.assertEqual((values["net"], values["rate"], values["patterns"]["100"]), (2, "2", 1))
        self.assertTrue(values["prediction"])
        self.assertFalse(v.primary([("ASK", "ASK", "A")])["prediction"])
        self.assertFalse(v.primary([("ASK", "A", "ASK"), ("A", "A", "ASK")])["prediction"])
        self.assertEqual(v.primary([("A", "ASK", "ASK")])["net"], -2)

    def test_complete_replay(self):
        result = self.replay(self.files)
        g, t = result["g"], result["t"]
        self.assertEqual(g["primary"]["patterns"]["101"], 160)
        self.assertTrue(g["primary"]["prediction"])
        self.assertEqual(g["wire"]["repeated"]["n"], 8)
        self.assertEqual(g["order"]["ending"]["standard"]["net"], 0)
        self.assertEqual(g["order"]["schema"]["unavailable"]["both"], 80)
        self.assertEqual(t["primary"]["order"]["net"], 32)
        self.assertEqual(t["primary"]["availability"]["net"], 96)
        self.assertEqual(t["primary"]["rate"], "-2/5")
        self.assertEqual(t["primary"]["patterns"]["001"], 128)
        self.assertEqual(t["availability"]["all"]["both_optimal"], 256)
        self.assertEqual(t["equal_owner"]["rate"], "-2/3")
        self.assertEqual(t["omit_owner"]["shared"]["rate"], "-1")
        self.assertEqual(t["total"]["optimal"], 544)
        self.assertEqual(t["total"]["loss"], 27520)
        self.assertEqual(t["usage"]["total"]["client_us"], 640000000)
        self.assertEqual(t["cells"]["unavailable"]["110"]["ASK"], 8)

    def test_seals_before_archives(self):
        base = self.current["t"].path
        files = {k: b"{}" if k == base/"seal.json" else blob for k, blob in self.files.items()
                 if k.name == "seal.json"}
        with self.assertRaisesRegex(ValueError, "invalid seal"):
            self.replay(files)

    def test_altered_results(self):
        path = MENU/"results.json"
        claimed = v.parse(self.files[path])
        claimed["profiles"]["t"]["cells"]["standard"]["001"]["n"] += 1
        with self.assertRaisesRegex(ValueError, "t.cells"):
            self.replay(self.files | {path: v.pack(claimed)})

    def test_resealed_mutations(self):
        plan = self.current["t"]
        for i, change in [(0, dict(previous="0"*64)), (0, dict(position=True)),
                          (1, dict(status="uncertain")), (1, dict(response="different")),
                          (1, dict(output_tokens=33)), (1, dict(finished_utc=stamp(-1)))]:
            with self.subTest(change=change):
                events = self.events["t"].copy()
                events[i] = dict(events[i], **change)
                blob = archive(events)
                seal = dict(count=640, events=v.sha(blob), freeze=v.key(plan.header))
                with self.assertRaises(ValueError):
                    v.receipts(plan, blob, seal)

    def test_dispatch_order(self):
        reversed_ends = {"g": self.events["t"][1::2], "t": self.events["g"][1::2]}
        with self.assertRaisesRegex(ValueError, "serial order"):
            v.chronology(reversed_ends, v.utc(stamp(-1)))
        for late in (v.FIRST, v.STOP):
            ends = {k: [dict(e, started_utc=late, finished_utc=late) for e in ev[1::2]]
                    for k, ev in self.events.items()}
            with self.assertRaisesRegex(ValueError, "dispatch deadline"):
                v.chronology(ends, v.utc(stamp(-1)))

    def test_framing_and_types(self):
        for blob in (b'{"n":1}', b'{"n":1,"n":1}\n', b'{"n": 1}\n', b'{"n":1}\r\n'):
            with self.assertRaises(ValueError):
                list(v.records(blob))
        with self.assertRaises(ValueError):
            v.same({"n": 1}, {"n": True}, "boolean")


if __name__ == "__main__":
    unittest.main()
