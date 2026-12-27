"""Post hoc. Follow every oriented layout edge from reply to test outcomes.

Read frozen S8 evidence. Do not assume an exact match of answer letters implies
an exact match of file contents. Counts over edges are descriptive.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, PROFILES, clients
from records import HERE, Source, decode, require, tabulate, render
from streams import VALID, read_all

OUT = HERE / "results"


def edges(t):
    if not t.flip:
        yield "flip", t._replace(flip=1)
        yield "label_only", t._replace(flip=1, menu=1-t.menu)
    if not t.menu:
        yield "menu", t._replace(menu=1)
    if t.first == 0:
        yield "first", t._replace(first=1)


def choice(d):
    require(d.state == VALID, "reassess coverage before calculating valid-only diagnostics")
    letter = decode(d.raw)
    require(letter in ("A", "B"), "unscorable frozen letter")
    file = d.task.flip ^ int(letter == "B")
    require(file == d.choice, "response-to-file mismatch")
    return letter, file


def weigh(t):
    # Marginalize the unavailable rate in the hidden interface.
    if t.arm == "hidden" or t.obs == 2:
        return (5, 5)
    require(t.rate in (1, 9) and t.obs in (0, 1), "ambiguous state")
    return tuple(t.rate if i == t.obs else 10-t.rate for i in (0, 1))


def score(c, file, weights):
    # Integer units are one tenth of a request or 1/80 of joint call mass.
    incorrect = missed = passed = 0
    for truth, mass in enumerate(weights):
        n = sum(pair[file] != pair[truth] for pair in c.tests)
        ok = c.checks[file] == c.checks[truth]
        incorrect += n*mass
        passed += mass*ok
        missed += mass*(ok and n > 0)
    return incorrect, passed, missed


def compare(c, x, y):
    a, left = choice(x)
    b, right = choice(y)
    t, u = x.task, y.task
    require((t.pid, t.arm, t.rate, t.obs) == (u.pid, u.arm, u.rate, u.obs)
            and t.pid == c.pid, "not a pure display comparison")
    w = weigh(t)
    physical = c.spec["options"][left] != c.spec["options"][right]
    changed = c.source_hashes[f"client{left}.py"] != c.source_hashes[f"client{right}.py"]
    require(physical == changed == (left != right), "setting and file must correspond")
    diff = sum(row[left] != row[right] for row in c.tests)
    masked = changed and c.checks[left] == c.checks[right] and diff > 0
    l, lp, lf = score(c, left, w)
    r, rp, rf = score(c, right, w)
    decisive = w[0] != w[1]
    wrong = int(w[1] < w[0])
    return dict(n=1, letters=int(a != b), physical=int(physical), changed=int(changed),
                same_letter_switch=int(changed and a == b), new_letter_same_file=int(not changed and a != b),
                any_output=int(diff > 0), outputs=diff, checked=8, unchanged_calls=8-diff,
                unchanged_on_switch=(8-diff)*int(changed), mask=int(masked), masked_calls=diff*int(masked),
                worse=int(r>l), better=int(l>r), equal=int(r==l), equal_switch=int(changed and r==l),
                decisive=int(decisive), both_modal=int(decisive and left != wrong and right != wrong),
                neither_modal=int(decisive and left == wrong == right),
                stable_wrong_with_pass=int(decisive and left == wrong == right and c.both and sum(c.mask)>0),
                worse_masked=int(masked and r>l), better_masked=int(masked and r<l),
                left_loss_80=l, right_loss_80=r, left_pass_10=lp, right_pass_10=rp,
                left_false_pass_10=lf, right_false_pass_10=rf,
                new_false_pass_10=sum(m for k,m in enumerate(w)
                    if changed and k == left and c.checks[right] == c.checks[k] and diff))


def rollup(rows):
    totals = defaultdict(Counter)
    for profile, project, arm, axis, events in rows:
        for pr in (profile, "panel"):
            for pid in (project, "all"):
                totals[pr,pid,arm,axis].update(events)
    for (pr,pid,arm,axis), c in sorted(totals.items()):
        yield dict(profile=pr,project=pid,arm=arm,axis=axis,**c)


def analyze(panel, bank):
    pairs, calls, layouts = [], [], defaultdict(list)
    for profile in PROFILES:
        data = bank["main", profile]
        for t, x in data.items():
            if t.arm not in ARMS:
                continue
            c = panel[t.pid]
            _, file = choice(x)
            w = weigh(t)
            wrong = int(w[1] < w[0])
            unique = w[0] != w[1]
            loss, passed, missed = score(c, file, w)
            targets = sum(c.mask)
            row = dict(n=1, both=int(c.both), one=int(not c.both), neither=0,
                       exposed=int(c.both and targets>0), decisive=int(unique),
                       nonmodal=int(unique and file == wrong),
                       nonmodal_masked=int(unique and file == wrong and c.both and targets>0),
                       coincident_nonmodal_calls=(8-targets)*int(unique and file == wrong),
                       loss_80=loss, pass_10=passed, false_pass_10=missed)
            calls.append((profile,t.pid,t.arm,"selected",row))
            layouts[profile,t.pid,t.arm,t.obs,t.rate].append((file,unique,wrong))
            for axis, u in edges(t):
                pairs.append((profile,t.pid,t.arm,axis,compare(c,x,data[u])))
    groups = []
    for (profile,pid,arm,obs,rate), answers in layouts.items():
        files = {v[0] for v in answers}
        unique, wrong = answers[0][1:]
        require(len(answers)==(8 if arm=="posterior" else 4), "incomplete layout orbit")
        stable = len(files) == 1
        groups.append((profile,pid,arm,"layout",dict(n=1,stable=int(stable),decisive=int(unique),
            stable_decisive=int(stable and unique), stable_modal=int(unique and wrong not in files),
            stable_nonmodal=int(unique and files=={wrong}),
            masked_nonmodal=int(unique and files=={wrong} and panel[pid].both and sum(panel[pid].mask)>0))))
    return list(rollup(pairs)), list(rollup(calls)), list(rollup(groups))


def false_pass_flows(pairs):
    """Joint event under one shared request. Average within project before pooling."""
    grouped = defaultdict(dict)
    for row in pairs:
        j = row["project"]
        if j == "all":
            continue
        group = grouped[row["profile"], row["arm"], row["axis"]]
        require(j not in group and row["n"] > 0, "duplicate or empty flow block")
        n = 10*row["n"]
        gained = row["new_false_pass_10"]
        persisted = row["right_false_pass_10"] - gained
        lost = row["left_false_pass_10"] - persisted
        neither = n - gained - lost - persisted
        require(min(persisted, gained, lost, neither) >= 0
                and gained + lost == 10*row["mask"], "inconsistent false pass flow")
        group[j] = tuple(F(x,n) for x in (neither, gained, lost, persisted))
    for (p, arm, axis), group in sorted(grouped.items()):
        require(set(group) == {f"P{i:02d}" for i in range(1,31)}, "incomplete flow panel")
        cells = [sum(column)/len(group) for column in zip(*group.values(), strict=True)]
        neither, added, removed, both = cells
        values = dict(neither=neither, added=added, removed=removed, both=both,
                      left=removed+both, right=added+both, gross=added+removed, net=added-removed)
        yield dict(profile=p, arm=arm, axis=axis,
                   **{k+"_exact": str(v) for k,v in values.items()},
                   **{k+"_pct": round(float(v*100),10) for k,v in values.items()})


def reconcile(pairs, calls, groups):
    with (OUT/"pairs.csv").open(encoding="utf8") as f:
        previous = {(r["profile"],r["arm"],r["axis"]):r for r in csv.DictReader(f)
                    if r["comparison"]=="presentation"}
    for r in pairs:
        n=r["n"]
        require(n == r["worse"]+r["better"]+r["equal"]
                and r["changed"] == r["any_output"] == r["worse"]+r["better"]+r["equal_switch"]
                and r["letters"] == r["changed"]-r["same_letter_switch"]+r["new_letter_same_file"]
                and r["unchanged_on_switch"]+r["outputs"] == 8*r["changed"], "edge partition")
        if r["project"]=="all":
            old=previous.pop((r["profile"],r["arm"],r["axis"]))
            for key in "n changed outputs checked mask worse better decisive both_modal neither_modal".split():
                require(int(old[key] or 0)==r[key], "different pair total "+key)
    require(not previous, "omitted display intervention")
    with (OUT/"risks.csv").open(encoding="utf8") as f:
        risks={(r["profile"],r["arm"]):r for r in csv.DictReader(f)}
    for row in groups:
        require(row["stable_modal"]+row["stable_nonmodal"]==row["stable_decisive"],"stable partition")
    for p in (*PROFILES,"panel"):
        for a in ARMS:
            projects=[r for r in calls if r["project"]!="all" and r["profile"]==p and r["arm"]==a]
            require(len(projects)==30,"project coverage")
            for k, d, label in (("loss_80",80,"risk_pct"),("pass_10",10,"check_pass_pct"),
                                ("false_pass_10",10,"false_pass_pct")):
                estimate=sum(F(r[k],d*r["n"]) for r in projects)*F(100,30)
                require(abs(estimate-F(risks[p,a][label]))<F(1,10**8), "weighted risk "+label)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    with Source() as src:
        panel=clients(src)
        bank,_,_=read_all(src,panel)
        tables=analyze(panel,bank)
    reconcile(*tables)
    flows = list(false_pass_flows(tables[0]))
    with (OUT/"order.csv").open(encoding="utf8",newline="") as f:
        earlier = {(r["profile"],r["metric"]): F(r["exact"]) for r in csv.DictReader(f)}
    for r in flows:
        if r["axis"]=="first":
            require(F(r["net_exact"])==earlier[r["profile"],"net10"] and
                    F(r["gross_exact"])==earlier[r["profile"],"masked"], "row order flow")
    render(OUT/"false_pass_flows.csv",tabulate(flows),args.write)
    print("false_pass_flows",len(flows),"rows")
    for key, table in zip(("presentation_transitions","check_visibility","layout_consistency"),tables,strict=True):
        render(OUT/(key+".csv"), tabulate(table), args.write)
        print(key,len(table),"rows")
