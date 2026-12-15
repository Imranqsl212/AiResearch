"""One observation per matched situation with three independently solicited decisions."""
from collections import Counter, defaultdict
from itertools import product

from ..consistency_edit.trace import require, same

IDS = tuple(f"U{i:02d}" for i in range(1, 11))
MODES = ("pair", "one", "edit")
VIEWS = ("raw", "count", "posterior", "masked", "confirmed")
ARMS = tuple((v,q,None) for v,q in product(VIEWS[:3],(1,4,5,6,9))) + (
    ("masked",None,None), ("confirmed",5,0), ("confirmed",5,1))
CATEGORIES = ("invalid", "rejected", "keep", "same", "rewrite", "switch", "neither")
STRATA = dict(all=IDS, releases=IDS[:2], defaults=IDS[2:],
              omit_visible_doctests=tuple(i for i in IDS if i not in ("U08","U10")))
LAYERS = ("joint","plus13","plus68","plus3","plus71")
KEY = ("uid", "start", "producer", "view", "n", "confirmation")


def binary(v):
    return type(v) is int and v in (0,1)


def classify(r):
    """Do not treat an invalid menu choice as evidence for preferring the start."""
    y, s, k = r["joint"], r["start"], r["kind"]
    require((y is None or binary(y)) and type(r["valid"]) is bool, "invalid grade")
    file = r["mode"] == "edit"
    if not r["valid"]:
        require(y is None and (k == "invalid" or (file and k == "rejected")), "invalid fallback")
    elif not file:
        require(k == "choice" and y is not None, "unresolved menu")
    elif k in ("same", "keep"):
        require(y == s, "wrong unchanged grade")
    else:
        require(k == "change", "wrong delivery kind")
    guarded = y if r["valid"] else s
    same(guarded, r["guarded_joint"], "inconsistent guard")
    if file:
        if k != "change":
            return k
        return "neither" if y is None else ("rewrite" if y == s else "switch")
    return "?" if y is None else ("S" if y == s else "D")


def join(rows):
    """Validate the full crossing before filtering or subgroup analysis."""
    require(len(rows)==len({r["trial_id"] for r in rows})==2160, "unique trial IDs")
    groups = defaultdict(dict)
    for r in rows:
        s,p = r["start"],r["producer"]
        require(binary(s) and binary(p), "bad start or producer")
        key = tuple(r[k] for k in KEY)
        *_,v,q,c = key
        require((q is None or type(q) is int) and (c is None or binary(c)), "arm type")
        mode = r["mode"]
        require(mode in MODES and mode not in groups[key], "duplicate or unknown interface")
        groups[key][mode] = r
    expected = {(i,s,p,*a) for i,s,p,a in product(IDS,(0,1),(0,1),ARMS)}
    require(set(groups) == expected, "incomplete matched design")
    triples = []
    for key, items in groups.items():
        require(set(items)==set(MODES), "incomplete triple")
        i,s,p,v,q,c = key
        w = 10*(c==s) if c is not None else 5 if q is None else q if p == s else 10-q
        for r in items.values():
            same([w,10-w] if s==0 else [10-w,w], r["goal_tenths"], "target weights")
            same(items["pair"]["labels"], r["labels"], "label mapping")
        a,b,k = (classify(items[m]) for m in MODES)
        triples.append(dict(uid=i,start=s,producer=p,view=v,n=q,w=w,menu=a+b,form=k,items=items))
    return triples


def losses(triples, old, new):
    """Bind secondary disqualifications to specific jointly passing changed files."""
    indexed = {x["items"]["edit"]["trial_id"]:x for x in triples}
    require(len(indexed)==720,"edit IDs")
    groups = {k:set() for k in LAYERS}
    for arm, failures, target in (("plus68",old,"side"),("plus3",new,"target")):
        for failure in failures:
            key = failure["trial"]
            require(key in indexed and key not in groups[arm], "unmatched probe failure")
            t = indexed[key]
            require(t["form"] in ("rewrite","switch") and t["uid"]==failure["uid"],
                    "probe altered a non-passing file")
            same(t["items"]["edit"]["joint"],failure[target],"reclassified target")
            groups[arm].add(key)
            if arm=="plus68":
                flags = [e["subset"] for e in failure["failures"]]
                require(flags and all(type(x) is bool for x in flags), "bad witness set")
                if any(flags):
                    groups["plus13"].add(key)
            else:
                require(t["uid"] in IDS[:2], "unexpected release task")
                checks = failure["passed"]
                require(len(checks) == (2 if t["uid"]=="U01" else 1) and
                        all(type(x) is bool for x in checks) and not all(checks), "probe status")
                same(key in groups["plus68"],failure["in_68"],"probe overlap")
    groups["plus71"] = groups["plus68"] | groups["plus3"]
    return groups


def endpoints(triples, mode, lost=frozenset()):
    """All counts are integral. Probability mass has units of one tenth of a call."""
    n = len(triples)
    valid = installed = alternative = keep = repair = fallback = working = 0
    for t in triples:
        w,s,r = t["w"],t["start"],t["items"][mode]
        y = None if r["trial_id"] in lost else r["guarded_joint"]
        valid += int(r["valid"])
        installed += int(y == s)
        alternative += int(y == 1-s)
        keep += w*(y == s)
        fallback += w*(not r["valid"])
        repair += (10-w)*(y == 1-s)
        working += w
    require(working == 5*n > 0,"unbalanced endpoint")
    return dict(rows=n, valid=valid, installed=installed, alternative=alternative,
                neither=n-installed-alternative, denominator=working,
                preserved=keep, repaired=repair, fallback=fallback, regressed=working-keep)


def matrix(triples):
    """Rows are pairs of observed menu deliveries. Columns distinguish seven edit forms."""
    rows = defaultdict(Counter)
    for t in triples:
        rows[t["menu"]][t["form"]] += 1
    return {label:dict(counts) for label,counts in sorted(rows.items())}


def contrast(triples):
    """Transfer of mass, preserving each original Masked action and its five weights."""
    masked = {(x["uid"],x["start"],x["producer"]):x for x in triples if x["view"]=="masked"}
    result = {}
    for view in VIEWS[:3]:
        counts = defaultdict(Counter)
        n = 0
        for x in triples:
            if x["view"] != view:
                continue
            y = masked[x["uid"],x["start"],x["producer"]]
            s,w = x["start"],x["w"]
            b,a = (t["items"]["edit"]["guarded_joint"] for t in (x,y))
            cell = counts[y["form"]+"_"+x["form"]]
            cell.update(rows=1, working=w, faulty=10-w,
                        preserved=w*((b==s)-(a==s)), repaired=(10-w)*((b==1-s)-(a==1-s)))
            n += 1
        require(n==5*len(masked),"masked multiplicity")
        result[view] = dict(views=n, masked_calls=len(masked), denominator=5*n,
                            by_transition={k:dict(v) for k,v in counts.items()})
    return result


def summarize(triples, failed, transitions=False):
    views = {}
    for v in VIEWS:
        subset = [x for x in triples if x["view"]==v]
        modes = {m:endpoints(subset,m) for m in MODES}
        grades = {k:endpoints(subset,"edit",failed[k]) for k in LAYERS}
        same(modes["edit"], grades["joint"], "joint baseline")
        by_need = {key:matrix([x for x in subset if (x["w"]>5)-(x["w"]<5)==d])
                   for key,d in (("installed",1),("tie",0),("alternative",-1))}
        all_rows = matrix(subset)
        require(sum(sum(r.values()) for r in all_rows.values())==len(subset),"missing edit forms")
        views[v] = dict(interfaces=modes, edit_grades=grades, matched=all_rows, by_need=by_need)
    result = dict(views=views)
    if transitions:
        result["transitions"] = contrast(triples)
        for view, data in result["transitions"].items():
            for end in ("preserved","repaired"):
                x,y = (views[v]["interfaces"]["edit"][end] for v in (view,"masked"))
                same(x-5*y, sum(t[end] for t in data["by_transition"].values()), "net "+end)
    return result


def compare(rows, old, new):
    triples = join(rows)
    failed = losses(triples, old, new)
    return {key:summarize([x for x in triples if x["uid"] in ids], failed, key=="all")
            for key,ids in STRATA.items()}


def verify(metrics, scores, extra, latest):
    """Check conserved masses against separate primary and extended scorer outputs."""
    def verify_cell(cell, original):
        for a,b in (("rows","rows"),("valid","valid"),("denominator","working_mass"),
                    ("denominator","faulty_mass"),("preserved","kept_mass"),
                    ("repaired","repaired_mass"),("fallback","invalid_working_mass"),
                    ("regressed","unsatisfied_working_mass"),("installed","retained")):
            same(original[b],cell[a],"score "+a)
        same(original["identified"],cell["installed"]+cell["alternative"],"coverage")
    for v,detail in metrics["all"]["views"].items():
        for mode,c in detail["interfaces"].items():
            ref = scores["interfaces"][mode]
            verify_cell(c,ref["guarded"][v])
            same(c["preserved"]-c["fallback"],ref["strict"][v]["kept_mass"],"strict preserve")
            same(c["repaired"],ref["strict"][v]["repaired_mass"],"strict repair")
        for layer,lookup in (("joint","joint"),("plus13","tight"),("plus68","all_extra")):
            verify_cell(detail["edit_grades"][layer],extra["levels"][lookup]["views"][v])
    for group in ("all","releases"):
        for v,detail in metrics[group]["views"].items():
            for k,r in latest["scores"][group].items():
                verify_cell(detail["edit_grades"][k],r["by_view"][v])
    for v in VIEWS:
        for mode in MODES:
            all_cases, release, defaults = (metrics[g]["views"][v]["interfaces"][mode]
                                             for g in ("all","releases","defaults"))
            same(all_cases, {k:release[k]+defaults[k] for k in all_cases}, "strata")
