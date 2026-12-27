"""Counterfactual site matches with explicit options preserved or replaced.

Reads sealed release receipts and S8. No source download or test execution.
The site outcome is distinct from the registered request-based loss.
"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

PAPER = Path(__file__).resolve().parents[1] / "paper/xq6eu_tse"
sys.path.insert(0, str(PAPER))
try:
    from design import Task, clients, literal, outcome, PROFILES, ARMS
    from records import PIDS, Source
    from streams import read_all
finally:
    sys.path.pop(0)

PINS = {
    "assertions": "a88930fa1aae1bbc8e05c6842aca96485318fe6caa254a11b025cc4a3235f610",
    "upstream": "a49d2111b309d8a27fb6d6800f7de2530627335eea40b222bf37c17bd80d22c7",
    "cap": "8c122b0813d81ff5e34ef4b5e7495d252c0dc7f8f2529aa3ac848e258048d245",
}
READINGS = ("preserve", "force")
BITS = (0, 1)
STEPS = (("hidden", "stated"), ("stated", "posterior"))


def check(ok, note):
    if not ok:
        raise ValueError(note)


def evidence(name):
    data = (PAPER / "evidence" / (name + ".jsonl")).read_bytes()
    check(sha256(data).hexdigest() == PINS[name], name + " SHA-256")
    return list(map(json.loads, data.splitlines()))


@dataclass(frozen=True)
class Site:
    project: str
    path: str
    line: int
    column: int
    key: str
    overlap: bool
    mode: str
    expected: str
    pair: tuple

    def misses(self, reading):
        check(reading in READINGS, "unknown use of defaults")
        check(self.mode in ("omitted", "explicit0", "explicit1"), "mode")
        pair = self.pair
        if reading == "preserve" and self.mode != "omitted":
            pair = (pair[int(self.mode[-1])],) * 2
        return tuple(int(x != self.expected) for x in pair)


def add_batch(index, record, client):
    """Keep both results only after reverse-order and explicit-argument checks."""
    check(record["status"] == "measured" and record["clients"] ==
          {k:v for k,v in client.source_hashes.items() if k.endswith(".py")}, "client identity")
    front, back = record["runs"]
    for run, order in zip((front, back), ([0, 1], [1, 0]), strict=True):
        check(run["pid"] == client.pid and run["order"] == order, "run order")
    check(front["rows"] == back["rows"][::-1], "repeated call")
    for key, (digest, a, b) in zip(record["choices"], front["rows"], strict=True):
        check(key == digest and (client.pid, key) not in index, "key or overlap")
        check(a[0] == a[1] and b[0] == b[1], "explicit result")
        index[client.pid, key] = tuple(v[0] + ":" + v[-1] for v in (a[0], b[0]))


def sites_by_project(panel):
    index = {}
    for pid, c in panel.items():
        cal = tuple(outcome(pid, c.spec["exceptions"], item) for item in c.calibration)
        for value, pair in zip(c.spec["inputs"], (cal, c.checks, *c.tests), strict=True):
            key = sha256(literal(value).encode()).hexdigest()
            check((pid, key) not in index, "duplicate original input")
            index[pid, key] = pair
    overlap = frozenset(index)
    source = evidence("upstream")
    for r in source + evidence("cap"):
        if r["runs"]:
            add_batch(index, r, panel[r["pid"]])
    check(len(index) == 300 + 195, "input census")
    seen = set()
    groups = {pid: [] for pid in PIDS}
    for pid, old, new in zip(PIDS, source, evidence("assertions"), strict=True):
        check(pid == old["pid"] == new["pid"] and old["sdist"] == new["sdist"], "release")
        if new["status"] != "read":
            check("report" not in new, "scan status")
            continue
        for path, rec in new["report"]["files"].items():
            check(rec["sha256"] == old["screen"]["files"][path]["sha256"], "test module identity")
            for site in rec["sites"]:
                loc = (pid, path, site["line"], site["column"])
                name = pid, site["input_sha256"]
                check(loc not in seen and name in index, "duplicate site or missing result")
                seen.add(loc)
                groups[pid].append(Site(*loc, name[1], name in overlap, site["mode"],
                                        "value:" + site["expected_sha256"], index[name]))
    check(len(seen) == 65 and sum(len({s.key for s in rows}) for rows in groups.values()) == 62,
          "assertion coverage")
    return groups


def frontier(sites, reading):
    """A single action within a project or for each distinct project-input pair."""
    by_input = defaultdict(Counter)
    for site in sites:
        by_input[site.project, site.key].update(dict(enumerate(site.misses(reading))))
    by_project = defaultdict(Counter)
    for (pid, _), counts in by_input.items():
        by_project[pid].update(counts)
    return dict(fixed=[sum(t[k] for t in by_project.values()) for k in BITS],
                project=sum(min(t[0], t[1]) for t in by_project.values()),
                input=sum(min(t[0], t[1]) for t in by_input.values()))


def paired(bank, c, left, right, profiles):
    """One pair for each richer display. Its less informative mate is reused twice."""
    check((left, right) in STEPS, "arm order")
    obs = (2,) if c.ambiguous else BITS
    order = (-1,) if right == "stated" else BITS
    for m, a, b, observed, r, pos in product(profiles, BITS, BITS, obs, (1, 9), order):
        def pick(arm):
            t = Task(c.pid, arm, a, b, observed, -1 if arm == "hidden" else r,
                     pos if arm == "posterior" else -1)
            d = bank["main", m][t]
            check(d.state == "valid" and d.choice in BITS, "unresolved decision")
            return d
        # Same truth weights in the two arms. Marginalizing r gives 1/2 for hidden.
        p0 = 5 if c.ambiguous else (r if observed == 0 else 10-r)
        yield m, pick(left), pick(right), p0


def direction(change):
    return "gain" if change > 0 else "loss" if change < 0 else "tie"


def cross(a, b, p0, sites, reading, changed):
    """Post-tabulation diagnostic. Count each switching pair exactly once."""
    request = changed * ((p0 if a else 10-p0) - (p0 if b else 10-p0))
    release = sum(s.misses(reading)[a] - s.misses(reading)[b] for s in sites)
    return direction(request) + "/" + direction(release)


def summarize(pairs, sites, reading, changed):
    check(sites and pairs and 0 <= changed <= 8, "empty or invalid comparison")
    table = Counter()
    switching = Counter()
    mismatch = [0, 0]
    for a, b, p0 in pairs:
        if a != b:
            switching[cross(a,b,p0,sites,reading,changed)] += 1
        for i, k in enumerate((a, b)):
            mismatch[i] += changed * (p0 if k else 10-p0)
        for s in sites:
            miss = s.misses(reading)
            table[miss[a], miss[b]] += 1
    n = len(pairs)
    apps = len(sites) * n
    check(sum(table.values()) == apps, "application count")
    counts = dict(lost=table[0, 1], gained=table[1, 0], both=table[0, 0], neither=table[1, 1])
    rates = {k: Q(v, apps) for k, v in counts.items()}
    rates.update(left=rates["neither"] + rates["gained"], right=rates["neither"] + rates["lost"],
                 delta=rates["gained"] - rates["lost"], switches=Q(sum(a != b for a,b,_ in pairs), n),
                 request_left=Q(mismatch[0], 80*n), request_right=Q(mismatch[1], 80*n))
    rates["request_delta"] = rates["request_left"] - rates["request_right"]
    check(rates["left"] - rates["right"] == rates["delta"], "signed balance")
    check(switching.total() == sum(a != b for a,b,_ in pairs), "pair count")
    return dict(sites=len(sites), pairs=n, switches=switching.total(),
                switch_directions=switching, applications=apps, counts=counts, rates=rates)


def aggregate(rows, weighting):
    check(rows and weighting in ("equal", "pooled"), "weighting")
    weights = [r["sites"] if weighting == "pooled" else 1 for r in rows]
    return {key: sum(w * r["rates"][key] for r,w in zip(rows, weights, strict=True)) / sum(weights)
            for key in rows[0]["rates"]}


def analyze(panel, bank, groups, profiles):
    covered = {pid: rows for pid, rows in groups.items() if rows}
    sites = [s for rows in covered.values() for s in rows]
    out = dict(uncovered=[pid for pid in groups if pid not in covered], sites=len(sites),
               distinct=len({(s.project, s.key) for s in sites}),
               frontier={k:frontier(sites, k) for k in READINGS}, projects={})
    for pid, rows in covered.items():
        c = panel[pid]
        block = dict(package=c.name, version=c.version, sites=len(rows),
                     modes=Counter(s.mode for s in rows), agreements={})
        for reading in READINGS:
            arms = {}
            for a,b in STEPS:
                pairs = [(x.choice,y.choice,p0) for _,x,y,p0 in paired(bank, c, a, b, profiles)]
                arms[a] = summarize(pairs, rows, reading, sum(c.mask))
            for x,y in (("right", "left"), ("request_right", "request_left")):
                check(arms["hidden"]["rates"][x] == arms["stated"]["rates"][y], "stated balance")
            block["agreements"][reading] = dict(frontier=frontier(rows, reading), contrasts=arms)
        out["projects"][pid] = block
    out["summary"] = {}
    for k in READINGS:
        out["summary"][k] = {}
        for a,b in STEPS:
            pieces = [r["agreements"][k]["contrasts"][a] for r in out["projects"].values()]
            out["summary"][k][a] = {method:aggregate(pieces, method) for method in ("equal", "pooled")}
    return out


def inputs():
    with Source() as src:
        panel = clients(src)
        bank, _, _ = read_all(src, panel)
    return panel, bank, sites_by_project(panel)


def audit():
    panel, bank, groups = inputs()
    return {scope: {label:analyze(panel, bank, data, profiles) for label, profiles in
                    [("panel", PROFILES)] + [(m, (m,)) for m in PROFILES]}
            for scope, data in [("all", groups), ("without_overlap",
                {pid:[s for s in rows if not s.overlap] for pid, rows in groups.items()})]}


def traces():
    panel, bank, groups = inputs()
    for pid, sites in groups.items():
        if not sites:
            continue
        c = panel[pid]
        for a,b in STEPS:
            for m,x,y,p0 in paired(bank, c, a, b, PROFILES):
                i,j = x.choice, y.choice
                yield dict(project=pid, profile=m, left=a, right=b, left_seq=x.index, right_seq=y.index,
                           left_file=i, right_file=j, p0_tenths=p0, sites=len(sites), changed=sum(c.mask),
                           **{k:cross(i,j,p0,sites,k,sum(c.mask)) for k in READINGS})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    fmt = parser.add_mutually_exclusive_group()
    fmt.add_argument("--json", action="store_true")
    fmt.add_argument("--pairs", action="store_true", help="CSV of all covered project pairs")
    args = parser.parse_args()
    if args.pairs:
        rows = list(traces())
        writer = csv.DictWriter(sys.stdout, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    result = audit()
    if args.json:
        print(json.dumps(result, sort_keys=True, default=str))
        return
    print("Exploratory comparison only. Positive differences favor the richer display.")
    for scope, group in result.items():
        d = group["panel"]
        print(scope, len(d["projects"]), "projects,", d["sites"], "sites,", d["distinct"], "inputs")
        for k in READINGS:
            print(k, "minimum misses", d["frontier"][k])
            for a,b in STEPS:
                for weighting, row in d["summary"][k][a].items():
                    print(f"  {a}-{b} {weighting:6s}", " ".join(
                        f"{v}={float(100*row[v]):.4f}" for v in ("left","right","delta","request_delta")))


if __name__ == "__main__":
    main()
