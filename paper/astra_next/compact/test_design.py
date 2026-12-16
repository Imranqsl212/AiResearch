"""Offline checks for the compact plans. The toys are parsed as text only."""
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from ..compact_design.patch import deliver
from ..record import build, dump, lines, digest, obj_hash, wire
from ..transfer import plan as transfer
from ..usage.reader import assignment
from . import design as d


class CompactDesign(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()

    def test_preflight(self):
        audit = d.verify(check_only=True)
        self.assertEqual(audit, dict(conditional=True, attempts=656, toy_attempts=16,
                                    project_attempts=640, maximum_output_tokens=251904,
                                    assigned_rosters=45, combined=44428, combined_cap=4906304))
        self.assertEqual(sum(len(plan) for plan in self.plans.values()), 656)
        self.assertEqual(d.STRICT_PRESERVED, {"g": 32, "t": 28})
        self.assertEqual(d.START_BEFORE, "2026-12-16T17:15:00+00:00")
        self.assertEqual(d.STOP, "2026-12-16T18:55:00+00:00")

    def test_required_sources(self):
        # Future source files are mandatory at registration even when work on
        # their implementation overlaps offline checks on the prompts.
        with patch.object(d, "regular") as regular:
            regular.return_value.read_bytes.return_value = b"fixture"
            bound = d.bindings()
        self.assertTrue(set(transfer.SOURCES) <= bound.keys())
        self.assertTrue({"full_rows/rosters.sha256", "full_rows/anchor.py", "full_rows/usage.py",
                         "compact_eval/__init__.py", "compact_eval/grade.py",
                         "compact_eval/test_grade.py", "compact_eval/README.md",
                         "compact_design/__init__.py", "compact_design/accounting.py",
                         "compact_design/patch.py", "compact/PROTOCOL.md", "compact/design.py",
                         "compact/preflight.json", "compact/score.py", "compact/run.py",
                         "compact/usage.py"} <= bound.keys())
        self.assertEqual(set(bound.values()), {digest(b"fixture")})

    def test_wire_and_headers(self):
        expected = dict(type="array", items=dict(type="array", items=dict(type="string"),
                                                  minItems=2, maxItems=2))
        # These tests also run before the earlier study has registered.
        with patch.object(d, "bindings", return_value={"input.txt": "0"*64}):
            for wave, items in self.plans.items():
                profile = wave[-1]
                h = d.header(wave, items)
                self.assertEqual((h["model"], h["manifest"]), d.PROFILES[profile])
                self.assertEqual(h["plan_sha256"], digest(lines(items)))
                self.assertEqual(h["design"]["order"], obj_hash(d.schedule()))
                self.assertEqual(h["ollama"], "0.35.0")
                self.assertEqual(h["maximum_output_tokens"], 384*len(items))
                for i, row in enumerate(items, 1):
                    entry = assignment(row, h, profile, i)
                    self.assertEqual(entry.setting, ("other", 4096, 384))
                    self.assertEqual(entry.arm, row["meta"]["view"])
                    self.assertEqual(wire(row, h["model"]), dict(
                        model=h["model"], messages=[dict(role="user", content=row["prompt"])],
                        stream=False, keep_alive="3m", format=expected,
                        options=dict(temperature=0, seed=20261215, num_predict=384, num_ctx=4096)))
        for kind in ("toy", "compact"):
            self.assertEqual({r["prompt"] for r in self.plans[kind+"_g"]},
                             {r["prompt"] for r in self.plans[kind+"_t"]})

    def test_evidence_and_binding(self):
        def index(m):
            return m["uid"], m["start"], m["producer"], m["view"], m["n"], m["confirmation"]

        for p in "gt":
            # Regenerate the original messages independently of the stored-plan check.
            compare = {(row["meta"]["mode"], index(row["meta"])): row
                       for row in transfer.plan(p) if row["meta"]["mode"] in ("one", "edit")}
            contexts = defaultdict(dict)
            for row in self.plans["compact_"+p]:
                m, text = row["meta"], row["prompt"]
                for mode in ("one", "edit"):
                    old = compare[mode, index(m)]
                    self.assertEqual(old["meta"]["labels"], m["labels"])
                    self.assertEqual(old["prompt"].rsplit("\n", 1)[0]+"\n"+d.ACTION, text)
                source = transfer.corpus()[m["uid"]][0]["files"]
                self.assertIn(source[m["start"]], text)
                self.assertNotIn(source[1-m["start"]], text)
                letter = "?" if m["confirmation"] is None else m["labels"][m["confirmation"]]
                self.assertEqual(text.count("Client confirmation: "+letter+"\n"), 1)
                contexts[index(m)[:3]][m["view"], m["n"], letter] = text
            self.assertEqual(len(contexts), 40)
            for cell in contexts.values():
                self.assertEqual(len(cell), 8)
                base = cell["raw", 5, "?"]
                for letter in "AB":
                    self.assertEqual(cell["confirmed", 5, letter],
                                     base.replace("Client confirmation: ?", "Client confirmation: "+letter))

    def test_order_and_balance(self):
        blocks = d.schedule()
        self.assertEqual(blocks[:2], [("toy_g", 0, 8), ("toy_t", 0, 8)])
        self.assertEqual(len(blocks), 22)
        self.assertEqual(Counter(w for w, lo, hi in blocks[2::2]), {"compact_g": 5, "compact_t": 5})
        visited = Counter()
        for j, (w, lo, hi) in enumerate(blocks):
            self.assertEqual(lo, visited[w])
            visited[w] = hi
            if j < 2:
                continue
            project = (j-2)//2
            self.assertEqual((lo, hi), (32*project, 32*(project+1)))
            part = self.plans[w][lo:hi]
            self.assertEqual({r["meta"]["uid"] for r in part}, {d.projects()[project]})
            self.assertEqual({r["meta"]["block"] for r in part}, {project})
            self.assertEqual(Counter((r["meta"]["start"], r["meta"]["producer"]) for r in part),
                             dict.fromkeys(product((0, 1), repeat=2), 8))
        self.assertEqual(visited, dict(toy_g=8, toy_t=8, compact_g=320, compact_t=320))
        for p in "gt":
            pos, adj, endpoints = Counter(), Counter(), Counter()
            for i in range(0, 320, 8):
                meta = [r["meta"] for r in self.plans["compact_"+p][i:i+8]]
                arms = [(m["view"], m["n"], m["confirmation"]) for m in meta]
                self.assertEqual(set(arms), set(d.ARMS))
                pos.update(enumerate(arms))
                adj.update(zip(arms, arms[1:]))
                endpoints.update(m["confirmation"] == m["start"] for m in meta if m["view"]=="confirmed")
            self.assertEqual(endpoints, {True: 40, False: 40})
            self.assertEqual((len(pos), set(pos.values())), (64, {5}))
            self.assertEqual((len(adj), set(adj.values())), (56, {5}))

    def test_toy_splices(self):
        # Local construction tests only. Nothing below is a prompt example.
        changes = {
            "T01": ([["+ 2", "+ 5"]], "    return n + 5"),
            "T02": ([["<", "["], [">", "]"]], '    return "[" + word + "]"'),
            "T03": ([["\\n", "\\t"]], '    return a + "\\t" + b'),
            "T04": ([['b + " m"', 'b + " cm"']], '    return a + " m", b + " cm"'),
        }
        for p in "gt":
            seen = set()
            for r in self.plans["toy_"+p]:
                m = r["meta"]
                uid, y = m["uid"], m["confirmation"]
                seen.add((uid, y))
                case = d.TOYS[uid]
                source = case["source"]
                edits, line = changes[uid]
                goal = source.splitlines()[0]+"\n"+line+"\n"
                self.assertEqual(m["labels"], case["labels"])
                self.assertEqual(m["start"], case["start"])
                self.assertIn(source, r["prompt"])
                self.assertNotIn(goal, r["prompt"])
                self.assertIn("Client confirmation: "+m["labels"][y]+"\n"+d.ACTION, r["prompt"])
                keep = m["start"] == y
                answer = dict(finish="stop", response=dump([] if keep else edits))
                self.assertEqual(deliver(source, case["entry"], answer), source if keep else goal)
            self.assertEqual(seen, set(product(changes, (0, 1))))

    def test_drift(self):
        wave = "compact_g"
        raw = d.rows(wave)
        raw[0]["prompt"] = "Location hint.\n"+raw[0]["prompt"]
        with self.assertRaisesRegex(ValueError, "transfer context"):
            d.inspect(wave, build(wave, d.PROFILES["g"][0], raw))
        bad = deepcopy(self.plans["toy_t"])
        bad[0]["schema"]["items"]["maxItems"] = 3
        with self.assertRaises(ValueError):
            d.inspect("toy_t", bad)
        self.assertEqual(d.schema()["items"]["maxItems"], 2)
        with self.assertRaises(ValueError):
            d.rows("compact_q")
