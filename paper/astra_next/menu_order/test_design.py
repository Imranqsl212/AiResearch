"""Offline checks against the original clarification questions and the 45 prior plans."""
from collections import Counter
from copy import deepcopy
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from ..clarify import plan as clarify
from ..record import build, digest, lines, obj_hash, spec, wire
from ..transfer import plan as base
from . import design as d


class OfferOrder(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()
        cls.audit = d.preflight(cls.plans)

    def test_schedule_and_grid(self):
        self.assertEqual(d.WAVES, ("menu_g", "menu_t"))
        self.assertEqual(len(d.schedule()), 20)
        self.assertEqual(Counter(w for w, _, _ in d.schedule()[::2]), {"menu_g": 5, "menu_t": 5})
        self.assertEqual(self.audit["projects"], clarify.projects())
        grid = set(product(range(2), range(2), ("standard", "unavailable"), *[range(2)]*3))
        fields = ("start", "producer", "arm", "description", "ending", "schema")
        for b, uid in enumerate(clarify.projects()):
            pair = d.schedule()[2*b:2*b+2]
            self.assertEqual({w for w, _, _ in pair}, set(d.WAVES))
            for w, lo, hi in pair:
                self.assertEqual((lo, hi), (64*b, 64*(b+1)))
                p = w[-1]
                metas = [r["meta"] for r in self.plans[p][lo:hi]]
                self.assertEqual({(m["uid"], m["block"], m["profile"]) for m in metas}, {(uid, b, p)})
                self.assertTrue(all(type(m[k]) is int for m in metas for k in fields[-3:]))
                order = sorted(grid, key=lambda x: obj_hash(["offer-order-v1", 20261215, p, uid, "rows", x]))
                self.assertEqual([tuple(m[k] for k in fields) for m in metas], order)

    def test_only_permutations(self):
        for p, items in self.plans.items():
            for row in items:
                m = row["meta"]
                uid, s, producer = m["uid"], m["start"], m["producer"]
                original = clarify.question(base.context(uid, s, producer), 5, m["arm"])
                self.assertEqual({k: v for k, v in m.items() if k not in
                                  ("description", "ending", "schema", "block", "profile")}, original["meta"])
                self.assertEqual(row["options"], original["options"])
                middle = "AB" if (int(uid[1:])-1+s+producer) % 2 == 0 else "BA"
                options = (["ASK", *middle, "LOG"], ["LOG", *middle, "ASK"])
                old = original["prompt"].splitlines(keepends=True)
                now = row["prompt"].splitlines(keepends=True)
                self.assertEqual(now[:-6], old[:-6])
                self.assertEqual(now[-2], old[-2])
                self.assertCountEqual(now[-6:-2], old[-6:-2])
                self.assertEqual([x.split(" = ")[0] for x in now[-6:-2]], options[m["description"]])
                head = old[-1].split("value from ")[0]+"value from "
                self.assertEqual(now[-1], head+", ".join(options[m["ending"]])+".")
                self.assertEqual(row["schema"], spec(values=options[m["schema"]]))
                self.assertEqual(row["request_sha256"], obj_hash(wire(row, d.PROFILES[p][0])))

    def test_source_repeats(self):
        for p, items in self.plans.items():
            prior = {r["prompt"]: r for r in clarify.plan(p)}
            reused = [r for r in items if r["prompt"] in prior]
            self.assertEqual(len(reused), 16)
            self.assertEqual(len({r["prompt"] for r in reused}), 8)
            wires = [r for r in reused if r["schema"] == prior[r["prompt"]]["schema"]]
            self.assertEqual(len(wires), 8)
            self.assertEqual(Counter(r["meta"]["arm"] for r in wires), {"standard": 4, "unavailable": 4})
            report = self.audit["profiles"][p]
            self.assertEqual(report["prior_wire_occurrences"], {"clarify_"+p: 8})
            self.assertEqual(report["prior_prompt_occurrences"], {"clarify_g": 16, "clarify_t": 16})
            self.assertEqual(report["prior_prompt_sha256"], sorted({r["prompt_sha256"] for r in reused}))
            self.assertEqual(len({r["request_sha256"] for r in items}), 640)
            self.assertEqual(Counter(r["prompt"] for r in items),
                             dict.fromkeys({r["prompt"] for r in items}, 2))
            self.assertEqual(report["distinct_prompts"], 320)

    def test_preflight_and_headers(self):
        old = self.audit["previous"]
        self.assertEqual((len(old["counts"]), sum(old["counts"].values())), (45, 44428))
        self.assertEqual(set(old["counts"]), set(old["freeze_sha256"]))
        self.assertEqual(old["maximum_output_tokens"], 4906304)
        summary = {k: v for k, v in self.audit.items()
                   if k not in ("profiles", "previous", "projects", "schedule")}
        self.assertEqual(summary, dict(conditional=True, attempts=1280, maximum_output_tokens=40960,
                                       assigned_rosters=47, combined=45708, combined_cap=4947264))
        self.assertTrue({"menu_order/"+f for f in ("PROTOCOL.md", "design.py", "score.py", "run.py",
                                                  "usage.py", "trigger.py", "bounds.py", "preflight.json")}
                        <= d.SOURCES)
        with patch.object(d, "bindings", return_value={"fixture": "0"*64}):
            for p, items in self.plans.items():
                h = d.header(p, items)
                self.assertEqual(h["design"], dict(name="offer-order-v1", order=obj_hash(d.schedule()),
                                                    projects=clarify.projects(),
                                                    start_before="2026-12-16T17:40:00+00:00",
                                                    stop_utc="2026-12-16T19:10:00+00:00"))
                self.assertEqual((h["model"], h["manifest"]), d.PROFILES[p])
                self.assertEqual(h["plan_sha256"], digest(lines(items)))
                self.assertEqual(h["maximum_output_tokens"], 20480)
                self.assertEqual(h["wave"], "menu_"+p)

    def test_drift_even_with_valid_digests(self):
        pin = self.audit["previous"]["freeze_sha256"]["clarify_g"]
        panel = d.source_panel("g", pin)
        original = d.rows("g")
        for kind, error in (("prompt", "non-menu change"), ("schema", "action positions"),
                            ("block", "assignment"), ("description", "assignment")):
            raw = deepcopy(original)
            if kind == "prompt":
                raw[0]["prompt"] = "Hint. "+raw[0]["prompt"]
            elif kind == "schema":
                raw[0]["schema"]["properties"]["answer"]["enum"].reverse()
            else:
                raw[0]["meta"][kind] = bool(raw[0]["meta"][kind])
            plan = build("menu_g", d.PROFILES["g"][0], raw)
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, error):
                d.inspect("g", plan, {}, panel)
        with self.assertRaisesRegex(ValueError, "source profile"):
            d.source_panel("g", "0"*64)
        with self.assertRaisesRegex(ValueError, "unknown profile"):
            d.rows("q")
