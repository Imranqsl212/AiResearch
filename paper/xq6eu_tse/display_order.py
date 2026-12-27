"""Retrospective probability-order policies, evaluated only by lookup.

The archived schedule offers both probability row orders for each stated-rate
decision. Each endpoint chooses one of the two saved positions or a uniform
mixture. No execution, fitting, or access to the true request at selection.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, BITS, PROFILES, REPEAT, Task, clients, grid, schedule, text_hash
from estimands import bootstrap, mean, partition, percent
from records import HERE, PIDS, Source, decode, render, require, tabulate
from streams import VALID, compare_ledgers, read_all

OUT = HERE / "results"
SCOPES = {"main": PIDS, "table": PIDS, "subset": REPEAT, "repeat": REPEAT}
POLICIES = (*ARMS, "file0", "file1", "letterA", "letterB", "menu", "reverse",
            "high", "low", "rule")
PAIR_TYPES = ("stable_modal", "stable_nonmodal", "first", "second",
              "tie_stable", "tie_first", "tie_second")
METRICS = ("wrong0", "wrong1", "loss", "pass", "false", "file_change", "call_change")
PROFILES_WITH_PANEL = (*PROFILES, "panel")


@dataclass(frozen=True)
class Pair:
    """One stated item and its two posterior presentations, indexed by first file."""
    task: Task
    p0: int  # request 0, in tenths
    hidden: int
    stated: int
    shown: tuple[int, int]

    @property
    def kind(self):
        a, b = self.shown
        if a != b:
            return ("tie_" if self.p0 == 5 else "") + ("first" if a == 0 else "second")
        if self.p0 == 5:
            return "tie_stable"
        return "stable_modal" if a == int(self.p0 < 5) else "stable_nonmodal"

    def selections(self):
        """Two equally weighted actions per policy, including deterministic duplicates.

        Select a presentation by its metadata alone. In a probability tie both
        sorts use the recorded pair. The explicit rule chooses file zero in ties.
        """
        a = self.task.flip
        first_menu = a ^ self.task.menu
        modal = int(self.p0 < 5)
        s = self.shown
        def fixed(k):
            return k, k
        return dict(hidden=fixed(self.hidden), stated=fixed(self.stated), posterior=s,
                    file0=fixed(s[0]), file1=fixed(s[1]),
                    letterA=fixed(s[a]), letterB=fixed(s[1-a]),
                    menu=fixed(s[first_menu]), reverse=fixed(s[1-first_menu]),
                    high=s if self.p0 == 5 else fixed(s[modal]),
                    low=s if self.p0 == 5 else fixed(s[1-modal]), rule=fixed(modal))


def row_probability(client, stated, before, after):
    """Derive order from message rows and check both against the law and setting."""
    left, right = before.splitlines(), after.splitlines()
    # Locate the pair from the end so that code strings cannot match the marker.
    i = len(left)-7
    require(i > 0 and len(left) == len(right) and
            left[i-1] == "Given the recorded result and r, the probabilities of the request are:"
            and left[:i] == right[:i] and left[i+2:] == right[i+2:]
            and left[i:i+2] == right[i:i+2][::-1]
            and stated.splitlines() == left[:i-1]+left[i+2:], "not a pure row reversal")
    amounts = []
    for j, opt in enumerate(client.spec["options"]):
        label = f"{client.spec['setting']}={opt!r}"
        value, sep, text = left[i+j].rpartition(": ")
        require(value == label and sep and text in ("1/10", "5/10", "9/10"),
                "row is not the specified option and probability")
        amounts.append(int(text[0]))
    require(len(amounts) == 2 and sum(amounts) == 10, "probability sum")
    return amounts[0]


def decode_choice(d, t, prompt):
    require(d.task == t and d.prompt == text_hash(prompt), "changed message identity")
    require(d.state == VALID and type(d.raw) is str, "unavailable or invalid saved reply")
    x = decode(d.raw)
    require(type(x) is str and x.strip() in ("A", "B"), "invalid letter")
    action = (x.strip() == "B") ^ t.flip
    require(type(d.choice) is int and action == d.choice, "physical setting mismatch")
    return action


def collect(panel, bank, mode):
    """Read all paired choices. Cross-check bijective reuse of each lane."""
    ids = SCOPES[mode]
    sequence = list(schedule(panel, mode))
    prompts = dict(sequence)
    require(len(sequence) == len(prompts), "duplicate prompt coordinate")
    seen = Counter()
    for t, message in prompts.items():
        if t.arm != "stated":
            continue
        h = t._replace(arm="hidden", rate=-1)
        a, b = (t._replace(arm="posterior", first=k) for k in BITS)
        p0 = row_probability(panel[t.pid], message, prompts[a], prompts[b])
        require(p0 == t.p0() == a.p0() == b.p0(), "printed probabilities vs request law")
        for profile in PROFILES:
            ledger = bank[mode, profile]
            positions = (h, t, a, b)
            require(all(key in ledger for key in positions), "missing matched position")
            choices = [decode_choice(ledger[key], key, prompts[key]) for key in positions]
            pair = Pair(t, p0, choices[0], choices[1], tuple(choices[2:]))
            for key in positions:
                seen[profile, key] += 1
            numbers = [ledger[key].index for key in positions]
            trace = dict(mode=mode, profile=profile, project=t.pid, flip=t.flip, menu=t.menu,
                         obs=t.obs, rate=t.rate, p0=p0, h=numbers[0], s=numbers[1],
                         p_first0=numbers[2], p_first1=numbers[3], choice_h=pair.hidden,
                         choice_s=pair.stated, choice_first0=pair.shown[0],
                         choice_first1=pair.shown[1], kind=pair.kind)
            yield profile, pair, trace
    require(set(k.pid for k in prompts) == set(ids), "project roster")
    expected = {(profile, t): 1+int(t.arm == "hidden")
                for profile in PROFILES for t in prompts if t.arm in ARMS}
    require(seen == expected, "position reuse")
    for profile in PROFILES:
        require(set(bank[mode, profile]) == set(prompts), "unexpected task in lane")


def score(c, pairs):
    """Direct evaluation of each chosen program against both explicit references."""
    n = len(pairs)
    wanted = {t for t in grid(c.pid,c.ambiguous) if t.arm == "stated"}
    require(n == len(wanted) and {p.task for p in pairs} == wanted,
            "unbalanced, missing or duplicate pair")
    require(len(c.tests) == 8, "withheld workload")
    totals = {policy: Counter() for policy in POLICIES}
    counts = Counter()
    k = sum(c.mask)
    for pair in pairs:
        require(pair.task.pid == c.pid and pair.p0 == pair.task.p0(), "pair context")
        counts[pair.kind] += 1
        switched = pair.shown[0] != pair.shown[1]
        counts["masked"] += int(switched and c.both and k > 0)
        for policy, choices in pair.selections().items():
            for action in choices:
                require(type(action) is int and action in BITS, "valid-only comparison")
                r = totals[policy]
                r["file_change"] += int(action != pair.stated)
                r["call_change"] += sum(x[action] != x[pair.stated] for x in c.tests)
                for truth, amount in enumerate((pair.p0, 10-pair.p0)):
                    wrong = action != truth
                    passed = c.checks[truth] == c.checks[action]
                    differences = sum(x[action] != x[truth] for x in c.tests)
                    r[f"wrong{truth}"] += amount*wrong
                    r["pass"] += amount*passed
                    r["false"] += amount*passed*int(differences > 0)
                    r["loss"] += amount*differences
    norms = dict(zip(METRICS, (20, 20, 160, 20, 20, 2, 16), strict=True))
    result = {label: {m: F(r[m], n*norms[m]) for m in METRICS} for label,r in totals.items()}
    for r in result.values():
        require(r["loss"] == (r["wrong0"] + r["wrong1"])*k/8
                and 0 <= r["false"] <= r["pass"] <= 1, "loss identity")
    for axis in [("high","low"),("file0","file1"),("menu","reverse"),("letterA","letterB")]:
        for m in METRICS:
            require(mean(result[a][m] for a in axis) == result["posterior"][m],
                    "balance "+m)
    require(result["low"]["loss"]-result["high"]["loss"] ==
            F(k*(counts["first"]-counts["second"]), 10*n), "direction count identity")
    counts["pairs"] = n
    counts["calls"] = 8*n
    for kind in ("first", "second", "tie_first", "tie_second"):
        counts[kind+"_calls"] = counts[kind]*k
    counts["masked_calls"] = counts["masked"]*k
    return result, counts


def summarize(data, projects, policy):
    def values(name, field):
        return [data[pid][name][field] for pid in projects]
    diffs = [s-v for s,v in zip(values("stated","loss"),values(policy,"loss"),strict=True)]
    avg = {m: mean(values(policy,m)) for m in METRICS}
    return dict(policy=policy, projects=len(projects), loss_pct=percent(avg["loss"]),
                vs_stated_pp=percent(mean(diffs)), vs_stated=mean(diffs),
                wins=sum(d>0 for d in diffs), ties=diffs.count(0), losses=sum(d<0 for d in diffs),
                pass_pct=percent(avg["pass"]), false_pct=percent(avg["false"]),
                switch_from_stated_pct=percent(avg["file_change"]),
                changed_from_stated_pct=percent(avg["call_change"]), **avg)


def crossover(stated, high, low):
    """Equality of stated risk and sorted display mixture, p = high first."""
    slope = low-high
    if not slope:
        return ("all" if stated == high else "none"), None
    p = (low-stated)/slope
    if p < 0 or p > 1:
        return "none", None
    require(p*high + (1-p)*low == stated, "equality not attained")
    return "one", p


def margins(cells):
    for scope, ids in SCOPES.items():
        for profile in PROFILES_WITH_PANEL:
            d = {pid: cells[scope, profile, pid] for pid in ids}
            av = {name: mean(x[name]["loss"] for x in d.values()) for name in POLICIES}
            eq, p = crossover(av["stated"], av["high"], av["low"])
            require(2*av["posterior"] == av["high"] + av["low"], "sort midpoint")
            yield dict(scope=scope, profile=profile, projects=len(ids),
                       slope=av["low"]-av["high"], slope_pp=percent(av["low"]-av["high"]),
                       equality=eq, p=p, pct=percent(p))


def intervals(cells, groups):
    """Descriptive only. Same project draws, never resample prompt rows."""
    for left,right in (("stated","high"), ("stated","low"), ("low","high")):
        d = [cells["main","panel",pid][left]["loss"]-cells["main","panel",pid][right]["loss"]
             for pid in PIDS]
        lo,hi = bootstrap(d)
        a,b = bootstrap(d,groups)
        yield dict(left=left,right=right,delta=mean(d),low=lo,high=hi,linked_low=a,
                   linked_high=b,delta_pp=percent(mean(d)),low_pp=percent(lo),high_pp=percent(hi),
                   linked_low_pp=percent(a),linked_high_pp=percent(b))


def counts_row(scope, profile, project, counts):
    n = counts["pairs"]
    require(n == sum(counts[k] for k in PAIR_TYPES), "not a partition")
    kinds = ("first", "second", "tie_first", "tie_second")
    switches = sum(counts[k] for k in kinds)
    changed = sum(counts[k+"_calls"] for k in kinds)
    return dict(scope=scope,profile=profile,project=project,pairs=n,calls=counts["calls"],
                switched=switches,changed=changed,masked=counts["masked"],
                masked_calls=counts["masked_calls"],**{k: counts[k] for k in PAIR_TYPES},
                **{k+"_calls": counts[k+"_calls"] for k in kinds})


def class_changes(traces):
    """A repeat and a code omission each have their own matched baseline."""
    lookup = {(t["mode"],t["profile"],t["project"],t["flip"],t["menu"],t["rate"],t["obs"]): t
              for t in traces}
    require(len(lookup) == len(traces), "duplicate trace")
    for mode in ("repeat", "table"):
        matches = {(p,pid,f,m,r,o): row for (s,p,pid,f,m,r,o),row in lookup.items() if s == mode}
        base = {(p,pid,f,m,r,o): row for (s,p,pid,f,m,r,o),row in lookup.items()
                if s == "main" and pid in SCOPES[mode]}
        require(matches.keys() == base.keys(), "incomplete comparison")
        for profile in PROFILES_WITH_PANEL:
            kinds = Counter((base[k]["kind"], matches[k]["kind"])
                            for k in matches if k[0] == profile or profile == "panel")
            for a,b in product(PAIR_TYPES, repeat=2):
                require(not kinds[a,b] or a.startswith("tie_") == b.startswith("tie_"),
                        "ambiguous state changed")
                if a.startswith("tie_") == b.startswith("tie_"):
                    yield dict(mode=mode,profile=profile,main_kind=a,other_kind=b,
                               pairs=kinds[a,b],denominator=sum(kinds.values()))


def compute(panel, bank, groups):
    by_key = defaultdict(list)
    traces = []
    for mode in ("main", "table", "repeat"):
        for profile,pair,trace in collect(panel, bank, mode):
            by_key[mode,profile,pair.task.pid].append(pair)
            traces.append(trace)
    cells, switches, summary = {}, [], []
    rows = []
    for scope, ids in SCOPES.items():
        mode = "main" if scope == "subset" else scope
        counts = {}
        for pid in ids:
            for profile in PROFILES:
                r,c = score(panel[pid], by_key[mode,profile,pid])
                cells[scope,profile,pid] = r
                counts[profile,pid] = c
            cells[scope,"panel",pid] = {
                policy: {m: mean(cells[scope,p,pid][policy][m] for p in PROFILES)
                         for m in METRICS} for policy in POLICIES}
            counts["panel",pid] = sum((counts[p,pid] for p in PROFILES),Counter())
        for profile in PROFILES_WITH_PANEL:
            agg = Counter()
            sub = {pid: cells[scope,profile,pid] for pid in ids}
            for pid in ids:
                agg.update(counts[profile,pid])
                switches.append(counts_row(scope,profile,pid,counts[profile,pid]))
                for policy in POLICIES:
                    rows.append(dict(scope=scope,profile=profile,project=pid,policy=policy,
                                     **sub[pid][policy]))
            switches.append(counts_row(scope,profile,"all",agg))
            for policy in POLICIES:
                summary.append(dict(scope=scope,profile=profile,pairs=agg["pairs"],
                                    **summarize(sub,ids,policy)))
    return dict(sort_links=traces, sort_cells=rows, sort_switches=switches, sort_risks=summary,
                sort_mixtures=list(margins(cells)), sort_intervals=list(intervals(cells,groups)),
                sort_persistence=list(class_changes(traces)))


def reconcile(output):
    """Check other published margins only after finishing the reconstruction."""
    def read(name):
        with (OUT/(name+".csv")).open(encoding="utf8",newline="") as f:
            return list(csv.DictReader(f))
    risk = {(r["profile"],r["arm"]):r for r in read("risks")}
    for s in output["sort_risks"]:
        if s["scope"]!="main" or s["policy"] not in ARMS:
            continue
        row = risk[s["profile"],s["policy"]]
        require([s[k] for k in ("loss_pct","pass_pct","false_pct")]==
                [float(row[k]) for k in ("risk_pct","check_pass_pct","false_pass_pct")],
                "panel or profile mismatch")
    projects = {r["project"]:r for r in read("projects")}
    for s in output["sort_cells"]:
        if s["scope"]=="main" and s["policy"] in ARMS:
            key = s["profile"]+"_"+s["policy"]+"_pct"
            require(percent(s["loss"]) == float(projects[s["project"]][key]), "project mismatch")
    paired = {(r["profile"],r["project"]):r for r in read("presentation_transitions")
              if r["arm"]=="posterior" and r["axis"]=="first"}
    for s in output["sort_switches"]:
        if s["scope"]=="main":
            old = paired[s["profile"],s["project"]]
            require([s[k] for k in ("pairs","switched","changed","masked","masked_calls")] ==
                    [int(old[k]) for k in ("n","changed","outputs","mask","masked_calls")],
                    "raw counts vs former ordered pairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    with Source() as src:
        panel = clients(src)
        bank,_,_ = read_all(src,panel)
        compare_ledgers(src,bank)
        groups,_ = partition(src,panel)
        indices = [[PIDS.index(pid) for pid in block] for block in groups]
        output = compute(panel,bank,indices)
    reconcile(output)
    for name,rows in output.items():
        render(OUT/(name+".csv"),tabulate(rows),args.write)
    print("Frozen order pairs by mode:",dict(Counter(t["mode"] for t in output["sort_links"])))
    print("All arm, project and presentation margins matched. No new queries.")


if __name__ == "__main__":
    main()
