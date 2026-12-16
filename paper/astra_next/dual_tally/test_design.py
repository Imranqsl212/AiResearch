"""Offline checks of the forecast text, assignment grid and 47 earlier plans."""
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from ..forecast import study as forecast
from ..record import build, digest, lines, obj_hash, spec, wire
from ..transfer import plan as base
from . import design as d


class DualTallyDesign(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()
        cls.audit = d.preflight(cls.plans)

    def test_schedule_and_grid(self):
        self.assertEqual(d.WAVES, ("dual_g", "dual_t"))
        self.assertEqual(len(d.schedule()), 20)
        self.assertEqual(Counter(w for w, _, _ in d.schedule()[::2]), {"dual_t": 5, "dual_g": 5})
        projects = sorted(base.corpus(), key=lambda u: obj_hash(["dual-tally-v1", 20261215, "projects", u]))
        self.assertEqual(self.audit["projects"], projects)
        self.assertEqual(len(projects), 10)
        grid = set(product(range(2), range(2), (1, 4, 6, 9), "AB", ("agreements", "mismatches")))
        fields = ("start", "producer", "n", "target", "stat")
        for b, uid in enumerate(projects):
            pair = d.schedule()[2*b:2*b+2]
            self.assertEqual([w for w, _, _ in pair], ["dual_"+p for p in ("gt" if b % 2 else "tg")])
            for w, lo, hi in pair:
                self.assertEqual((lo, hi), (64*b, 64*(b+1)))
                p = w[-1]
                metas = [r["meta"] for r in self.plans[p][lo:hi]]
                self.assertEqual({m["uid"] for m in metas}, {uid})
                self.assertTrue(all(set(m) == {"uid", "labels", *fields} for m in metas))
                self.assertTrue(all(type(m[k]) is int for m in metas for k in fields[:3]))
                order = sorted(grid, key=lambda x: obj_hash(["dual-tally-v1", 20261215, p, uid, "rows", x]))
                self.assertEqual([tuple(m[k] for k in fields) for m in metas], order)

    def test_only_tally_and_target_change(self):
        for p, items in self.plans.items():
            source = {}
            for r in forecast.plan(p):
                m = r["meta"]
                if m["view"] == "raw" and m["n"] != 5:
                    source[m["uid"], m["start"], m["producer"], m["n"]] = r
            groups = defaultdict(list)
            for row in items:
                m = row["meta"]
                key = m["uid"], m["start"], m["producer"], m["n"]
                groups[key].append(row)
                orig = source[key]
                self.assertEqual(m["labels"], orig["meta"]["labels"])
                self.assertEqual(row["options"], orig["options"])
                self.assertEqual(row["schema"], orig["schema"])
                self.assertEqual(row["schema"], spec(values=map(str, range(11))))
                self.assertEqual(row["request_sha256"], obj_hash(wire(row, d.PROFILES[p][0])))
                old = orig["prompt"].splitlines(keepends=True)
                now = row["prompt"].splitlines(keepends=True)
                self.assertEqual(now[:-6], old[:-4])
                self.assertEqual(now[-3:-1], old[-3:-1])
                self.assertEqual(now[-1], old[-1].replace("client requires mode A.",
                                                          f"client requires mode {m['target']}."))
                self.assertEqual(now[-6], f"The mode executed today was {m['labels'][m['producer']]}.\n")
                self.assertEqual(now[-5], "Agreements count cards that run the requested mode. "
                                          "Mismatches count cards that run the opposite mode.\n")
                runner = old[-4].split()[0]
                self.assertEqual(old[-4], f"{runner} matches out of 10: ?\n")
                self.assertTrue(now[-11].startswith(f"Today {runner} ran a mode."))
                logs = {line.split(":")[0]: line.split(":")[1].split() for line in now[-10:-6]}
                req, ran = logs[runner+" requested"], logs[runner+" executed"]
                self.assertEqual((len(req), len(ran)), (10, 10))
                n = sum(x == y for x, y in zip(req, ran, strict=True))
                self.assertEqual(n, m["n"])
                digit = n if m["stat"] == "agreements" else 10-n
                self.assertEqual(now[-4], f"{runner} {m['stat']} out of 10: {digit}\n")
            self.assertEqual(set(groups), set(source))
            self.assertEqual(len(groups), 160)
            for quartet in groups.values():
                self.assertEqual(len(quartet), 4)
                self.assertEqual(len({len(r["prompt"].encode()) for r in quartet}), 1)
                self.assertEqual({(r["meta"]["stat"], r["meta"]["target"]) for r in quartet},
                                 set(product(("agreements", "mismatches"), "AB")))

    def test_novelty_and_prior_totals(self):
        old = self.audit["previous"]
        self.assertEqual((len(old["counts"]), sum(old["counts"].values())), (47, 45708))
        self.assertEqual(set(old["counts"]), set(old["freeze_sha256"]))
        self.assertEqual(old["maximum_output_tokens"], 4947264)
        self.assertEqual(old["distinct_prompt_sha256"], 21110)
        self.assertEqual(digest(d.pin_bytes(old["freeze_sha256"], ("menu_g", "menu_t"))), d.MENU_PIN)
        summary = {k: v for k, v in self.audit.items()
                   if k not in ("profiles", "previous", "projects", "schedule")}
        self.assertEqual(summary, dict(conditional=True, attempts=1280, maximum_output_tokens=40960,
                                       assigned_rosters=49, combined=46988, combined_cap=4988224))
        self.assertEqual({r["prompt"] for r in self.plans["g"]}, {r["prompt"] for r in self.plans["t"]})
        self.assertEqual(len({r["request_sha256"] for rows in self.plans.values() for r in rows}), 1280)
        for p, items in self.plans.items():
            report = self.audit["profiles"][p]
            self.assertEqual(report["prior_distinct_prompts"], 0)
            self.assertEqual(report["prior_prompt_occurrences"], {})
            self.assertEqual(report["prior_wire_occurrences"], {})
            self.assertEqual(report["prior_prompt_sha256"], [])
            self.assertEqual(report["source_questions"], 160)
            self.assertEqual(len({r["prompt"] for r in items}), 640)
            self.assertEqual((report["distinct_prompts"], report["distinct_requests"]), (640, 640))

    def test_header_and_sources(self):
        own = {s.split("/")[1] for s in d.SOURCES if s.startswith("dual_tally/")}
        self.assertEqual(own, {"__init__.py", "PROTOCOL.md", "design.py", "score.py", "run.py",
                               "test_design.py", "test_score.py", "usage.py", "bounds.py"})
        self.assertFalse(any(s.endswith(("preflight.json", "anchor.py")) for s in d.SOURCES))
        self.assertTrue({"forecast/study.py", "menu_order/rosters.sha256"} <= d.SOURCES)
        with patch.object(d, "bindings", return_value={"fixture": "0"*64}):
            for p, items in self.plans.items():
                h = d.header(p, items)
                self.assertEqual(h["design"], dict(name="dual-tally-v1", order=obj_hash(d.schedule()),
                                                    projects=d.projects(),
                                                    start_before="2026-12-16T18:15:00+00:00",
                                                    stop_utc="2026-12-16T19:45:00+00:00"))
                self.assertEqual((h["model"], h["manifest"]), d.PROFILES[p])
                self.assertEqual(h["plan_sha256"], digest(lines(items)))
                self.assertEqual((h["count"], h["maximum_output_tokens"]), (640, 20480))
                self.assertEqual(h["wave"], "dual_"+p)
        pins = d.pin_bytes({"dual_g": "g", "dual_t": "t"})
        self.assertEqual(pins, b"g  dual_g\nt  dual_t\n")
        self.assertIn(digest(pins).encode(), d.anchor_bytes(pins))

    def test_drift_even_with_valid_digests(self):
        pin = self.audit["previous"]["freeze_sha256"]["forecast_g"]
        panel = d.source_panel("g", pin)
        original = d.rows("g")
        for kind, error in (("prompt", "non-display change"), ("digit", "incorrect display"),
                            ("schema", "assignment"), ("extra", "assignment"), ("start", "assignment"),
                            ("position", "assignment")):
            raw = deepcopy(original)
            if kind == "prompt":
                raw[0]["prompt"] = "Hint. "+raw[0]["prompt"]
            elif kind == "digit":
                parts = raw[0]["prompt"].split("\n")
                parts[-4] = parts[-4][:-1]+"5"
                raw[0]["prompt"] = "\n".join(parts)
            elif kind == "schema":
                raw[0]["schema"]["properties"]["answer"]["enum"].reverse()
            elif kind == "position":
                raw.reverse()
            else:
                raw[0]["meta"][kind] = bool(raw[0]["meta"].get(kind))
            plan = build("dual_g", d.PROFILES["g"][0], raw)
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, error):
                d.inspect("g", plan, {}, panel)
        first = self.plans["g"][0]
        with self.assertRaisesRegex(ValueError, "previously planned"):
            d.inspect("g", self.plans["g"], {first["prompt_sha256"]: []}, panel)
        with self.assertRaisesRegex(ValueError, "source profile"):
            d.source_panel("g", "0"*64)
        with self.assertRaisesRegex(ValueError, "unknown profile"):
            d.rows("q")
