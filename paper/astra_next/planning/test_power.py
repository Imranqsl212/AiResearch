"""Synthetic-only tests. The transfer aggregate is arithmetic on fabricated labels."""
from copy import deepcopy
from decimal import Decimal as D, localcontext
from hashlib import sha256
from itertools import product
import json
from math import comb, sqrt
from pathlib import Path
import random
from statistics import covariance, fmean, variance
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ..transfer.score import aggregate, delta, score
from ..transfer.plan import ARMS, MODES
from . import pilot, power, tables


def synthetic_summary(constant=False):
    """Use the existing guarded aggregate API without reading model assignments."""
    rng = random.Random(1173)
    parts = {}
    rows = {"masked": [], "raw": []}
    for uid in pilot.IDS:
        keep = rng.uniform(.15, .85)
        parts[uid] = {}
        for view, counts in (("masked", (None,)), ("raw", (1, 4, 5, 6, 9))):
            block = []
            for s, p in product((0, 1), repeat=2):
                u = rng.random()
                for n in counts:
                    q = .5 if n is None else n/10
                    w = q if s == p else 1-q
                    label = s if constant or u < keep + .6*(w-.5) else 1-s
                    valid = constant or rng.random() > .08
                    if not constant and (not valid or rng.random() < .1):
                        label = None
                    block.append(dict(start=s, producer=p, n=n, view=view, valid=valid,
                                      joint=label, kind="keep" if label == s else "change"))
            rows[view].extend(block)
            parts[uid][view] = aggregate(block)
    points = {k: delta(v["raw"], v["masked"]) for k, v in parts.items()}
    by_owner = {name: fmean(fmean(points[k][name] for k in org) for org in pilot.ORGS)
                for name in ("preservation", "repair", "success")}
    pooled = {k: aggregate(v) for k, v in rows.items()}
    edit = dict(by_project=parts, guarded=pooled, raw_minus_masked=delta(pooled["raw"], pooled["masked"]),
                sensitivity=dict(per_project=points, equal_organization=by_owner))
    usage = {k: dict(rows=720, seconds=10800., generated_tokens=144000) for k in ("pair", "one", "edit")}
    profile = dict(usage=usage, interfaces=dict(edit=edit))
    return dict(blocks=20, by_profile=dict(t=profile, g=deepcopy(profile)))


class PilotInput(unittest.TestCase):
    def test_feasible_mass_lattice(self):
        from ..planning_audit.verify import attainable_raw
        states = attainable_raw()
        self.assertEqual(len(states), 6989)
        self.assertEqual(sum(1 << (128*k+r) for k,r in states),pilot.RAW_SUPPORT)
        impossible = dict(rows=20,working_mass=100,faulty_mass=100,kept_mass=100,repaired_mass=1,
                          preservation=1.,repair=.01,success=.505)
        with self.assertRaisesRegex(ValueError,"unattainable project"):
            pilot._pair(impossible,20,False)

    def test_transfer_score_contract(self):
        # Exercise the complete scorer on invented labels only. No grade bank,
        # assignment manifest, run log or submitted program is used.
        rng = random.Random(663)
        rows = []
        for uid, s, p, mode, (view, n, confirmation) in product(
                pilot.IDS, (0, 1), (0, 1), MODES, ARMS):
            y = rng.choice((s, 1-s, None))
            rows.append(dict(trial_id=str(len(rows)), uid=uid, start=s, producer=p, mode=mode,
                             view=view, n=n, confirmation=confirmation, valid=True, kind="change",
                             primary=y, independent=y, complete=y, joint=y))
        data = synthetic_summary()
        data["by_profile"]["t"].update(score(rows))
        pairs, levels, usage = pilot.extract(data)
        self.assertEqual(set(pairs), set(pilot.IDS))
        self.assertEqual(len(set(pairs.values())), 10)

    def test_summary_and_covariance(self):
        data = synthetic_summary()
        points, levels, _ = pilot.extract(data)
        atoms, summary = pilot.describe(points)
        self.assertAlmostEqual(sum(p for p, _, _ in atoms), 1)
        self.assertTrue(all(abs(sum(a[0]*a[j] for a in atoms)) < 1e-10 for j in (1, 2)))
        self.assertEqual(summary["organizations"], 9)
        self.assertEqual(len(summary["omit_one_organization"]), 9)
        # Enumerate the two possible draws from Pallets and average the ordinary
        # sample covariances. This independently checks the between-owner correction.
        marginals = []
        for key in ("U02", "U06"):
            x, y = zip(*(points[k] for k in pilot.IDS if k != key), strict=True)
            marginals.append((variance(x), variance(y), covariance(x, y)))
        expected = list(map(fmean, zip(*marginals, strict=True)))
        stats = summary["one_per_organization"]
        a, b = stats["sd"]
        self.assertAlmostEqual(a*a, expected[0])
        self.assertAlmostEqual(b*b, expected[1])
        self.assertAlmostEqual(a*b*stats["correlation"], expected[2])
        self.assertGreaterEqual(min(summary["stress_sd"]), .25)
        self.assertNotEqual(levels["masked"], levels["raw"])

    def test_constant_and_extreme(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"summary.json"
            path.write_text(json.dumps(synthetic_summary(True)))
            atoms, info = pilot.read_pilot(path)
        self.assertIsNone(info["one_per_organization"]["correlation"])
        self.assertEqual(info["stress_sd"], [.25, .25])
        self.assertTrue(any("constant" in s for s in info["warnings"]))
        sims = power.report((atoms, info), runs=10, sizes=(24,))["simulations"]
        self.assertIn("unavailable", sims["pilot_centered"])
        self.assertIn("sizes", sims["pilot_stress"])
        extreme = {k: (1., -1.) if i % 2 else (-1., 1.) for i, k in enumerate(pilot.IDS)}
        self.assertTrue(power.validate(pilot.residuals(extreme)))

    def test_reject_partial_or_incoherent(self):
        invalid = [
            lambda d: d.update(blocks=19),
            lambda d: d["by_profile"].pop("g"),
            lambda d: d["by_profile"]["g"]["usage"]["edit"].update(rows=719),
            lambda d: d["by_profile"]["t"]["interfaces"]["edit"]["by_project"].pop("U01"),
            lambda d: d["by_profile"]["t"]["interfaces"]["edit"]["by_project"]["U01"]["masked"].update(rows=20),
            lambda d: d["by_profile"]["t"]["interfaces"]["edit"]["by_project"]["U01"]["masked"].update(kept_mass=13),
            lambda d: d["by_profile"]["t"]["interfaces"]["edit"]["guarded"]["raw"].update(repair=1.2),
            lambda d: d["by_profile"]["t"]["interfaces"]["edit"]["sensitivity"]["per_project"]["U01"].update(repair=2),
            lambda d: d["by_profile"]["t"]["usage"]["edit"].update(seconds=float("nan")),
        ]
        with TemporaryDirectory() as folder:
            path = Path(folder)/"test.json"
            for change in invalid:
                data = synthetic_summary()
                change(data)
                path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "complete transfer"):
                    pilot.read_pilot(path)
            path.write_text('{"blocks":19,"blocks":20}')
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                pilot.read_pilot(path)

    def test_full_report(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"synthetic.json"
            path.write_text(json.dumps(synthetic_summary()))
            inp = pilot.read_pilot(path)
            self.assertEqual(inp[1]["sha256"], sha256(path.read_bytes()).hexdigest())
        summary = power.rounded(power.report(inp, runs=100, sizes=(24, 48)))
        costs = summary["resources"]["grids"]["1x1"]["48"]
        self.assertEqual(costs["pilot_projected_hours"], 4.8)
        self.assertEqual(costs["pilot_projected_tokens"], 230400)
        self.assertIn("sizes", summary["simulations"]["pilot_centered"])
        self.assertIn("Centered pilot", tables.markdown(summary, "test"))
        self.assertEqual(summary, json.loads(json.dumps(summary, allow_nan=False)))

    def test_cli_and_fixed_assumptions(self):
        with TemporaryDirectory() as folder:
            path, out, md = (Path(folder)/f for f in ("fake.json", "out.json", "out.md"))
            path.write_text(json.dumps(synthetic_summary()))
            args = ["planning.power", "--pilot", str(path), "--json", str(out), "--markdown", str(md)]
            run = power.report
            small = dict(runs=24, sizes=(24, 48))
            with patch("sys.argv", args), patch.object(power, "report", lambda inp: run(inp, **small)):
                power.main()
                with patch("sys.stderr"), self.assertRaises(SystemExit):
                    power.main()
            self.assertIn(sha256(out.read_bytes()).hexdigest(), md.read_text())
            calibrated = json.loads(out.read_bytes())
            synthetic = power.rounded(run(**small))
            self.assertEqual(calibrated["cases"], synthetic["cases"])
            for name, rec in synthetic["simulations"].items():
                self.assertEqual(calibrated["simulations"][name], rec)


class StudyDesign(unittest.TestCase):
    def test_switch_trajectories(self):
        # Distinct raw rate changes can share the same four masked decisions.
        for nested in (True, False):
            atoms = power.history_law(nested)
            stats = pilot.moments(atoms)
            self.assertFalse(power.validate(atoms))
            self.assertAlmostEqual(stats["sd"][0]**2, .046875 if nested else .035225)
            self.assertAlmostEqual(stats["sd"][0], stats["sd"][1])
            for x, y in ((.5, -.5), (.25, -.25), (0., 0.)):
                self.assertTrue(any((u, v) == (x, y) for p, u, v in atoms))
        # Recompute the exact nested distribution through the frozen scorer.
        outcomes = {(0., 0.): .5}
        for direction, first, last in product((0, 1), repeat=3):
            raw, masked = [], []
            for s, p in product((0, 1), repeat=2):
                row = dict(start=s, producer=p, valid=True, kind="change")
                masked.append(dict(row, joint=s ^ direction, n=None, view="masked"))
                flip = (first, last)[s] if s == p else 0
                for n in (1, 4, 5, 6, 9):
                    raw.append(dict(row, joint=s ^ direction ^ flip, n=n, view="raw"))
            d = delta(aggregate(raw), aggregate(masked))
            xy = (d["preservation"], d["repair"])
            outcomes[xy] = outcomes.get(xy, 0) + 1/16
        self.assertEqual(outcomes, {(x, y): p for p, x, y in power.history_law(True)})

    def test_feasibility(self):
        # All vertices obtained by assigning a single action to each weight
        # and a single action to all four masked rows.
        for actions in product("krn", repeat=5):
            p = .4*sum(w for w, a in zip(power.RATE, actions) if a == "k")
            r = .4*sum(1-w for w, a in zip(power.RATE, actions) if a == "r")
            for m in "krn":
                self.assertTrue(power.feasible(p-(m == "k"), r-(m == "r")))
        for p, r in ((1.1, 0), (-1.1, .2), (-.6, -.6), (.9, .5), (.75, .75)):
            self.assertFalse(power.feasible(p, r))

    def test_dependence_and_budget(self):
        base = power.signs(.15, .22, -.65)
        for shared in (0., .25, .5, .8, 1.):
            joint = power.paired_mean(base, shared)
            self.assertFalse(power.validate(joint))
            stats = pilot.moments(joint)
            for a, b in zip(stats["sd"], (.15, .22), strict=True):
                self.assertAlmostEqual(a, b*sqrt((1+shared)/2))
            self.assertAlmostEqual(stats["correlation"], -.65)
        for projects, histories in ((1, 1), (1, 2), (2, 1)):
            n = 48//(projects*histories)
            rec = power.budget(n, projects, histories, None)
            self.assertEqual(rec["organizations"], n)
            self.assertEqual(rec["lineages"], 48//histories)
            self.assertEqual(rec["edit_calls"], 48*(20+4))
            self.assertEqual(rec["max_generated_tokens"], 48*24*1152)
            self.assertEqual(rec["full_two_profile_max_generated"], 48*2*(72*1152+144*32))

    def test_quantile_and_mc(self):
        for n, expected in ((2, 12.706205), (15, 2.144787), (30, 2.045230), (60, 2.000995)):
            self.assertAlmostEqual(power.critical(n), expected, places=5)
        self.assertAlmostEqual(power.mc(10000, 20000)["mcse"], .5/sqrt(20000))
        self.assertGreater(power.mc(0, 20000)["wilson95"][1], 0.)
        self.assertLess(power.mc(20000, 20000)["wilson95"][0], 1.)

    def test_archived_inputs_against_student_probability(self):
        # Independent of the cosine recurrence and libm. Put z=t/sqrt(df+t²)
        # and integrate the binomial series for (1-z²)**((df-2)/2) from 0 to z.
        self.assertEqual(tuple(power.DESIGN_CRITICAL),power.SIZES)
        with localcontext() as context:
            context.prec = 60
            pi = D("3.14159265358979323846264338327950288419716939937510582097494")
            for n in power.SIZES:
                df = n-1
                t = D.from_float(power.critical(n))
                z = t/(D(df)+t*t).sqrt()
                # For odd df, start with the Cauchy normalizer and step by two.
                self.assertEqual(df%2,1)
                scale = 1/pi
                for d in range(1,df,2):
                    scale *= D(d+1)/d
                term = total = z
                for j in range(1,110):
                    term *= (D(j)-D(df)/2)*z*z/j
                    total += term/(2*j+1)
                self.assertLess(abs(term),D("1e-50"))
                self.assertLess(abs(D(".5")+scale*total-D(".975")),D("2e-13"),n)

    def test_corrupt_critical_input(self):
        power.critical.cache_clear()
        with patch.dict(power.DESIGN_CRITICAL,{120:1.98}):
            with self.assertRaisesRegex(ValueError,"critical value"):
                power.critical(120)
        self.assertEqual(power.critical(120),1.980099876456832)

    def test_component_against_exact_binomial(self):
        n, runs = 24, 5000
        exact = 0.
        for k in range(1, n):
            mean = (2*k-n)/n
            if mean > power.critical(n)*sqrt((1-mean**2)/(n-1)):
                exact += comb(n, k)/2**n
        data = power.simulate(power.signs(.15, .15, -.5), 201, runs, (n,))
        result = data[str(n)]["cases"]["null_preservation"]["preservation"]
        self.assertLess(abs(exact-result["rate"]), 5*sqrt(exact*(1-exact)/runs))

    def test_rare_loss_joint_error_by_exact_enumeration(self):
        # Under the preservation null, the two rare losses are mutually
        # exclusive. Their counts are multinomial with probabilities .1/.1/.8.
        n = 288

        def passing_counts(gap, guard):
            result = []
            for k in range(1, n):
                se = .5*sqrt(k*(n-k)/(n-1))/n
                if gap+.05-.5*k/n <= power.critical(n)*se:
                    continue
                if guard and (1+.5*(gap+.05))**(n-k) * (1+.5*(gap-.45))**k <= 40:
                    continue
                result.append(k)
            return result

        def exact(guard):
            return sum(comb(n, k)*comb(n-k, j)*8**(n-k-j)
                       for k in passing_counts(0., guard) for j in passing_counts(.05, guard)
                       if k+j <= n)/10**n

        self.assertAlmostEqual(exact(False), .04617586430630738)
        self.assertAlmostEqual(exact(True), .00018688024497956)
        atoms = next(law for label, law, *_ in power.designs(None) if label == "skew")
        cell = power.simulate(atoms, 731, 3000, (n,))[str(n)]["cases"]["null_preservation"]
        for key, guard in (("joint", False), ("joint_with_product_guard", True)):
            p = exact(guard)
            self.assertLess(abs(p-cell[key]["rate"]), 5*sqrt(p*(1-p)/3000)+1/3000)

    def test_product_guard_by_direct_multiplication(self):
        from math import prod
        from statistics import stdev
        for n in (96, 192, 288):
            for k in (n//2-8, n//2, n//2+8):
                x = [.15]*k + [-.15]*(n-k)
                y = list(reversed(x))
                totals = [sum(row) for row in zip(*(power._features(a, b) for a, b in zip(x, y)))]
                counts = {key: [0]*6 for key in power.CASES}
                power._record(totals, n, ([], []), counts)
                for label in power.CASES:
                    p, r, margin = power.CASES[label]
                    gaps = ([a+p for a in x], [b+r+margin for b in y])
                    t = all(fmean(z) > power.critical(n)*stdev(z)/sqrt(n) for z in gaps)
                    guard = all(prod(1+.5*item for item in z) > 40 for z in gaps)
                    self.assertEqual(counts[label][5], t and guard)

    def test_degeneracy_and_nesting(self):
        flat = power.simulate([(1., 0., 0.)], 1, 8, (48,))["48"]
        self.assertEqual(flat["cases"]["target"]["joint"]["count"], 0)
        self.assertEqual(flat["halfwidth"][0]["degenerate"], 8)
        self.assertIsNone(flat["halfwidth"][0]["mean_pp"])
        atoms = power.signs(.15, .15, -.5)
        samples = power.simulate(atoms, 19, 400, (48, 144))
        self.assertEqual(samples, power.simulate(atoms, 19, 400, (48, 144)))
        for result in samples.values():
            cases = result["cases"]
            for name, rec in cases.items():
                n = rec["joint"]["count"]
                self.assertLessEqual(n, min(rec["preservation"]["count"], rec["repair"]["count"]))
                self.assertLessEqual(rec["joint_lower_5pp"]["count"], rec["joint_point_5pp"]["count"])
                self.assertLessEqual(rec["joint_point_5pp"]["count"], n)
                self.assertLessEqual(rec["joint_with_product_guard"]["count"], n)
            for weaker in ("strict", "small", "repair_down", "adverse_shift"):
                self.assertLessEqual(cases[weaker]["joint"]["count"], cases["target"]["joint"]["count"])


if __name__ == "__main__":
    unittest.main()
