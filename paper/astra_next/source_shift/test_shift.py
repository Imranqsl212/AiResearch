"""Constructed assignments only. No study artifacts are opened."""
from fractions import Fraction as F
import gzip
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import unittest
from unittest.mock import patch

from ..channel_shift.region import Form, path_pass
from ..consistency_edit.trace import fingerprint
from ..usage.protocols import PROFILES
from .__main__ import exact, markdown
from .bounds import Span, assess
from .study import ARMS, NAMES, profile, replay


def corners(delta, groups, share):
    """Vertices at fixed overall share have at most one partially used group."""
    keys = list(groups)
    for i, (x, y) in enumerate(keys):
        others = keys[:i] + keys[i+1:]
        for bits in product((0, 1), repeat=len(others)):
            take = [groups[k] * b for k, b in zip(others, bits)]
            left = share - sum(take)
            if 0 <= left <= groups[x, y]:
                yield (delta[0] + x*left + sum(k[0]*v for k, v in zip(others, take)),
                       delta[1] + y*left + sum(k[1]*v for k, v in zip(others, take)))


def direct(points, p, r, strict):
    """Clip by P using every segment. A strict P also needs a point above p."""
    repairs = [y for x, y in points if x >= p]
    for (x, y), (u, v) in combinations(points, 2):
        if (x - p)*(u - p) < 0:
            repairs.append(y + (v-y)*(p-x)/(u-x))
    possible = any(y > r for y in repairs) and (not strict or max(x for x, y in points) > p)
    always = all((x > p or x == p and not strict) and y > r for x, y in points)
    return possible, always


def joint_gain(delta, groups):
    """Unrestricted-share box vertices plus segment crossings of P = R."""
    vertices = set()
    for bits in product((0, 1), repeat=len(groups)):
        steps = [((x, y), m*b) for ((x, y), m), b in zip(groups.items(), bits)]
        vertices.add((delta[0] + sum(x*w for (x, y), w in steps),
                      delta[1] + sum(y*w for (x, y), w in steps)))
    gains = list(map(min, vertices))
    for (x, y), (u, v) in combinations(vertices, 2):
        if (x-y)*(u-v) < 0:
            gains.append(x + (u-x)*(x-y)/(x-y+v-u))
    return max(gains)


class Geometry(unittest.TestCase):
    def test_opposing_endpoints(self):
        out = assess((-F(1, 10), F(1, 10)), {(F(1, 5), -F(1, 5)): F(1)})
        for result in out.values():
            self.assertIsNone(result["possible"])
        self.assertEqual(out["positive"]["max_min_slack"], 0)
        self.assertEqual(out["positive"]["preservation_weight"], F(1, 2))

    def test_split_guarantee_and_singleton(self):
        out = assess((F(1, 10), F(0)), {(F(1, 5), 0): F(1, 2), (-F(1, 5), 0): F(1, 2)})
        self.assertEqual(out["five"]["guaranteed"], [Span(hi=F(1, 4)), Span(lo=F(3, 4))])
        out = assess((F(1, 20), F(0)), {(-F(1, 10), 0): F(1)})
        self.assertEqual(out["five"]["possible"], Span(hi=F(0)))

    def test_independent_slice_enumeration(self):
        rng = Random(311)
        targets = {"five": (F(1, 20), -F(1, 20), False),
                   "tight": (F(1, 20), -F(1, 40), False), "positive": (0, 0, True)}
        for _ in range(60):
            delta, *vs = [(F(rng.randint(-4, 4), 40), F(rng.randint(-4, 4), 40))
                          for _ in range(4)]
            groups = {}
            for v, size in zip(vs, (1, 2, 3)):
                groups[v] = groups.get(v, 0) + F(size, 6)
            out = assess(delta, groups)
            self.assertEqual(out["positive"]["max_min_slack"], joint_gain(delta, groups))
            cuts = {F(i, 12) for i in range(13)}
            for t in out.values():
                for span in [t["possible"], *t["guaranteed"]]:
                    if span:
                        cuts.update([span.lo, span.hi])
            for share in cuts:
                pts = set(corners(delta, groups, share))
                for name, spec in targets.items():
                    some, every = out[name]["possible"], out[name]["guaranteed"]
                    self.assertEqual((bool(some and some.contains(share)),
                                      any(s.contains(share) for s in every)), direct(pts, *spec))


def roster(k):
    """Ideal Raw response with KEEP on ties. Half of Masked answers switch."""
    wave = "transfer_" + k
    for i, s, z, mode, (view, n, c) in product(range(1, 11), (0, 1), (0, 1),
                                              ("pair", "one", "edit"), ARMS):
        meta = dict(uid=f"U{i:02}", start=s, producer=z, mode=mode, view=view,
                    n=n, confirmation=c, labels="AB")
        row = dict(meta, trial_id=fingerprint([wave, meta])[:24], valid=False,
                   kind="invalid", finish="length",
                   primary=None, independent=None, complete=None, upstream=None, joint=None)
        if mode == "edit" and view in ("raw", "masked"):
            switch = z != s if n is None else (n if s == z else 10 - n) < 5
            if switch:
                bits = [s == 1, s == 0]
                row.update(valid=True, kind="change", finish="stop",
                           details=dict(file="a"*64, primary=bits, independent=bits, complete=bits),
                           integration=dict(passes=bits), primary=1-s, independent=1-s,
                           complete=1-s, upstream=1-s, joint=1-s)
        yield row


def synthetic():
    files = {}
    for k in NAMES:
        wave = "transfer_" + k
        model, manifest = PROFILES[k]
        header = dict(count=2160, wave=wave, design="transfer/README.md", model=model, manifest=manifest)
        seal = dict(count=2160, events="f"*64, freeze=fingerprint(header))
        files[wave, "freeze.json"] = json.dumps(header).encode()
        files[wave, "seal.json"] = json.dumps(seal).encode()
    return files


def run(files):
    def fetch(path):
        key = path.parent.name, path.name
        if key not in files:
            raise FileNotFoundError(key)
        return files[key]

    with patch.object(Path, "read_bytes", fetch):
        return replay(Path("synthetic"))


class Replay(unittest.TestCase):
    def test_project_heterogeneity_can_change_feasibility(self):
        # Equal numbers of ideal and reversed projects. Their count effects cancel.
        rows = []
        for g in roster("t"):
            if g["mode"] != "edit" or g["view"] not in ("raw", "masked"):
                continue
            n, z = g["n"], g["producer"]
            y = z if n in (None, 5) else int(z ^ (n < 5) ^ (g["uid"] > "U05"))
            rows.append(dict(g, guarded_joint=y))
        scenarios = profile(rows)["scenarios"]
        for key in ("common", "count_pair"):
            self.assertIsNone(scenarios[key]["targets"]["positive"]["possible"])
        free = scenarios["project_start_pair"]["targets"]
        self.assertEqual(free["positive"]["possible"], Span(left=False, right=False))
        self.assertEqual(free["positive"]["max_min_slack"], F(1, 10))
        self.assertEqual(free["five"]["possible"], Span(F(1, 8), F(7, 8)))
        self.assertEqual(free["five"]["guaranteed"], [])

    def test_example(self):
        files = synthetic()
        obj = dict(profiles={k: list(roster(k)) for k in NAMES})
        files["transfer", "grades.json.gz"] = gzip.compress(json.dumps(obj).encode())
        data = run(files)
        self.assertIn("[0, 3/4)", markdown(data))
        json.dumps(exact(data), default=str)
        for row in data["profiles"].values():
            self.assertEqual(row["raw_linked"], (F(4, 5), F(3, 5)))
            self.assertEqual(row["raw_unrelated"], (F(3, 5), F(2, 5)))
            self.assertEqual(row["masked"], (F(1, 2), F(1, 2)))
            for scope, scenario in row["scenarios"].items():
                for target, common, some, every in [
                    ("five", F(3, 4), F(7, 8), F(3, 8)),
                    ("tight", F(5, 8), F(13, 16), F(5, 16)),
                    ("positive", F(1, 2), F(3, 4), F(1, 4))]:
                    case = scenario["targets"][target]
                    if scope == "common":
                        some = every = common
                    self.assertEqual(case["possible"], Span(hi=some, right=False))
                    self.assertEqual(case["guaranteed"], [Span(hi=every, right=False)])
        rows = obj["profiles"]["g"]
        rows[-1] = rows[0]
        files["transfer", "grades.json.gz"] = gzip.compress(json.dumps(obj).encode())
        with self.assertRaisesRegex(ValueError, "unexpected assignment"):
            run(files)

    def test_seal_gate_before_grades(self):
        files = synthetic()
        files["transfer_g", "seal.json"] = json.dumps(dict(count=2159)).encode()
        with self.assertRaisesRegex(ValueError, "completion seal"):
            run(files)
        del files["transfer_g", "seal.json"]
        with self.assertRaisesRegex(FileNotFoundError, "seal.json"):
            run(files)

    def test_common_path_against_channel_shift(self):
        rng = Random(123)
        selected = [g for g in roster("t") if g["view"] in ("raw", "masked") and g["mode"] == "edit"]
        for i in range(17):
            for row in selected:
                # Include a strict repair crossing and a closed preservation crossing.
                y = row["joint"] if row["valid"] else row["start"]
                if i == 1 and row["view"] == "masked":
                    y = row["start"] if row["uid"] <= "U06" else None
                row["guarded_joint"] = rng.choice([0, 1, None]) if i >= 2 else y
            data = profile(selected)
            forms = []
            for endpoint in (0, 1):
                def calculate(x, y):
                    rates = {1: 1-y, 4: 1-x, 5: F(1, 2), 6: x, 9: y}
                    total = F(0)
                    for g in selected:
                        if g["guarded_joint"] != g["start"] ^ endpoint:
                            continue
                        if g["n"] is None:
                            total -= F(1, 40)
                        else:
                            q = rates[g["n"]]
                            total += F(q if g["producer"] == g["guarded_joint"] else 1-q, 100)
                    return total
                base = calculate(0, 0)
                forms.append(Form(base, calculate(1, 0)-base, calculate(0, 1)-base))
            for key, margin in [("five", F(1, 20)), ("tight", F(1, 40))]:
                old = path_pass(*forms, margin)
                span = Span(old["lower"], old["upper"], old["include_lower"],
                            old["include_upper"]) if old else None
                self.assertEqual(data["scenarios"]["common"]["targets"][key]["possible"], span)
