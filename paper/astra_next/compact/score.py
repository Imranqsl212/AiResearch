"""Separate physical compact-edit deliveries from the selection-table replay."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
from pathlib import Path

from ..compact_eval.grade import Bank, grade, confirmed_losses
from ..record import ROOT, create, check, dump
from . import design as d

VIEWS = ("confirmed","raw","masked")
POLICIES = ("strict","guarded")
RESULTS = d.HERE/"results.json.gz"
RECEIPT = d.HERE/"executions.json.gz"
OWNERS = dict(zip((f"U{i:02d}" for i in range(1,11)),
                  ("pydantic","pallets","jpvanhal","more-itertools","python-markdown",
                   "pallets","sloria","vaab","un33k","mahmoud"), strict=True))


@lru_cache(maxsize=2)
def references(p):
    rows = json.loads(gzip.decompress((ROOT/"transfer/grades.json.gz").read_bytes()))["profiles"][p]
    data = {mode: {} for mode in ("one","edit")}
    for r in rows:
        if r["mode"] in data and r["view"] in VIEWS:
            book = data[r["mode"]]
            k = d.key(r)
            check(k not in book, "duplicate baseline")
            book[k] = r
    check(len(data["one"]) == d.N and data["one"].keys() == data["edit"].keys(), "missing controls")
    return data


@lru_cache(maxsize=1)
def tools():
    table = {}
    for x in json.loads((ROOT/"mechanical/controls.json").read_bytes())["rows"]:
        for k,v in x["display"].items():
            option = v["choices"]["one"]
            check((option is None)==(len(v["eligible"]) != 1), "tool availability")
            if option is not None:
                check(x["alternatives"][option]["joint"] == 1-x["start"], "tool delivery")
            table[x["uid"],x["start"],int(k)] = option is not None
    check(len(table)==40 and sum(table.values())==30,"tool contexts")
    return table


def masses(m):
    """Physical orders on Confirmed, tenths of an expected order otherwise."""
    if m["view"] == "confirmed":
        return int(m["start"] == m["confirmation"]), int(m["start"] != m["confirmation"])
    check(m["view"] in ("raw","masked"), "unknown endpoint")
    a = 5 if m["view"]=="masked" else m["n"]
    if m["producer"] != m["start"]:
        a = 10-a
    return a, 10-a


def context(m):
    return m["uid"], m["start"], m["producer"]


def delivered(r, policy):
    check(policy in POLICIES, "policy")
    return r["start"] if policy=="guarded" and not r["valid"] else r["joint"]


def limits(rows, policy, view, baseline):
    """Sharp marginal limits on the roster. Never convert a missing grade to a rejection."""
    earned = [0,0]
    mass = [0,0]
    unknown = [0,0]
    edit = [0,0]
    seen = Counter()
    for m, result in rows:
        if m["view"] != view:
            continue
        seen["unknown" if result is None else "graded"] += 1
        old = delivered(baseline[d.key(m)], policy)
        for i,w in enumerate(masses(m)):
            mass[i] += w
            required = m["start"] ^ i
            edit[i] += w*int(old == required)
            if result is None:
                unknown[i] += w
            else:
                earned[i] += w*int(result[policy] == required)
    check(mass[0] == mass[1] > 0, "mass balance")
    def end(i):
        low = earned[i]
        high = low+unknown[i]
        return dict(bounds=[low, high], unknown_mass=unknown[i], edit=edit[i],
                    delta=[low-edit[i],high-edit[i]])
    return dict(n=sum(seen.values()), graded=seen["graded"], denominator=mass[0],
                preserve=end(0), repair=end(1))


def choose(row, policy, table, ref, offer):
    """Select an implementation for either choice, even when the choice is to retain."""
    k = d.key(row)
    s = row["start"]
    a,b = masses(row)
    best = 1-s if b>a else s
    letter = ref["one"][k]["joint"]
    def lookup(y):
        if y is None:
            return s if policy == "guarded" else None
        return table[context(row)][y][policy]
    def apply(y):
        if y is None:
            return s if policy == "guarded" else None
        return y if offer[context(row)] else s
    return dict(direct=row[policy], edit=delivered(ref["edit"][k],policy),
                one_lookup=lookup(letter), optimal_lookup=lookup(best), ideal_choice=best,
                one_perfect=letter if letter is not None or policy=="strict" else s,
                keep=s, one_tool=apply(letter), optimal_tool=apply(best))


def endpoint(rows, method):
    a = b = n = u = v = 0
    for r, actions in rows:
        x,y = masses(r)
        n += 1
        a += x
        b += y
        u += x*(actions[method]==r["start"])
        v += y*(actions[method]==1-r["start"])
    check(a==b and a>0 and 0<=u<=a and 0<=v<=b,"endpoint units")
    return dict(n=n, denominator=a, preserve=u, repair=v)


def contrast(rows):
    cells = {}
    for goal, need in (("preserve",0),("repair",1)):
        counts = Counter()
        for r, actions in rows:
            if (r["confirmation"]!=r["start"]) == need:
                old, new = [int(actions[k]==r["confirmation"]) for k in ("edit","direct")]
                counts[("neither","gain","loss","both")[2*old+new]] += 1
        cells[goal] = {k:counts[k] for k in ("neither","gain","loss","both")}
        cells[goal]["n"] = sum(counts.values())
        cells[goal]["delta"] = counts["gain"]-counts["loss"]
    return cells


def pipeline(rows):
    """Partition assigned mass by chosen action and the subsequent direct implementation."""
    cells = Counter()
    for g, actions in rows:
        choice, result = actions["one_perfect"], actions["one_lookup"]
        for i,w in enumerate(masses(g)):
            need = g["start"] ^ i
            key = ("missing" if choice is None else "right" if choice == need else "wrong")
            suffix = ("neither" if result is None else "served" if result == need else "failed")
            cells[key+"_"+suffix] += w
    return dict(cells)


def evaluate(rows):
    report = {}
    for view in VIEWS:
        sample = [(r,a) for r,a in rows if r["view"]==view]
        cell = {k:endpoint(sample,k) for k in sample[0][1]}
        if view=="confirmed":
            check(cell["direct"]==cell["optimal_lookup"], "selected order identity")
            cell["paired"] = contrast(sample)
            for goal in ("repair","preserve"):
                old,new = cell["edit"][goal],cell["direct"][goal]
                move = cell["paired"][goal]
                check(move["n"]==cell["direct"]["denominator"] and move["delta"]==new-old,
                      "paired improvement")
        cell["selection_by_delivery"] = stage = pipeline(sample)
        check(sum(stage.values()) == 2*cell["direct"]["denominator"] and
              sum(v for k,v in stage.items() if k.endswith("_served")) ==
              sum(cell["one_lookup"][k] for k in ("preserve","repair")), "selection ledger")
        report[view] = cell
    return report


def gate(confirmed):
    cur, old = confirmed["direct"], confirmed["edit"]
    check(cur["denominator"] == old["denominator"], "different base")
    dr = cur["repair"]-old["repair"]
    dp = cur["preserve"]-old["preserve"]
    return dict(improved=dr>0 and dp>=0, repair_delta=dr, preserve_delta=dp)


def delivery_counts(grades):
    outlets = Counter()
    for r in grades:
        if not r["valid"]:
            label = "rejected"
        elif r["joint"] is None:
            label = "neither"
        elif r["joint"] == r["start"]:
            label = "installed"
        else:
            label = "alternative"
        outlets[label] += 1
    return dict(n=len(grades), kinds=dict(Counter(r["kind"] for r in grades)),
                behaviors=dict(outlets), cutoff=sum(r["finish"]=="length" for r in grades))


def estimate(p, grades, refs, bounds):
    check(len(grades)==d.N and {d.key(g) for g in grades}==set(refs["edit"]), "incomplete comparison")
    table = defaultdict(dict)
    for g in grades:
        if g["view"]=="confirmed":
            table[context(g)][g["confirmation"]] = g
    check(len(table)==40 and all(set(c)=={0,1} for c in table.values()),"missing implementation")
    losses = {method: Counter() for method in POLICIES}
    same_text = 0
    for pair in table.values():
        same_text += pair[0]["text_sha256"]==pair[1]["text_sha256"]
        for policy, loss in confirmed_losses(pair.values()).items():
            losses[policy].update(loss)
    all_data = {}
    deleted = {k:{} for k in sorted(set(OWNERS.values()))}
    projects = {k:{} for k in OWNERS}
    for policy in POLICIES:
        chosen = [(r,choose(r,policy,table,refs,tools())) for r in grades]
        summary = all_data[policy] = evaluate(chosen)
        for view in VIEWS:
            lim = bounds[policy][view]
            report = summary[view]
            for goal in ("preserve","repair"):
                check(lim[goal]["bounds"]==[report["direct"][goal]]*2 and
                      lim[goal]["edit"]==report["edit"][goal], "point outside bounds")
        top = summary["confirmed"]["direct"]
        check(80-top["preserve"]-top["repair"]==sum(losses[policy].values()), "pair losses")
        for owner in deleted:
            subset = [x for x in chosen if x[0]["view"]=="confirmed" and OWNERS[x[0]["uid"]]!=owner]
            tab = {k:endpoint(subset,k) for k in ("edit","direct")}
            deleted[owner][policy] = dict(**tab, paired=contrast(subset), comparison=gate(tab))
        for uid in projects:
            subset = [x for x in chosen if x[0]["uid"]==uid]
            projects[uid][policy] = evaluate(subset)
    primary = all_data["strict"]["confirmed"]
    check([primary["edit"][key] for key in ("preserve","repair","denominator")] ==
          [d.STRICT_PRESERVED[p],0,40], "wrong prior grade")
    check(top["preserve"]+top["repair"]<=80-losses["guarded"]["receipt"],"receipt ceiling")
    return dict(all=all_data, primary=gate(primary), owner_omissions=deleted, projects=projects,
                losses=losses, pairs=len(table), same_text=same_text, text_ceiling=80-same_text,
                same_receipts=losses["strict"]["receipt"])


def usage(items):
    seen = [end for r,end in items if end is not None]
    return dict(planned=len(items), received=len(seen), missing=len(items)-len(seen),
                prompt_tokens=sum(e["input_tokens"] for e in seen),
                output_tokens=sum(e["output_tokens"] for e in seen),
                cutoff=sum(e["finish"]=="length" for e in seen),
                reaches_context=sum(e["input_tokens"]+e["output_tokens"]>=d.CTX for e in seen),
                client_us=sum(round(e["seconds"]*10**6) for e in seen))


def profile(p, pairs, toys, bank, complete):
    refs = references(p)
    check(len(pairs)==d.N and {d.key(r["meta"]) for r,_ in pairs}==set(refs["one"]),"roster")
    observed = [(r["meta"], None if e is None else grade(r,e,bank)) for r,e in pairs]
    grades = [g for m,g in observed if g is not None]
    bounds = {k:{v:limits(observed,k,v,refs["edit"]) for v in VIEWS} for k in POLICIES}
    summaries = estimate(p,grades,refs,bounds) if complete else None
    return dict(usage=usage(pairs), toys=usage(toys), grades=grades, bounds=bounds, estimates=summaries,
                observed=delivery_counts(grades),
                by_project={u:delivery_counts([g for g in grades if g["uid"]==u]) for u in OWNERS},
                by_view={v:delivery_counts([g for g in grades if g["view"]==v]) for v in VIEWS})


def score(root=None):
    from .usage import settle
    ledger, records, _, _ = settle()
    status = ledger["compact"]["status"]
    check(status in ("complete","partial"), "no compact receipts")
    # A live grading pass can resume after receipt completion without regenerating executions.
    bank = Bank(None if RECEIPT.exists() else root, receipt=RECEIPT)
    profiles = {p:profile(p,records["compact_"+p],records["toy_"+p],bank,status=="complete")
                for p in "gt"}
    for stage,key in (("projects","usage"),("toys","toys")):
        tally = ledger["compact"][stage]
        for field, name in (("planned","assigned"),("received","received"),("missing","missing"),
                            ("prompt_tokens","input_tokens"),("output_tokens","output_tokens"),
                            ("client_us","client_us")):
            check(sum(tab[key][field] for tab in profiles.values())==tally[name],"accounting drift "+field)
    obj = dict(status=status, profiles=profiles, executions=bank.close())
    text = (dump(obj)+"\n").encode()
    if root is not None and not RESULTS.exists():
        create(RESULTS,gzip.compress(text,mtime=0))
    check(gzip.decompress(RESULTS.read_bytes())==text,"compact replay changed")
    return obj


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--execute-in",type=Path)
    report = score(parser.parse_args().execute_in)
    print(report["status"],report["executions"])
    for p,z in report["profiles"].items():
        print(p,z["usage"],z["observed"])
        print(p,z["bounds"]["strict"]["confirmed"])
        if z["estimates"] is not None:
            print(p,z["estimates"]["primary"],z["estimates"]["losses"])
