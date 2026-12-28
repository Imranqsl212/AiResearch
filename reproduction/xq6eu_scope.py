"""Compare a shared setting, a caller-specific argument and a legacy veto.

Retrospective. No model or project code runs. Distinct target and legacy
callers are assumptions. Never infer compatibility at an unobserved site.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"paper/xq6eu_tse")]
try:
    from xq6eu_release_calls import sites_by_project, check, BITS
    from design import PROFILES, ARMS, clients
    from records import Source, PIDS
    from streams import read_all
    import dispatch
finally:
    del sys.path[:2]

DIGEST = "8a6958efb10a40bb2d14e7f84b96d97abf1cb06a2bc4bb2492270a221c0092cf"
POLICIES = (*ARMS, "modal")


def local_checks(record):
    """Use the actual default if unchanged, the saved override otherwise.

    The override is indexed by receiver file and supplies the opposite file's
    setting. Compare complete typed events, not only registered scores.
    """
    report = record["report"]
    catalog = report["observed"]
    def decode(indices, n):
        check(len(indices) == n and all(type(i) is int and 0 <= i < len(catalog)
                                         for i in indices), "invalid outcome key")
        return [catalog[i] for i in indices]
    ref = [decode(x, 10)[1:] for x in report["reference"]]
    kw = [decode(x, 10)[1:] for x in report["override"]]
    check(len(ref) == len(kw) == 2 and kw == ref[::-1], "wrong override")
    for seq, chosen, keys in report["decisions"]:
        check(type(seq) is int and type(chosen) is int and chosen in BITS, "file identity")
        default = decode(keys, 9)
        for base in BITS:
            applied = default if chosen == base else kw[base]
            check(applied == default == ref[chosen], "local and global traces differ")
        yield (record["profile"], seq), (record["pid"], chosen)


def load():
    with Source() as src:
        _, summary, _ = dispatch.verify(src)
        panel = clients(src)
        sites = sites_by_project(panel)
        bank, _, _ = read_all(src, panel)
    raw = dispatch.DATA.read_bytes()
    check(summary["complete"] and sha256(raw).hexdigest() == summary["receipt_sha256"] == DIGEST,
          "dispatch pin")
    index = {}
    for num, raw_line in enumerate(raw.splitlines(), 1):
        record = json.loads(raw_line)
        if record["profile"] == "core":
            continue  # three recorded launch failures, checked in dispatch.verify
        for key, pair in local_checks(record):
            check(key not in index, "duplicate decision")
            index[key] = (*pair, num)
    rows = []
    for profile in PROFILES:
        for task, d in bank["main", profile].items():
            if task.arm not in ARMS:
                continue
            pid, bit, num = index.pop((profile, d.index))
            check(pid == task.pid and d.state == "valid" and bit == d.choice, "unbound choice")
            rows.append(dict(project=pid, profile=profile, seq=d.index, uid=task.uid(),
                             line=num, arm=task.arm, file=bit, p0=task.p0()))
    check(not index and len(rows) == summary["decisions"] == 4788, "selection coverage")
    return panel, sites, rows


def compatibility(c, sites):
    """Can a single setting match both a specified target and all the literals?"""
    if not sites:
        return None
    check(all(s.project == c.pid for s in sites), "crossed legacy sites")
    counts = tuple(sum(s.misses("preserve")[i] for s in sites) for i in BITS)
    allowed = tuple(i for i in BITS if not counts[i])
    # Both possible requested settings. The eight outcomes alone define this
    # feasibility question. The extra check enters the decision analysis below.
    joint = tuple(any(i == t or not any(c.mask) for i in allowed) for t in BITS)
    return dict(sites=len(sites), misses=counts, allowed=allowed, shared_possible=joint,
                local_possible=tuple(not v for v in counts))


def gates(row, c, legacy):
    """Unconditional probabilities per start for one prompt, in units of one."""
    bit, p = row["file"], row["p0"]
    check(type(bit) is int and bit in BITS and type(p) is int and p in (1,5,9), "choice")
    error = F(p if bit else 10-p, 10)
    different = sum(c.mask)
    passed = F(1) if c.both else 1-error
    false = error if c.both and different else F()
    check(0 <= false <= passed <= 1, "pass accounting")
    site_miss = legacy["misses"][bit]
    veto = int(site_miss > 0)
    loss = F(different, 8)
    return dict(file1=F(bit), check=passed, fp=false, pass_loss=false*loss, loss=error*loss,
                shared=F(site_miss, legacy["sites"]),
                local0=F(legacy["misses"][0], legacy["sites"]),
                local1=F(legacy["misses"][1], legacy["sites"]),
                refuse=passed*veto, refuse_true=(passed-false)*veto, catch=false*veto,
                remaining=false*(1-veto), accepted=passed*(1-veto),
                remaining_loss=false*(1-veto)*loss)


def means(data):
    check(len(data) and all(row.keys() == data[0].keys() for row in data), "incomplete average")
    return {k:sum((r[k] for r in data), F()) / len(data) for k in data[0]}


def ratio(a, b):
    return a/b if b else None


def within(data):
    """Randomly reject a passing selection in this project/profile at equal mass."""
    r = means(data)
    q = r["refuse"]/r["check"] if r["check"] else F()
    r["random_catch"] = q*r["fp"]
    r["random_refuse_true"] = q*(r["check"]-r["fp"])
    check(r["refuse"] == r["catch"]+r["refuse_true"] ==
          r["random_catch"]+r["random_refuse_true"], "coverage")
    check(r["check"] == r["accepted"]+r["refuse"] and
          r["fp"] == r["remaining"]+r["catch"], "balance")
    return r


def summary(rows):
    r = means(rows)
    return dict(r, true_per_catch=ratio(r["refuse_true"], r["catch"]),
                all_per_catch=ratio(r["refuse"], r["catch"]),
                false_before=ratio(r["fp"], r["check"]),
                false_after=ratio(r["remaining"], r["accepted"]),
                incremental=r["catch"]-r["random_catch"])


def evaluate(panel, sites, rows):
    check(tuple(panel) == tuple(sites) == tuple(PIDS), "incomplete census")
    status = {p:compatibility(panel[p], sites[p]) for p in panel}
    ids = [p for p in panel if status[p] is not None]
    grouped = defaultdict(list)
    counts = Counter()
    for row in rows:
        p, m, a = row["project"], row["profile"], row["arm"]
        counts["all", a, row["file"]] += 1
        if p not in ids:
            continue
        grouped[p, m, a].append(gates(row, panel[p], status[p]))
        counts["covered", a, row["file"]] += 1
        if a == "posterior":
            modal = dict(row, file=int(row["p0"] < 5))
            grouped[p, m, "modal"].append(gates(modal, panel[p], status[p]))
    cells = {k:within(v) for k,v in grouped.items()}
    def at(projects, profiles):
        return {a:summary([cells[p,m,a] for p in projects for m in profiles]) for a in POLICIES}
    return dict(compatibility=status, counts={s:{a:[counts[s,a,i] for i in BITS] for a in ARMS}
                                              for s in ("all","covered")},
                project={p:at([p], PROFILES) for p in ids},
                profile={m:at(ids,[m]) for m in PROFILES},
                blocks={p:{m:at([p],[m]) for m in PROFILES} for p in ids},
                covered=at(ids,PROFILES))


def trace(panel, sites, rows):
    for row in rows:
        p = row["project"]
        info = compatibility(panel[p], sites[p])
        trace_row = dict(row)
        trace_row["p0_tenths"] = trace_row.pop("p0")
        yield dict(trace_row, sites=len(sites[p]), shared_misses=info["misses"][row["file"]] if info else None,
                   keep0_misses=info["misses"][0] if info else None,
                   keep1_misses=info["misses"][1] if info else None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true")
    group.add_argument("--trace", action="store_true")
    args = cli.parse_args()
    evidence = load()
    if args.trace:
        rows = list(trace(*evidence))
        writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    result = evaluate(*evidence)
    if args.json:
        print(json.dumps(result, sort_keys=True, default=str))
        return
    print("Post hoc. Target traces match for each starting file. Selections by file and arm.")
    print(result["counts"])
    for pid, spec in result["compatibility"].items():
        if spec is not None:
            print(pid, spec)
    print("Five covered projects. Percent per start or percent of sites. Last column is a ratio.")
    keys = ("loss","shared","local0","local1","check","fp","refuse_true","catch","random_catch",
            "remaining","accepted","remaining_loss")
    print("scope","arm",*keys,"true_per_catch")
    for name, scope in [("covered", result["covered"]), *result["project"].items()]:
        for arm,r in scope.items():
            print(name,arm,*(f"{float(100*r[k]):.4f}" for k in keys),r["true_per_catch"])


if __name__ == "__main__":
    main()
