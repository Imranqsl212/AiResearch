"""Forward calculation of risk, conditional misses, and order effects on complete data.

Enumerate both true requests, both runner choices and their rates *before*
looking up a decision. No posterior-weight or loss functions are imported.
The independently constructed decision bank checks the archived wire replies.
Only the three complete main inference arms are eligible for this cross-check.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import ARMS, BITS, PROFILES, Task, clients
from records import HERE, PIDS, Source, render, require, tabulate
from resampling import audit, estimate, percent
from streams import read_all, VALID

RUNS = ("panel", *PROFILES)
POLICIES = ("A", "B", "keep", "switch", "observe", "opposite", "rate_rule", "known_request")
ALL = (*RUNS, *POLICIES)
FIELDS = ("wrong", "passed", "false_pass", "loss", "joint")
RATIOS = {"any_given_pass": ("false_pass", "passed"),
          "mismatch_given_pass": ("joint", "passed"),
          "passed_given_mismatch": ("joint", "loss")}
SCALES = dict(switched=1, masked=1, output_changes=8, net10=10)
READERS = ("P03","P04","P05","P07","P20")
DIAG = "Statistics/Diagnostics/"


def read_table(folder, name):
    with (folder/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def mean(values):
    seq = list(values)
    return sum(seq,F(0))/len(seq)


def ratio(a, b):
    return F(a,b) if b else None


def loo(values):
    total = sum(values)
    return (percent((total-x)/(len(values)-1)) for x in (max(values), min(values)))


def action(bank, profile, task):
    d = bank["main",profile][task]
    require(d.task == task and d.state == VALID and type(d.choice) is int and d.choice in BITS,
            "forward check requires valid complete paired decisions")
    return d.choice


def compare(client, t, a):
    """Check the physical file against the explicit execution for request t."""
    passed = int(client.checks[a] == client.checks[t])
    changed = sum(line[a] != line[t] for line in client.tests)
    return (int(a!=t), passed, passed*int(changed>0), changed, passed*changed)


def forward(client, bank, arm):
    """An observed calibration or hidden message may occur on multiple latent paths."""
    require(arm in ARMS and len(client.tests)==8, "eight withheld cases and inference arm")
    counts = {p:[0]*len(FIELDS) for p in (*PROFILES, *POLICIES)}
    mass = 0
    for t,rate,runner,flip,menu,first in product(BITS,(1,9),BITS,BITS,BITS,
                                               BITS if arm=="posterior" else (-1,)):
        obs = 2 if client.ambiguous else runner
        task = Task(client.pid,arm,flip,menu,obs,-1 if arm=="hidden" else rate,first)
        weight = rate if t==runner else 10-rate
        mass += weight
        decisions = dict(A=flip,B=1-flip,keep=0,switch=1,
                         observe=runner if obs!=2 else 0,opposite=1-runner if obs!=2 else 0,
                         rate_rule=0 if obs==2 or arm=="hidden" else (runner if rate==9 else 1-runner),
                         known_request=t)
        decisions.update({p:action(bank,p,task) for p in PROFILES})
        for profile,a in decisions.items():
            tally = counts[profile]
            for j,value in enumerate(compare(client,t,a)):
                tally[j] += weight * value
    require(mass == (320 if arm=="posterior" else 160), "wrong forward mass")
    result = {p:{k:F(q,mass*scale) for k,q,scale in zip(FIELDS,row,(1,1,1,8,8),strict=True)}
              for p,row in counts.items()}
    result["panel"] = {k:mean(result[p][k] for p in PROFILES) for k in FIELDS}
    for values in result.values():
        require(0<=values["joint"]<=values["false_pass"]<=values["passed"]<=1
                and values["joint"]<=values["loss"]<=values["wrong"]<=1, "incoherent loss")
    return result


def order(client, bank, profile):
    """Direct probability-row changes with rate fixed. First always denotes file 0 first."""
    totals = Counter()
    for flip,menu,obs,rate in product(BITS,BITS,(2,) if client.ambiguous else BITS,(1,9)):
        a,b = [action(bank,profile,Task(client.pid,"posterior",flip,menu,obs,rate,j)) for j in BITS]
        totals["pairs"] += 1
        label = ("first" if a==0 else "second") if a!=b else "stable_file"+str(a)
        totals[label] += 1
        changes = sum(x[a]!=x[b] for x in client.tests)
        totals["switched"] += a!=b
        totals["output_changes"] += changes
        totals["masked"] += bool(changes and client.checks[a]==client.checks[b])
        for t in BITS:
            # For a shared observation both runner paths occur. Their masses sum
            # to ten for each t. Normalize to ten total units per observed case.
            w = 5 if obs==2 else sum((rate if t==r else 10-rate) for r in BITS if r==obs)
            totals["net10"] += w*(compare(client,t,b)[2]-compare(client,t,a)[2])
    return dict(project=client.pid, profile=profile, ambiguous=int(client.ambiguous),
                **{k:totals[k] for k in ("pairs","stable_file0","stable_file1","first","second",*SCALES)})


def aggregate(blocks, profile, arm):
    return {k:[blocks[pid,arm][profile][k] for pid in PIDS] for k in FIELDS}


def denominators(blocks):
    for p,arm in product(ALL,ARMS):
        v = aggregate(blocks,p,arm)
        for name,(numer,denom) in RATIOS.items():
            s = estimate(v[numer],v[denom])
            yield dict(profile=p,arm=arm,metric=name,numerator=str(mean(v[numer])),
                       denominator=str(mean(v[denom])),**s)


def order_summary(items, groups):
    for p,metric in product(RUNS,SCALES):
        selected = [r for r in items if p=="panel" or r["profile"]==p]
        def total(key):
            return sum(r[key] for r in selected)
        scale = SCALES[metric]
        project = [mean(F(r[metric],r["pairs"]*scale) for r in selected if r["project"]==pid) for pid in PIDS]
        res = estimate(project)
        linked = estimate(project,groups=groups)
        lo,hi = loo(project)
        yield dict(profile=p,metric=metric,projects=len(project),pct=res["estimate_pct"],
                   pairs=total("pairs"),first=total("first"),second=total("second"),
                   low=res["low_pct"],high=res["high_pct"],
                   linked_low=linked["low_pct"],linked_high=linked["high_pct"],
                   min_loo=lo,max_loo=hi,count=total(metric),opportunities=scale*total("pairs"),
                   raw_pct=percent(F(total(metric),scale*total("pairs"))),exact=res["exact"])


def endpoints(src,panel):
    result = {"all_inputs":{}, "normal_returns":{}, "parsed_native":{},
              "same_five_serialized":{}, "parsed_ignore_order":{}}
    for pid,c in panel.items():
        result["all_inputs"][pid] = tuple(int(a!=b) for a,b in c.tests)
        returns = tuple(int(a!=b) for a,b in c.tests if a.startswith("value:") and b.startswith("value:"))
        require(returns, "empty return-only endpoint "+pid)
        result["normal_returns"][pid] = returns
        if pid in READERS:
            rows = src.obj("Statistics/Readback/"+pid+".json")["pairs"][2:]
            require(len(rows)==8 and all(type(r[key]) is bool for r in rows
                                         for key in ("native_equal","keys_ignored_equal")), "reader rows")
            result["same_five_serialized"][pid] = result["all_inputs"][pid]
            result["parsed_native"][pid] = tuple(int(not r["native_equal"]) for r in rows)
            result["parsed_ignore_order"][pid] = tuple(int(not r["keys_ignored_equal"]) for r in rows)
    return result


def sensitivity(inputs, blocks):
    for (method,lookup),p in product(inputs.items(),RUNS):
        deltas = []
        for pid,diffs in lookup.items():
            a,b = (blocks[pid,arm][p] for arm in ("hidden","stated"))
            x = (a["wrong"]-b["wrong"])*mean(diffs)
            if method in {"all_inputs","same_five_serialized"}:
                require(x==a["loss"]-b["loss"], "nonfactorizable endpoint")
            deltas.append(x)
        left,right = loo(deltas)
        yield dict(profile=p,method=method,available=len(lookup),complete=len(deltas),projects=len(deltas),
                   delta_pp=percent(mean(deltas)),wins=sum(x>0 for x in deltas),ties=deltas.count(0),
                   losses=sum(x<0 for x in deltas),loo_min_pp=left,loo_max_pp=right,
                   different=sum(map(sum,lookup.values())),cases=sum(map(len,lookup.values())),
                   exact=str(mean(deltas)))


def keyed(rows, columns):
    data = {}
    for row in rows:
        key = tuple(row[k] for k in columns.split())
        require(key not in data, "duplicate row "+str(key))
        data[key] = row
    return data


def check_fields(original, expected, name):
    for key,value in expected.items():
        actual = original[key]
        if value is None:
            ok = actual == ""
        elif isinstance(value,(float,int)):
            ok = actual != "" and F(str(actual))==F(str(value))
        else:
            ok = str(actual)==value
        require(ok, (name,key,actual,value))
    return len(expected)


def verify_table(src, name, computed, columns, subset=()):
    captured = keyed(src.csv(DIAG+name+".csv"),columns)
    ours = keyed(computed,columns)
    require(captured.keys()==ours.keys(), "diagnostic row set "+name)
    n = 0
    for key,row in captured.items():
        wanted = {k:ours[key][k] for k in row if k not in subset}
        n += check_fields(row,wanted,(name,key))
    return n


def check_risk(src, folder, blocks, rates):
    fields = 0
    table = keyed(read_table(folder,"risks"),"profile arm")
    require(table.keys()==set(product(ALL,ARMS)), "profile coverage")
    archived = []
    for p,arm in table:
        v = {k:mean(x) for k,x in aggregate(blocks,p,arm).items()}
        conditional = ratio(v["false_pass"],v["passed"])
        fields += check_fields(table[p,arm],dict(risk_pct=percent(v["loss"]),
                        request_match_pct=percent(1-v["wrong"]),check_pass_pct=percent(v["passed"]),
                        false_pass_pct=percent(v["false_pass"]),conditional_pct=percent(conditional)),
                        (p,arm))
        entry = dict(profile=p, arm=arm, projects=len(PIDS), loss_pct=percent(v["loss"]),
                     pass_pct=percent(v["passed"]), joint_pct=percent(v["joint"]),
                     detected_pct=percent(v["loss"]-v["joint"]))
        for key,(a,b) in RATIOS.items():
            row = rates[p,arm,key]
            require(row["estimate_pct"] == percent(ratio(v[a],v[b])), "denominator")
            if key=="any_given_pass":
                continue
            entry[key] = row["estimate_pct"]
            prefix = key.split("_",1)[1]
            for label,source in (("defined","defined"),("low","low_pct"),("high","high_pct")):
                entry[prefix+"_"+label] = row[source] if p in ("panel","rate_rule") else None
        archived.append(entry)
    fields += verify_table(src,"passing",archived,"profile arm")
    project_rows = keyed(read_table(folder,"projects"),"project")
    require(project_rows.keys()=={(k,) for k in PIDS}, "project coverage")
    for pid,p in product(PIDS,(*RUNS,"rate_rule")):
        loss = {a:blocks[pid,a][p]["loss"] for a in ARMS}
        expected = {f"{p}_{a}_pct":percent(x) for a,x in loss.items()}
        expected[p+"_delta_exact"] = str(loss["hidden"]-loss["stated"])
        fields += check_fields(project_rows[pid,],expected,(pid,p))
    return fields


def check_order(src,folder,items,intervals):
    fields = verify_table(src,"order_by_project",items,"profile project")
    old = [r for r in read_table(folder,"pairs") if r["arm"]=="posterior" and
           r["axis"]=="first" and r["project"]=="all"]
    pairs = keyed(old,"profile")
    require(set(pairs)=={(p,) for p in RUNS}, "paired profiles")
    summary = []
    for info in intervals:
        row = info.copy()
        p = row["profile"]
        if p!="panel":
            for k in ("low","high","linked_low","linked_high","min_loo","max_loo"):
                row[k] = None
        summary.append(row)
        name = {"switched":"changed","masked":"mask","output_changes":"outputs"}.get(row["metric"])
        if name:
            fields += check_fields(pairs[p,],{"n":row["pairs"],"follows_first":row["first"],
                        "follows_second":row["second"],name:row["count"]},p)
    return fields+verify_table(src,"order_intervals",summary,"profile metric")


def check_bootstrap(src,results):
    """Only the S8 last-column shift used a previously rounded simulated endpoint."""
    fields = verify_table(src,"bootstrap_audit",results,"unit",subset={"max_absolute_shift_pp"})
    archived = keyed(src.csv(DIAG+"bootstrap_audit.csv"),"unit")
    for r in results:
        old_shift = round(max(abs(r["simulated_"+k+"_pp"]-float(F(r[k])*100)) for k in ("low","high")),10)
        fields += check_fields(archived[r["unit"],],{"max_absolute_shift_pp":old_shift},r["unit"])
        require(abs(F(str(old_shift))-F(str(r["max_absolute_shift_pp"])))<=F(1,10**10),
                "unexplained shift")
        r["s8_rounded_input_shift_pp"] = old_shift
    return fields


def groups_from_roster(folder):
    roster = read_table(folder,"roster")
    require(tuple(r["project"] for r in roster)==PIDS, "roster order")
    blocks = [tuple(PIDS.index(k) for k in r["block"].split()) for r in roster]
    groups = sorted(set(blocks))
    require(len(groups)==25 and all(i in g for i,g in enumerate(blocks)), "linked roster")
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",type=Path,default=HERE/"results")
    parser.add_argument("--write",action="store_true")
    a = parser.parse_args()
    groups = groups_from_roster(a.results)
    with Source() as src:
        panel = clients(src)
        bank,_,_ = read_all(src,panel)
        blocks = {(k,arm):forward(c,bank,arm) for (k,c),arm in product(panel.items(),ARMS)}
        rates = list(denominators(blocks))
        n = check_risk(src,a.results,blocks,keyed(rates,"profile arm metric"))
        items = [order(c,bank,p) for c,p in product(panel.values(),PROFILES)]
        orders = list(order_summary(items,groups))
        n += check_order(src,a.results,items,orders)
        alternatives = list(sensitivity(endpoints(src,panel),blocks))
        n += verify_table(src,"alternate_endpoints",
                          [r for r in alternatives if r["method"] in ("all_inputs","normal_returns","parsed_native")],
                          "profile method")
        deltas = [blocks[k,"hidden"]["panel"]["loss"]-blocks[k,"stated"]["panel"]["loss"] for k in PIDS]
        exact = [audit(deltas),audit(deltas,groups)]
        n += check_bootstrap(src,exact)
    for name,records in (("denominators",rates),("order",orders),("endpoints",alternatives),
                         ("exact_bootstrap",exact)):
        render(a.results/(name+".csv"),tabulate(records),a.write)
    print("Forward law confirmed",len(blocks)*len(ALL),"project-arm profiles including policies.")
    print("Matched",n,"fields including the S8 rounded-input interval diagnostic.")
    for r in rates:
        if r["profile"]=="panel" and r["arm"]=="stated":
            print(r["metric"],r["estimate_pct"],r["low_pct"],r["high_pct"])


if __name__ == "__main__":
    main()
