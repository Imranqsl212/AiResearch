"""Artificial summary tables and exhaustive finite comparisons only."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
from unittest import TestCase

from .__main__ import markdown
from .region import BASE, CHANCE, Form, GAIN, MARGINS, assess, distance, path_pass
from .study import MATCH, profile, read, summary


def artificial(groups,control):
    """K = start, S = opposite, F = neither, I = invalid and therefore start."""
    values = {}
    for n,raw_rows in [*groups.items(),(None,control)]:
        a = dict(valid=0,follow=0,identified=0,retained=0,kept_mass=0,repaired_mass=0,
                 rows=40,working_mass=200,faulty_mass=200)
        for same,tag in [(0,"switching_follow"),(1,"preserving_follow")]:
            a[tag] = dict(rows=20,follow=0,neither=0)
            for reply in raw_rows[same]:
                k = reply in "KI"
                r = reply=="S"
                w = 5 if n is None else (n if same else 10-n)
                follow = k if same else r
                a["valid"] += reply!="I"
                a["follow"] += follow
                a["retained"] += k
                a["identified"] += k+r
                a["kept_mass"] += w*k
                a["repaired_mass"] += (10-w)*r
                a[tag]["follow"] += follow
                a[tag]["neither"] += not (k or r)
        values[str(n)] = a
    masked = values.pop("None")
    raw = {k:sum(r[k] for r in values.values()) for k,v in masked.items() if type(v) is int}
    return dict(guarded=dict(raw=raw,masked=masked),rates=dict(raw=values))


def ideal():
    rows = {n:(("K" if n<=5 else "S")*20,("K" if n>=5 else "S")*20) for n in MATCH}
    return artificial(rows,("K"*20,"K"*10+"S"*10))


def experiment():
    edit = ideal()
    parts = {}
    for view,table in edit["guarded"].items():
        p = table["kept_mass"]/table["working_mass"]
        r = table["repaired_mass"]/table["faulty_mass"]
        table.update(preservation=p,repair=r,success=(p+r)/2)
        parts[view] = {k:table[k]//10 for k in ("rows","working_mass","faulty_mass",
                                               "kept_mass","repaired_mass")}
        parts[view].update(preservation=p,repair=r,success=(p+r)/2)
    diff = dict(preservation=.05,repair=.35,success=.2)
    ids = [f"U{i:02d}" for i in range(1,11)]
    edit.update(by_project={i:parts for i in ids},raw_minus_masked=diff,
                sensitivity=dict(per_project={i:diff for i in ids},equal_organization=diff))
    usage = {k:dict(rows=720,seconds=100,generated_tokens=50) for k in ("pair","one","edit")}
    return dict(blocks=20,by_profile={k:dict(interfaces=dict(edit=edit),usage=usage) for k in ("t","g")})


class Weights(TestCase):
    def test_nominal_tie_and_mask(self):
        data = profile(ideal())
        self.assertEqual((data["raw_calls"],data["masked_calls"]),(200,40))
        self.assertEqual(data["masked"],(F(3,4),F(1,4)))
        self.assertEqual(data["nominal"]["raw"],(F(4,5),F(3,5)))
        self.assertEqual(data["chance_path_slope"],(F(-1,5),F(-1,5)))
        self.assertEqual(data["corners"][0]["raw"],(F(3,5),F(2,5)))
        for screen in data["criteria"].values():
            self.assertTrue(screen["nominal_pass"])
            change = screen["nearest_status_change"]
            self.assertEqual(change["boundary"],BASE)
            self.assertEqual(change["radius"],0)
            self.assertFalse(change["attained"])
            self.assertEqual(screen["chance_path_pass"],
                             dict(lower=0,upper=0,include_lower=True,include_upper=True))

    def test_unresponsive_delivery(self):
        for letter in "KSIF":
            control = (letter*20,)*2
            data = profile(artificial(dict.fromkeys(MATCH,control),control))
            self.assertEqual(data["masked"],(int(letter in "KI"),int(letter=="S")))
            self.assertEqual(data["raw_invalid"],200 if letter=="I" else 0)
            self.assertEqual(data["masked_invalid"],40 if letter=="I" else 0)
            for screen in data["criteria"].values():
                self.assertFalse(screen["possible"])
                self.assertIsNone(screen["nearest_status_change"])
                self.assertIsNone(screen["chance_path_pass"])

    def test_explicit_probability_mass(self):
        rng = random.Random(20261215)
        def two():
            return [rng.choices("KSIF",k=20) for _ in range(2)]
        for _ in range(5):
            rows = {n:two() for n in MATCH}
            control = two()
            data = profile(artificial(rows,control))
            p,r = (Form(**data["raw_minus_masked"][k]) for k in ("preservation","repair"))
            for u in range(5,11):
                for v in range(u,11):
                    mass = [0]*4
                    for n,q in zip(MATCH,[10-v,10-u,5,u,v],strict=True):
                        for same in (0,1):
                            for target in range(10):
                                working = (target<q)==bool(same)
                                mass[int(not working)] += 1
                                for response in rows[n][same]:
                                    mass[2+int(not working)] += (response in "KI" if working else response=="S")
                    self.assertEqual(mass[:2],[50,50])
                    z = F(u,10),F(v,10)
                    self.assertEqual((p.at(z),r.at(z)),
                                     tuple(F(a,1000)-b for a,b in zip(mass[2:],data["masked"])))

    def test_refuse_bad_inputs(self):
        for name in ("kept_mass","retained","follow","valid","rows"):
            edit = ideal()
            edit["rates"]["raw"]["6"][name] += 1
            with self.assertRaises(ValueError):
                profile(edit)
        edit = ideal()
        edit["rates"]["raw"]["6"]["switching_follow"]["rows"] = 19
        with self.assertRaises(ValueError):
            profile(edit)
        data = experiment()
        data["by_profile"]["g"]["usage"]["edit"]["rows"] = 719
        with self.assertRaises(ValueError):
            summary(data)

    def test_seals_before_summary(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"transfer").mkdir()
            (root/"transfer/results.json").write_text(json.dumps(experiment()))
            for profile_name in ("t","g"):
                with self.assertRaises(FileNotFoundError):
                    read(root)
                wave = "transfer_"+profile_name
                folder = root/"runs"/wave
                folder.mkdir(parents=True)
                raw = json.dumps(dict(wave=wave,count=2160),sort_keys=True,separators=(",",":"))
                (folder/"freeze.json").write_text(raw)
                seal = dict(count=2160,freeze=sha256(raw.encode()).hexdigest(),events="1"*64)
                (folder/"seal.json").write_text(json.dumps(seal))
            data = read(root)
            self.assertEqual(set(data["profiles"]),{"t","g"})
            self.assertIn("3/5, 9/10",markdown(data))
            self.assertIn("> 0",markdown(data))
            json.dumps(data,default=str,sort_keys=True,allow_nan=False)
            (folder/"seal.json").write_text(json.dumps(dict(seal,count=999)))
            with self.assertRaises(ValueError):
                read(root)


class Geometry(TestCase):
    def test_interior_nearest_and_open_boundary(self):
        flat = Form(F(1,4),0,0)
        # Need x+y >= 1.6 or x+y > 1.6, respectively.
        exact = assess(Form(F(-31,20),1,1),flat,GAIN)
        strict = assess(flat,Form(F(-33,20),1,1),GAIN)
        for data,include in ((exact,True),(strict,False)):
            cut = data["nearest_status_change"]
            self.assertEqual(cut["radius"],GAIN)
            self.assertEqual(cut["boundary"],(F(13,20),F(19,20)))
            self.assertEqual(cut["attained"],include)
        self.assertGreater(sum(strict["nearest_status_change"]["toward"]),F(8,5))

    def test_individual_targets_can_conflict(self):
        # Need x>=.8 and y<.8 despite x<=y. Relaxed closure has a spurious point.
        p,r = Form(F(-3,4),1,0),Form(F(3,4),0,-1)
        result = assess(p,r,GAIN)
        self.assertFalse(result["possible"])
        self.assertEqual(result["pass_closure_vertices"],[])
        self.assertIsNone(result["nearest_status_change"])
        self.assertGreaterEqual(p.at((1,1)),GAIN)
        self.assertGreater(r.at(CHANCE),-GAIN)

    def test_simultaneous_hits(self):
        p,r = Form(F(-1,2),1,0),Form(F(-9,10),0,1)
        # Failure is x < .55 or y <= .85. At the common radius only the second works.
        result = assess(p,r,GAIN)
        self.assertTrue(result["nominal_pass"])
        change = result["nearest_status_change"]
        self.assertEqual(change["radius"],GAIN)
        self.assertTrue(change["attained"])
        self.assertEqual(change["boundary"][1],F(17,20))

    def test_half_open_path(self):
        p,r = Form(F(-19,40),1,0),Form(F(3,4),0,-1)
        self.assertEqual(path_pass(p,r,GAIN),dict(lower=F(1,4),upper=F(3,4),
                                                  include_lower=False,include_upper=True))
        # Equality on repair is excluded even for a constant affine function.
        self.assertIsNone(path_pass(p,Form(-GAIN,0,0),GAIN))
        never_fails = assess(Form(GAIN,0,0),Form(0,0,0),GAIN)
        self.assertTrue(never_fails["all_pass"])
        self.assertIsNone(never_fails["nearest_status_change"])

    def test_independent_grid(self):
        rng = random.Random(20261215)
        def form():
            return Form(*(F(rng.randint(-10,10),20) for _ in range(3)))
        for _ in range(50):
            p,r = form(),form()
            for m in MARGINS:
                def good(z):
                    return p.at(z)>=GAIN and r.at(z)>-m
                result = assess(p,r,m)
                cut = result["nearest_status_change"]
                span = result["chance_path_pass"]
                for step in range(41):
                    h = F(step,40)
                    z = tuple((1-h)*b+h*c for b,c in zip(BASE,CHANCE))
                    hit = bool(span and (h>span["lower"] or (h==span["lower"] and span["include_lower"]))
                               and (h<span["upper"] or (h==span["upper"] and span["include_upper"])))
                    self.assertEqual(good(z),hit)
                if cut:
                    z = cut["boundary"]
                    self.assertEqual(distance(z),cut["radius"])
                    self.assertEqual(good(z)!=good(BASE),cut["attained"])
                    if not cut["attained"]:
                        for n in (2,100,1000):
                            near = tuple(a+(b-a)/n for a,b in zip(z,cut["toward"]))
                            self.assertNotEqual(good(near),good(BASE))
                for i,j in product(range(10,21),repeat=2):
                    z = F(i,20), F(j,20)
                    if i<=j and good(z)!=good(BASE):
                        self.assertIsNotNone(cut)
                        self.assertGreaterEqual(distance(z),cut["radius"])
                        if not cut["attained"]:
                            self.assertGreater(distance(z),cut["radius"])
