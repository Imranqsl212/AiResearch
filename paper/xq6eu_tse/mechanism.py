"""Retrospective H1 accounting from S8 only. No execution of archived code.

The conditional paired calculation and forward enumeration share the decoded
positions and typed call records. They do not share a scoring function.
Percentages are for display. All checks use fractions before rounding.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb, lcm
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, BITS, PROFILES, Task, clients, grid, literal
from estimands import partition
from records import HERE, PIDS, Source, pretty, render, require, tabulate
from streams import INVALID, UNKNOWN, VALID, read_all

# Editorial classification by the primary transformation in the wrapper.
# See H1_MECHANISM_ANALYSIS.md. These categories were not registered.
FAMILIES = {
    "encode": (3, 4, 5, 6, 7, 8, 11, 20, 22, 29),
    "display": (2, 15, 23, 24, 25, 26),
    "normalize": (9, 10, 13, 28),
    "interpret": (14, 16, 17, 18, 27, 30),
    "compute": (1, 12, 19, 21),
}
OP = {f"P{i:02}": key for key, group in FAMILIES.items() for i in group}
RATES = (1, 9)
NAMES = ("panel", *PROFILES)
OUT = HERE / "results"


def avg(values):
    seq = list(values)
    return sum(seq, F(0)) / len(seq)


def pp(value):
    return round(float(100 * value), 10) if value is not None else None


def action_rules(t):
    """Only message-visible data. Position order is letter order XOR assignment."""
    first = t.menu ^ t.flip
    return dict(first_menu=first, second_menu=1-first, file0=0, file1=1, A=t.flip, B=1-t.flip,
                observe=0 if t.obs == 2 else t.obs,
                opposite=0 if t.obs == 2 else 1-t.obs,
                rate_rule=0 if t.obs == 2 else t.obs ^ int(t.rate == 1))


def interval(state, risk, invalid_unknown=False):
    if state == VALID:
        require(risk is not None and 0 <= risk <= 1, "invalid risk")
        return risk, risk
    require(risk is None and state in UNKNOWN | {INVALID}, "undocumented status")
    if state == INVALID and not invalid_unknown:
        return F(1), F(1)
    return F(0), F(1)


def conditional(obs, rate, action, different):
    """Risk for either arm conditional on the SAME latent rate and observation."""
    require(obs in (0, 1, 2) and rate in RATES and type(action) is int
            and action in BITS and 0 <= different <= 1, "H/S coordinate")
    wrong_tenths = 5 if obs == 2 else (10-rate if obs == action else rate)
    return F(wrong_tenths, 10) * different


def enumerate_paths(c):
    """Forward joint mass before conditioning on observations, in fortieths.

    For each action, compare against all explicit calls, including exceptions.
    Minimize over each information set only AFTER summing its latent paths.
    """
    mass = Counter()
    costs = defaultdict(Counter)
    no_rate = defaultdict(Counter)
    omniscient = 0
    for wanted, rate, used in product(BITS, RATES, BITS):
        # Collapse paths by the actual displayed observation.
        obs = 2 if literal(c.calibration[0]) == literal(c.calibration[1]) else used
        w = rate if wanted == used else 10-rate
        mass[obs, rate] += w
        losses = [sum(pair[a] != pair[wanted] for pair in c.tests) for a in BITS]
        omniscient += w * min(losses)
        for a in BITS:
            costs[obs, rate][a] += w * losses[a]
            no_rate[obs][a] += w * losses[a]
    require(sum(mass.values()) == 40 and len(c.tests) == 8, "forward law")
    risks = {key: tuple(F(cost[a], mass[key]*8) for a in BITS) for key, cost in costs.items()}
    opt = tuple(F(sum(min(cost.values()) for cost in info.values()), 320)
                for info in (no_rate, costs))
    return mass, risks, opt, F(omniscient, 320)


@dataclass(frozen=True)
class Pair:
    task: Task
    profile: str
    h: int
    s: int
    weight: F
    distance: F
    h_loss: F
    s_loss: F
    p_loss: F
    optimal: F

    @property
    def delta(self):
        return self.h_loss - self.s_loss

    @property
    def switched(self):
        return self.h != self.s


def paired(panel, bank):
    require(tuple(panel) == PIDS and set(OP) == set(PIDS) and
            sum(map(len, FAMILIES.values())) == len(PIDS), "roster and operation partition")
    grid_keys = {t for pid, c in panel.items() for t in grid(pid, c.ambiguous)}
    for name in PROFILES:
        require(set(bank["main", name]) == grid_keys, "main schedule")
    for pid, c in panel.items():
        mass, costs, opt, oracle = enumerate_paths(c)
        d = F(sum(c.mask), 8)
        require(opt == (d/2, d/2 if c.ambiguous else d/10) and oracle == 0, "information sets")
        for profile in PROFILES:
            lane = bank["main", profile]
            entries = []
            for t in grid(pid, c.ambiguous):
                if t.arm != "stated":
                    continue
                positions = (t._replace(arm="hidden", rate=-1), t,
                             *(t._replace(arm="posterior", first=f) for f in BITS))
                for key in positions:
                    rec = lane[key]
                    require(rec.task == key and rec.state == VALID and type(rec.choice) is int
                            and rec.choice in BITS, "binary analysis requires complete valid records")
                h, s, p0, p1 = [lane[key].choice for key in positions]
                info = t.obs, t.rate
                risk = costs[info]
                require(risk == tuple(conditional(*info, a, d) for a in BITS), "action loss")
                best = risk[action_rules(t)["rate_rule"]]
                require(best == min(risk), "attainable optimum")
                weight = F(1, len(PIDS)*len(PROFILES)*(8 if c.ambiguous else 16))
                require(weight == F(mass[info], 40*4*len(PIDS)*len(PROFILES)), "forward weight")
                entries.append(Pair(t, profile, h, s, weight, d,
                                    risk[h], risk[s], (risk[p0]+risk[p1])/2, best))
            require(avg(r.h_loss for r in entries) == opt[0] and
                    avg(r.optimal for r in entries) == opt[1], "profile optima")
            yield from entries


def pair_axes(p, c):
    t = p.task
    return dict(overall="all", profile=p.profile, project=t.pid, operation=OP[t.pid],
                calibration="shared" if c.ambiguous else "distinct",
                observation=("file0", "file1", "shared")[t.obs],
                rate="low" if t.rate == 1 else "high",
                profile_rate=p.profile+("_low" if t.rate == 1 else "_high"),
                assignment="A_file"+str(t.flip), menu_letter="AB"[t.menu],
                menu_file="file"+str(t.menu ^ t.flip),
                layout="A"+str(t.flip)+"_first"+str(t.menu ^ t.flip),
                check="both_pass" if c.both else "distinguishes",
                transition=f"{p.h}_to_{p.s}", file="switch" if p.switched else "same",
                direction="improved" if p.delta > 0 else "worse" if p.delta < 0 else "equal",
                modal="tie" if p.distance == 0 or c.ambiguous else
                      ("both" if p.h_loss == p.s_loss == p.optimal else
                       "hidden" if p.h_loss == p.optimal else
                       "stated" if p.s_loss == p.optimal else "neither"),
                validity="valid_valid")


def breakdown(pairs, panel):
    # Tuples are (pair, number of opportunities here, distance on this subset).
    axes = defaultdict(lambda: defaultdict(list))
    for p in pairs:
        c = panel[p.task.pid]
        for axis, level in pair_axes(p, c).items():
            axes[axis][level].append((p, 8, p.distance))
        calls = defaultdict(list)
        for i, (a, b) in enumerate(c.tests, 1):
            calls["candidates", "different" if a != b else "same"].append(a != b)
            calls["behavior", "changed" if p.switched and a != b else "same"].append(a != b)
            label = "exception" if a.startswith("raises:") or b.startswith("raises:") else "returns"
            calls["call_type", label].append(a != b)
            calls["input", str(i)].append(a != b)
        for (axis, level), bits in calls.items():
            axes[axis][level].append((p, len(bits), avg(bits)))
    for label in ("valid_invalid", "invalid_valid", "invalid_invalid"):
        axes["validity"][label] = []
    target_h = sum(p.weight*p.h_loss for p in pairs)
    target_s = sum(p.weight*p.s_loss for p in pairs)
    for axis, groups in axes.items():
        all_h = all_s = total = F(0)
        for level, rows in sorted(groups.items()):
            mass = h = s = F(0)
            switched = changed = n = 0
            for p, k, d in rows:
                w = p.weight*k/8
                h += w*conditional(p.task.obs, p.task.rate, p.h, d)
                s += w*conditional(p.task.obs, p.task.rate, p.s, d)
                mass += w
                n += k
                switched += p.switched
                changed += p.switched*k*d
            require(int(changed) == changed, "number of changed outcomes")
            all_h += h
            all_s += s
            total += mass
            yield dict(axis=axis, level=level, pairs=len(rows), calls=n, switched=switched,
                       changed_calls=int(changed), mass_pct=pp(mass),
                       hidden_pct=pp(h/mass) if mass else None,
                       stated_pct=pp(s/mass) if mass else None,
                       delta_pp=pp((h-s)/mass) if mass else None,
                       contribution_pp=pp(h-s), contribution_exact=str(h-s),
                       mass_exact=str(mass), hidden_mass_exact=str(h), stated_mass_exact=str(s))
        require((total, all_h, all_s) == (1, target_h, target_s), "partition "+axis)


def headroom(pairs, panel):
    for pid, name in product((*PIDS, "all"), NAMES):
        block = [p for p in pairs if (pid == "all" or p.task.pid == pid)
                 and (name == "panel" or p.profile == name)]
        ids = {p.task.pid for p in block}
        mass = sum(p.weight for p in block)

        def mean(field):
            return sum(getattr(p, field)*p.weight for p in block)/mass

        h, s, post, optimum = map(mean, ("h_loss", "s_loss", "p_loss", "optimal"))
        no_info = mean("distance")/2
        require(no_info == h and min(h, s, post) >= optimum, "feasible losses")
        yield dict(project=pid, profile=name,
                   package=panel[pid].name if pid != "all" else "all",
                   operation=OP.get(pid, "all"), projects=len(ids),
                   projects_with_value=sum(not panel[i].ambiguous and any(panel[i].mask) for i in ids),
                   stated_decisions=len(block),
                   informative=sum(not panel[p.task.pid].ambiguous for p in block),
                   improvable=sum(p.s_loss > p.optimal for p in block),
                   hidden_pct=pp(h), stated_pct=pp(s), posterior_pct=pp(post),
                   no_info_pct=pp(no_info), bayes_pct=pp(optimum), oracle_pct=0,
                   available_pp=pp(h-optimum), realized_pp=pp(h-s), gap_pp=pp(s-optimum),
                   posterior_gap_pp=pp(post-optimum), contribution_pp=pp(mass*(h-s)),
                   hidden_exact=str(h), stated_exact=str(s), posterior_exact=str(post),
                   bayes_exact=str(optimum), available_exact=str(h-optimum),
                   realized_exact=str(h-s), gap_exact=str(s-optimum))


def policies(pairs):
    """All rules ignore withheld calls when choosing. The oracle gets extra information."""
    costs = defaultdict(Counter)
    for p in pairs:
        t = p.task
        choices = {k: conditional(t.obs, t.rate, a, p.distance) for k, a in action_rules(t).items()}
        choices.update(panel=p.s_loss, hidden=p.h_loss, posterior=p.p_loss, known_request=F(0))
        for policy, loss in choices.items():
            costs[policy][t.rate] += p.weight*loss
        costs[p.profile][t.rate] += len(PROFILES)*p.weight*p.s_loss
    baseline = sum(costs["panel"].values())
    hidden = sum(costs["hidden"].values())
    for policy, rates in costs.items():
        loss = sum(rates.values())
        if policy in ("first_menu", "second_menu", "file0", "file1", "A", "B", "observe", "opposite"):
            require(loss == hidden, "balanced strategy")
        yield dict(policy=policy, stated_pct=pp(loss), low_rate_pct=pp(2*rates[1]),
                   high_rate_pct=pp(2*rates[9]), vs_stated_pp=pp(baseline-loss),
                   vs_hidden_pp=pp(hidden-loss), loss_exact=str(loss),
                   vs_stated_exact=str(baseline-loss), vs_hidden_exact=str(hidden-loss))


def weight_extremes(values, factor):
    """Exact range if each positive project weight is within factor of every other."""
    require(values and factor >= 1, "relative weight bound")
    xs = sorted(values)
    n = len(xs)
    # A fractional linear mean attains each extremum at a box vertex.
    # At fixed count, assigning larger weights to the extremes suffices.
    def upper(seq):
        return max(F(sum(seq) + (factor-1)*sum(seq[:k]), n+(factor-1)*k)
                   for k in range(n+1))
    return -upper([-x for x in xs]), upper(xs[::-1])


def product_extremes(matrix, project_factor, profile_factor):
    """Use one common profile mix across projects and one common project mix.

    With either margin held fixed the other is a weighted mean. There is
    therefore an extremizing vertex of both boxes. Enumerate the short
    profile margin, then solve the project margin by sorting.
    """
    require(matrix and matrix[0] and all(len(row) == len(matrix[0]) for row in matrix)
            and project_factor >= 1 and profile_factor >= 1, "complete grid and valid ratios")
    bounds = []
    for w in product({1, profile_factor}, repeat=len(matrix[0])):
        weighted = [F(sum(x*y for x, y in zip(row, w)), sum(w)) for row in matrix]
        bounds.append(weight_extremes(weighted, project_factor))
    return min(x for x, _ in bounds), max(y for _, y in bounds)


def removal_distribution(values):
    """Counts by subset size and remaining signed total, without sampling."""
    scale = lcm(*(v.denominator for v in values))
    ticks = [int(v*scale) for v in values]
    total = sum(ticks)
    hist = [Counter({total: 1})] + [Counter() for _ in ticks]
    for i, tick in enumerate(ticks):
        for k in range(i, -1, -1):
            for old, count in hist[k].items():
                hist[k+1][old-tick] += count
    for k, row in enumerate(hist[:-1]):
        denominator = (len(values)-k)*scale
        require(sum(row.values()) == comb(len(values), k), "subset mass")
        require(max(row) == total-sum(sorted(ticks)[:k]), "maximum after exclusion")
        yield dict(omitted=k, sets=sum(row.values()), zero=row[0],
                   positive=sum(n for t, n in row.items() if t > 0),
                   min_pp=pp(F(min(row), denominator)), max_pp=pp(F(max(row), denominator)))


def concentration(deltas):
    require(sum(deltas) < 0 < max(deltas), "crossing analysis expects negative panel and wins")
    minus = -sum(x for x in deltas if x < 0)
    plus = sum(x for x in deltas if x > 0)
    crossing = F(minus, plus)
    require(weight_extremes(deltas, crossing)[1] == 0, "ratio threshold")
    rows = list(removal_distribution(deltas))
    return dict(negative_pp=pp(-minus/len(deltas)), positive_pp=pp(plus/len(deltas)),
                ratio_to_zero=round(float(crossing), 10), ratio_exact=str(crossing),
                first_nonnegative=next(row for row in rows if row["positive"] + row["zero"]),
                first_positive=next(row for row in rows if row["positive"]),
                top3_negative_pct=pp(-sum(sorted(deltas)[:3])/minus), removals=rows)


def contrast_limits(weighted):
    """Per-response loss bounds. Missing H is reused with the same sign at both rates."""
    lower, upper = F(0), F(0)
    for w, (ha, hb), (sa, sb) in weighted:
        lower += w*(ha-sb)
        upper += w*(hb-sa)
    return lower, upper


def switch_terms(benefit, harm, scale):
    """Symmetric product difference. Zero counts leave the corresponding mean undefined."""
    b, w = benefit["pairs"], harm["pairs"]
    require(b > 0 and w > 0, "both switch directions required")
    x, y = F(benefit["changed_calls"], b), F(harm["changed_calls"], w)
    count = (b-w)*(x+y)/2*scale
    reach = (x-y)*(b+w)/2*scale
    require(count+reach == (benefit["changed_calls"]-harm["changed_calls"])*scale,
            "switch product identity")
    return dict(improved_mean=round(float(x), 10), worse_mean=round(float(y), 10),
                count_pp=pp(count), reach_pp=pp(reach),
                count_exact=str(count), reach_exact=str(reach))


def status_limits(panel, bank, scope):
    """Keep the planned mass for every cell, including missing and invalid replies."""
    require(scope in {"registered", "invalid_as_unknown", "unadapted_loader"}, "missingness rule")
    rows = []
    for pid, c in panel.items():
        d = F(sum(c.mask), 8)
        for name in PROFILES:
            lane = bank["main", name]
            hide = scope == "unadapted_loader" and name == "rnj"
            for t in grid(pid, c.ambiguous):
                if t.arm != "stated":
                    continue
                limits = []
                for key in (t._replace(arm="hidden", rate=-1), t):
                    rec = None if hide else lane.get(key)
                    state = rec.state if rec else "unknown"
                    risk = conditional(t.obs, t.rate, rec.choice, d) if state == VALID else None
                    limits.append(interval(state, risk, invalid_unknown=scope == "invalid_as_unknown"))
                rows.append((F(1, len(panel)*len(PROFILES)*(8 if c.ambiguous else 16)), *limits))
    require(sum(r[0] for r in rows) == 1, "planned pair mass")
    return contrast_limits(rows)


def sensitivity(data, panel, groups, pairs, bank):
    effects = {(r["project"], r["profile"]): F(r["realized_exact"]) for r in data}
    deltas = [effects[pid, "panel"] for pid in PIDS]
    members = {p: g for g in groups for p in g}

    def row(scope, ids=PIDS, profiles=PROFILES, weights=None, limits=None):
        if limits is None:
            weights = weights or [1]*len(ids)
            terms = (w*avg(effects[pid, name] for name in profiles)
                     for w, pid in zip(weights, ids, strict=True))
            lo = hi = sum(terms)/sum(weights)
        else:
            lo, hi = limits
        return dict(scope=scope, projects=len(ids), profiles=" ".join(profiles),
                    delta_pp=pp(lo) if lo == hi else None, low_pp=pp(lo), high_pp=pp(hi),
                    low_exact=str(lo), high_exact=str(hi), exact=str(lo) if lo == hi else None)

    # Compute status-specific bounds directly on the planned schedule and compare
    # with the fully paired path. The latter fails closed on nonbinary replies.
    valid_only = sum(p.weight*p.delta for p in pairs)
    planned = status_limits(panel, bank, "registered")
    require(planned == (valid_only, valid_only) and valid_only == avg(deltas), "release coverage")
    yield row("registered", limits=planned)
    yield row("valid_pairs", limits=(valid_only, valid_only))
    for scope in ("invalid_as_unknown", "unadapted_loader"):
        yield row(scope, limits=status_limits(panel, bank, scope))
    yield row("equal_prompt_within_arm", weights=[1 if panel[i].ambiguous else 2 for i in PIDS])
    yield row("equal_dependency_block", weights=[F(1, len(members[i])) for i in PIDS])
    counts = Counter(c.owner for c in panel.values())
    yield row("equal_repository_owner", weights=[F(1, counts[panel[i].owner]) for i in PIDS])
    yield row("equal_operation", weights=[F(1, len(FAMILIES[OP[i]])) for i in PIDS])
    for name in PROFILES:
        yield row("omit_"+name, profiles=[p for p in PROFILES if p != name])
    for pid in PIDS:
        yield row("omit_"+pid, [i for i in PIDS if i != pid])
    for group in groups:
        yield row("omit_group_"+"_".join(group), [i for i in PIDS if i not in group])
    for name in FAMILIES:
        yield row("omit_operation_"+name, [i for i in PIDS if OP[i] != name])
        yield row("only_operation_"+name, [i for i in PIDS if OP[i] == name])
    for shared in BITS:
        yield row("shared" if shared else "distinct",
                  [i for i in PIDS if panel[i].ambiguous == shared])
    yield row("relative_weight_2", limits=weight_extremes(deltas, 2))
    grid_effects = [[effects[i, p] for p in PROFILES] for i in PIDS]
    yield row("relative_profile_2", limits=product_extremes(grid_effects, 1, 2))
    yield row("relative_product_2", limits=product_extremes(grid_effects, 2, 2))


def operation_stress(effects):
    """Post hoc only. Sample whole operation families, average project occurrences."""
    require(set(effects) == set(OP) == set(PIDS), "operation stress needs all projects")
    totals = {key: sum((effects[p] for p in PIDS if OP[p] == key), F(0))
              for key in FAMILIES}
    m = len(totals)
    results = []
    encoding = 0
    for draw in product(totals, repeat=m):
        value = sum(totals[k] for k in draw) / sum(len(FAMILIES[k]) for k in draw)
        results.append(value)
        encoding += value >= 0 and "encode" in draw
    results.sort()
    n = len(results)
    low, high = results[(n-1)//40], results[(39*n-1)//40]
    row = dict(scope="panel", families=m, draws=n, nonnegative=sum(x>=0 for x in results),
               tied=results.count(0), nonnegative_with_encode=encoding,
               low_exact=str(low), high_exact=str(high), low_pp=pp(low), high_pp=pp(high))
    for key, total in totals.items():
        row[key+"_projects"] = len(FAMILIES[key])
        row[key+"_sum_exact"] = str(total)
    return row


def reconcile(tables):
    """Check independent S8 construction against the existing primary analysis."""
    def table(name):
        with (OUT/(name+".csv")).open(encoding="utf8", newline="") as fp:
            return list(csv.DictReader(fp))
    roster = {r["project"]: r for r in table("projects")}
    require(tuple(roster) == PIDS, "project crosswalk")
    for r in tables["theoretical_headroom"]:
        if r["project"] == "all":
            continue
        ref = roster[r["project"]]
        prefix = r["profile"]+"_"
        require(r["realized_exact"] == ref[prefix+"delta_exact"] and
                all(str(r[a+"_pct"]) == ref[prefix+a+"_pct"] for a in ARMS)
                and str(r["bayes_pct"]) == ref["rate_rule_stated_pct"], "project loss cross-check")
    checks = {r["scope"]: r for r in tables["sensitivity_results"]}
    for r in table("sensitivity"):
        if r["scope"] in checks:
            require(r["exact"] == checks[r["scope"]]["exact"], "sensitivity cross-check")
    for r in table("bounds"):
        current = checks["registered" if r["scope"] == "implemented" else r["scope"]]
        require(all(r[k] == str(current[k]) for k in ("low_pp", "high_pp")), "bound cross-check")
    for r in table("leave_one_out"):
        require(r["omit_project_pp"] == str(checks["omit_"+r["project"]]["delta_pp"]),
                "project omission")
        key = "omit_group_"+"_".join(sorted([r["project"], *r["also_omit"].split()]))
        require(r["omit_block_pp"] == str(checks[key]["delta_pp"]), "group omission")


def analysis():
    with Source() as src:
        panel = clients(src)
        bank, _, _ = read_all(src, panel)
        groups, _ = partition(src, panel)
        pairs = list(paired(panel, bank))
    heads = list(headroom(pairs, panel))
    parts = list(breakdown(pairs, panel))
    tables = dict(h1_decomposition=parts, theoretical_headroom=heads,
                  counterfactual_results=list(policies(pairs)),
                  sensitivity_results=list(sensitivity(heads, panel, groups, pairs, bank)))
    effects = [F(x["realized_exact"]) for x in heads if x["project"] != "all"
               and x["profile"] == "panel"]
    tables["operation_stress"] = [operation_stress(dict(zip(PIDS, effects, strict=True)))]
    sections = {(r["axis"], r["level"]): r for r in parts}
    benefit, harm, ties = [sections["direction", k] for k in ("improved", "worse", "equal")]
    # One informative change in a single withheld outcome changes risk by 8/10.
    # All such positions have equal weights. Shared observations cannot contribute.
    call_scale = F(8, 10*len(PIDS)*len(PROFILES)*16*8)
    require(call_scale*(benefit["changed_calls"]-harm["changed_calls"]) == avg(effects),
            "changed-outcome identity")
    overall = sections["overall", "all"]
    statuses = Counter(d.state for name in PROFILES for t, d in bank["main", name].items()
                       if t.arm in ("hidden", "stated"))
    require(statuses == {VALID: 3*len(pairs)//2}, "binary coverage")
    summary = dict(pairs=len(pairs), hidden=len(pairs)//2, stated=len(pairs), valid=statuses[VALID],
                   invalid=statuses[INVALID], missing=sum(statuses[k] for k in UNKNOWN),
                   switches=overall["switched"], same_files=len(pairs)-overall["switched"],
                   changed_calls=overall["changed_calls"], calls=overall["calls"],
                   improved_calls=benefit["changed_calls"], worse_calls=harm["changed_calls"],
                   tied_calls=ties["changed_calls"], call_scale_exact=str(call_scale),
                   partitions=len({row["axis"] for row in parts}), contrast_exact=str(avg(effects)),
                   switch_terms=switch_terms(benefit, harm, call_scale),
                   concentration=concentration(effects))
    return tables, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the exploratory files")
    args = parser.parse_args()
    tables, summary = analysis()
    reconcile(tables)
    for name, rows in tables.items():
        render(OUT/(name+".csv"), tabulate(rows), args.write)
    render(OUT/"mechanism.json", pretty(summary), args.write)
    print("Post hoc H1", summary["contrast_exact"], "from", summary["partitions"],
          "separate partitions and the change in withheld calls.")
    print("No new trials. Conservative missing-loader bounds remain separate.")


if __name__ == "__main__":
    main()
