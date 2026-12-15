"""Synthetic prompts and archives only. Run with python3 -I -B -S."""
from datetime import datetime, timedelta
import gzip
import importlib.util
from itertools import product
import json
from pathlib import Path
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("dual_verify", Path(__file__).with_name("verify.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ROOT = Path("/synthetic")
DUAL = ROOT / "dual_tally"
EPOCH = datetime.fromisoformat("2026-12-16T17:00:00+00:00")
ORDER = [(f"dual_{p}", 64*i, 64*(i+1)) for i in range(10) for p in ("tg" if i % 2 == 0 else "gt")]


def stamp(i):
    return (EPOCH + timedelta(seconds=i)).isoformat()


def case(uid):
    return dict(id=uid, language="Python", contracts=["contract zero", "contract one"],
                files=[f"def {uid}(): return {i}" for i in (0, 1)], examples=[dict(outputs=[0, 1])])


def question(uid, s, p, n, view, target="A"):
    labels = "AB" if int(uid[1:]) % 2 else "BA"
    runner = "Iris" if s else "Opal"
    meta = dict(uid=uid, start=s, producer=p, n=n, labels=labels)
    if view in ("raw", "count"):
        meta.update(view=view)
        display = f"{runner} matches out of 10: {n if view == 'count' else '?'}"
    else:
        meta.update(target=target, stat=view)
        display = (f"The mode executed today was {labels[p]}.\n"
                   "Agreements count cards that run the requested mode. "
                   "Mismatches count cards that run the opposite mode.\n"
                   f"{runner} {view} out of 10: {10-n if view == 'mismatches' else n}")
    prompt = (f"Mode {labels[0]}: contract zero\nMode {labels[1]}: contract one\n"
              f"The installed mode is {labels[s]}.\n{case(uid)['files'][s]}\nBefore the run ...\n"
              f"Today {runner} ran a mode. Its true output (JSON) was {p}.\n"
              f"{runner} requested: A A A A A A A A A A\n"
              f"{runner} executed:  {' '.join('A'*n+'B'*(10-n))}\n{display}\n"
              "Request probabilities given today's output: A=?/10 B=?/10\nClient confirmation: ?\n"
              f"Estimate the probability that today's client requires mode {target}. Return a string.")
    return meta, prompt


def trial(header, i, m, text):
    body = dict(stream=False, keep_alive="3m", model=header["model"], options=v.OPTIONS,
                messages=[dict(role="user", content=text)], format=v.SCHEMA)
    return dict(meta=m, prompt=text, schema=v.SCHEMA, options=v.OPTIONS,
                position=i, trial_id=v.digest([header["wave"], m])[:24],
                prompt_sha256=v.sha(text.encode()), request_sha256=v.digest(body))


def event_pair(h, row, previous, t):
    m = row["meta"]
    if "view" in m:
        value = m["n"] if m["view"] == "count" or m["labels"][m["producer"]] == "A" else 10-m["n"]
    elif h["wave"] == "dual_g":
        value = m["n"] if m["stat"] == "agreements" else 10-m["n"]
    else:
        value = m["n"] if m["target"] == m["labels"][m["producer"]] else 10-m["n"]
    response = json.dumps({"answer": str(value)})
    sent = {k: row[k] for k in ("position", "options", "trial_id", "prompt_sha256", "request_sha256")}
    sent.update(previous=previous, requested=h["model"], manifest=h["manifest"], ollama=h["ollama"],
                attempt_id=row["trial_id"]+"-1", status="started", resent=False, started_utc=stamp(t))
    end = dict(sent, status="received", reported=h["model"], finish="stop", finished_utc=stamp(t+1),
               response=response, response_sha256=v.sha(response.encode()), input_tokens=300,
               output_tokens=8, seconds=1.0, python="3.12.0", load_ns=None, prefill_ns=5, decode_ns=8)
    return sent, end


def lines(rows):
    return b"".join(v.pack(row) + b"\n" for row in rows)


def fixture(files, path, questions, design, sources, times):
    h = dict(model=path.name[-1], manifest=v.sha(path.name[-1].encode()), ollama="0.35.0",
             design=design, wave=path.name, sources=sources, seed=20261215, frozen_utc=stamp(-1))
    rows = [trial(h, i, m, text) for i, (m, text) in enumerate(questions, 1)]
    data = lines(rows)
    h.update(count=len(rows), maximum_output_tokens=32*len(rows), plan_sha256=v.sha(data))
    files[path/"freeze.json"] = v.pack(h)
    files[path/"plan.jsonl.gz"] = gzip.compress(data)
    events = []
    for row, t in zip(rows, times, strict=True):
        events.extend(event_pair(h, row, v.digest(events[-1] if events else h), t))
    blob = lines(events)
    files[path/"events.jsonl.gz"] = gzip.compress(blob)
    files[path/"seal.json"] = v.pack(dict(count=len(rows), events=v.sha(blob), freeze=v.digest(h)))
    return h, list(zip(rows, events[1::2], strict=True))


def reference_stats(copy, rates, count):
    # Per quartet, the copier misses two targets, each by |10 - 2n| tenths.
    risk = sum(4*n*(10-n) + (2*(10-2*n)**2 if copy else 0) for n in rates)
    return dict(quartets=count, valid=4*count, printed=count if copy else 0,
                correct=0 if copy else count, constant=0, both_sums=0 if copy else count,
                both_stable=0 if copy else count, exact=(2 if copy else 4)*count,
                copied=(4 if copy else 2)*count, aligned_exact=2*count,
                opposed_exact=0 if copy else 2*count, Brier100=risk*count//len(rates))


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files, cls.pins, cls.supplied = {}, {}, {}
        files[ROOT/"upstream/cases.json"] = v.pack([case(u) for u in v.UIDS])
        for name in ("dual_tally/PROTOCOL.md", "dual_tally/design.py", "dual_tally/score.py",
                     "forecast/study.py", "record.py"):
            files[ROOT/name] = b"synthetic"
        sources = {str(k.relative_to(ROOT)): v.sha(blob) for k, blob in files.items()}
        design = dict(name="dual-tally-v1", order=v.digest(ORDER), projects=list(v.UIDS),
                      start_before=v.FIRST, stop_utc=v.STOP)
        pins, results = [], {}
        for p in "gt":
            old = ROOT/"runs"/f"forecast_{p}"
            original = (question(*k) for k in product(v.UIDS, (0, 1), (0, 1), v.OLD_RATES, v.VIEWS))
            cls.supplied[old.name] = fixture(files, old, original, "forecast", sources, range(400))
            cls.pins[p] = v.sha(files[old/"freeze.json"])
            new = DUAL/"rosters"/f"dual_{p}"
            rows = (question(*k) for k in product(v.UIDS, (0, 1), (0, 1), v.RATES, v.STATS, "AB"))
            times = [i*64+j for i, (w, _, _) in enumerate(ORDER) if w == new.name for j in range(64)]
            fixture(files, new, rows, design, sources, times)
            pins.append(f"{v.sha(files[new/'freeze.json'])}  {new.name}\n")
            results[p] = dict(all=reference_stats(p=="g", v.RATES, 160),
                              projects={u: reference_stats(p=="g", v.RATES, 16) for u in v.UIDS},
                              producers={a: reference_stats(p=="g", v.RATES, 80) for a in "AB"},
                              primary=p=="g", majority=p=="g",
                              rates={str(n): reference_stats(p=="g", [n], 40) for n in v.RATES})
        pin_bytes = "".join(pins).encode()
        files[DUAL/"rosters.sha256"] = pin_bytes
        files[DUAL/"anchor.py"] = f'ANCHOR = "{v.sha(pin_bytes)}"\n'.encode()
        files[DUAL/"results.json"] = v.pack(results)
        cls.files = files

    def setUp(self):
        self.data = dict(self.files)
        for name, value in (("FORECAST", self.pins), ("read", self.data.__getitem__),
                            ("DUAL_PIN", v.sha(self.files[DUAL/"rosters.sha256"]))):
            change = patch.object(v, name, value)
            change.start()
            self.addCleanup(change.stop)

    def test_plans_only(self):
        for path in list(self.data):
            if path.name in ("events.jsonl.gz", "seal.json", "results.json"):
                del self.data[path]
        rosters = v.plans(ROOT)
        self.assertEqual(len(rosters["t"].rows), 640)
        self.data[ROOT/"record.py"] = b"changed"
        with self.assertRaisesRegex(ValueError, "source drift"):
            v.plans(ROOT)

    def test_original(self):
        expected = v.retrospective(root=ROOT)
        for path in list(self.data):
            if path.name == "events.jsonl.gz":
                del self.data[path]
        self.assertEqual(v.retrospective(self.supplied, ROOT), expected)
        self.assertEqual(expected["t"]["raw"]["all"],
                         dict(n=200, valid=200, exact=200, copied=None, Brier100=3640,
                              rate_hits=120, reinterpreted100=6360))
        count = expected["g"]["count"]
        self.assertEqual(count["all"], dict(n=200, valid=200, exact=120, copied=200, Brier100=6360,
                                            rate_hits=200, reinterpreted100=3640))
        self.assertEqual(count["eligible"], dict(n=160, valid=160, exact=80, copied=160, Brier100=5360,
                                                 rate_hits=160, reinterpreted100=2640))
        self.assertEqual(count["by_producer_rate"]["B"]["4"]["exact"], 0)
        self.assertEqual(count["by_producer_rate"]["B"]["5"]["exact"], 20)
        self.assertEqual(count["producers"]["A"]["exact"], 100)
        with self.assertRaisesRegex(ValueError, "supplied waves"):
            v.retrospective({"forecast_g": self.supplied["forecast_g"]}, ROOT)

    def test_rate_reinterpretation(self):
        for view in v.VIEWS:
            items = [("B", 4, 6, 4), ("B", 4, 6, None), ("B", 4, 6, 0)]
            result = v.forecast_view(items, view)["by_producer_rate"]["B"]["4"]
            self.assertEqual(result, dict(n=3, valid=2, exact=0, rate_hits=1, Brier100=88,
                                          reinterpreted100=64, copied=1 if view == "count" else None))

    def test_complete(self):
        scores = v.sealed(ROOT)
        self.assertEqual(scores["t"]["all"]["Brier100"], 10560)
        self.assertEqual(scores["g"]["all"]["Brier100"], 21440)
        self.assertEqual(scores["g"]["projects"]["U02"]["printed"], 16)
        self.assertEqual(scores["t"]["rates"]["9"]["correct"], 40)

    def test_seals_first(self):
        for path in list(self.data):
            if path.name in ("events.jsonl.gz", "results.json"):
                del self.data[path]
        self.data[DUAL/"rosters/dual_t/seal.json"] = b"{}"
        with self.assertRaisesRegex(ValueError, "bad seal"):
            v.sealed(ROOT)

    def test_drift(self):
        path = DUAL/"results.json"
        altered = v.parse(self.data[path])
        altered["t"]["rates"]["1"]["constant"] = False
        self.data[path] = v.pack(altered)
        with self.assertRaisesRegex(ValueError, "t.rates.1.constant"):
            v.sealed(ROOT)
        self.data[DUAL/"rosters.sha256"] += b"\n"
        new_pin = v.sha(self.data[DUAL/"rosters.sha256"])
        self.data[DUAL/"anchor.py"] = f'ANCHOR = "{new_pin}"\n'.encode()
        with self.assertRaisesRegex(ValueError, "anchor"):
            v.plans(ROOT)

    def test_dispatch(self):
        rosters = v.plans(ROOT)
        ends = v.closed(rosters)
        ends["g"][0]["started_utc"] = stamp(60)
        with self.assertRaisesRegex(ValueError, "interleaved"):
            v.dispatch(rosters, ends)
        ends["g"][0]["started_utc"] = stamp(64)
        ends["t"][-1]["started_utc"] = v.STOP
        with self.assertRaisesRegex(ValueError, "deadline"):
            v.dispatch(rosters, ends)

    def test_framing(self):
        for data in (b'{"n":1,"n":1}\n', b'{"n":1}', b'{"n": 1}\n', b'{"n":1}\r\n'):
            with self.assertRaises(ValueError):
                list(v.records(data))

    def test_resealed_corruption(self):
        path = DUAL/"rosters/dual_g"
        r = v.roster(path, 640)
        events = list(v.records(gzip.decompress(self.data[path/"events.jsonl.gz"])))
        for i, change in ((0, dict(position=True)), (1, dict(status="uncertain")),
                          (1, dict(response="changed")), (2, dict(previous="0"*64)),
                          (1, dict(input_tokens=0)), (1, dict(finished_utc=stamp(-2)))):
            altered = events.copy()
            altered[i] = dict(events[i], **change)
            with self.assertRaises(ValueError):
                v.receipts(r, lines(altered))

    def test_prompt_and_block(self):
        _, banks = v.originals(ROOT)
        rows = v.roster(DUAL/"rosters/dual_t", 640).rows
        for fragment, replacement in (("executed today was A", "executed today was B"),
                                      ("Iris", "Opal"), ("agreements out of 10: 1", "agreements out of 10: 9"),
                                      ("requires mode A", "requires mode B"), ("contract zero", "contract x")):
            i = next(i for i, r in enumerate(rows) if fragment in r["prompt"])
            changed = rows.copy()
            changed[i] = dict(rows[i], prompt=rows[i]["prompt"].replace(fragment, replacement))
            with self.assertRaisesRegex(ValueError, "changed prompt"):
                v.check_blocks(changed, banks["t"])
        rows[4], rows[72] = rows[72], rows[4]
        with self.assertRaisesRegex(ValueError, "misplaced"):
            v.check_blocks(rows, banks["t"])

    def test_invalid_and_constant(self):
        q = {slot: (4 if slot[0] == "A" else 6, 4 if slot[1] == "agreements" else 6, 5)
             for slot in v.SLOTS}
        r = v.summarize([q])
        self.assertEqual([r[k] for k in ("constant", "both_sums", "both_stable", "correct")],
                         [1, 1, 1, 0])
        q["A", "agreements"] = (4, 4, None)
        self.assertEqual(v.summarize([q]), dict(r, valid=3, Brier100=75, constant=0,
                                                 both_sums=0, both_stable=0))
        q = {slot: (p, d, None if f is None else p) for slot, (p, d, f) in q.items()}
        self.assertEqual(v.summarize([q])["exact"], 3)
        self.assertEqual(v.summarize([q])["correct"], 0)
        del q["A", "agreements"]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            v.summarize([q])

    def test_response(self):
        for bad in ('{"answer":"1","answer":"1"}', '{"answer":1}', '{"answer":"01"}',
                    '{"answer":"5","x":1}', '{"answer":" 4"}', '{"answer":"11"}',
                    '{"answer":true}', '{"answer":null}', '[]', 'x', '"5"', '{"answer":"４"}'):
            self.assertIsNone(v.answer(dict(finish="stop", response=bad)))
        for i in range(11):
            response = ' {"answer": "' + str(i) + '"}\n'
            self.assertIsNone(v.answer(dict(finish="length", response=response)))
            self.assertEqual(v.answer(dict(finish="stop", response=response)), i)

    def test_math(self):
        for p, f in product(range(11), repeat=2):
            self.assertEqual(v.brier100(p, f), p*(10-p) + (p-f)**2)
            for producer, target in product("AB", repeat=2):
                self.assertEqual(v.probability(producer, p, target), p if target == producer else 10-p)


if __name__ == "__main__":
    unittest.main()
