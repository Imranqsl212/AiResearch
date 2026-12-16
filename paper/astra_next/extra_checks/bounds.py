"""Sharp sensitivity to one common, stricter acceptance rule per delivered file."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json

from ..record import ROOT, check, digest, dump
from ..transfer.checks import corpus
from ..transfer.score import aggregate, weights
from .examples import file_counts
from .material import HERE, PINS

OUT = HERE / "bounds.json"
SUPPLEMENT_INPUTS = {
    "extra_checks/BOUND.md":"0e80e37065498be341c89b58a4990f3923c6630e62d792c9e04c009885a18b09",
    "extra_checks/material.json":"7d2f9b74839088d18af308288bad3b5bd5fdd1a66271f3332047242f06eefb75",
    "extra_checks/example_returns.json":"66e71d3b0336093dfc2c1c9e3d2b132976443e9d1a3a0ad54df9053b7b3eb974",
    "extra_checks/impact.json":"756c5fc4306ce8804fcd00ae0238d97638229bddbdf462540c6a9d7f23d40129",
}
PAIR = {"raw_masked":("raw","masked"), "count_masked":("count","masked"),
        "posterior_raw":("posterior","raw")}


def rule_sets(keys, bad, syntax):
    """Each restriction fixes some acceptances and rejections. The rest are free."""
    check(not (bad & syntax) and (bad | syntax)<=keys, "incompatible restrictions")
    return {"free":(set(),set()), "examples":(bad,set()),
            "syntax":(set(),syntax), "both":(bad,syntax)}


def extrema(base, coefs, reject, accept):
    """Signed change for rejecting each file. Leave all zero coefficients alone."""
    check(not (reject & accept) and (reject | accept)<=coefs.keys(), "infeasible rule")
    free = coefs.keys() - reject - accept
    def endpoint(sign):
        chosen = reject | {k for k in free if sign*coefs[k]>0}
        return dict(value=base+sum(coefs[k] for k in chosen),reject=sorted(chosen))
    return dict(min=endpoint(-1),max=endpoint(1))


def load():
    for name, ref in {**PINS,**SUPPLEMENT_INPUTS}.items():
        check(digest((ROOT/name).read_bytes())==ref,"input drift "+name)
    data = json.loads((HERE/"material.json").read_bytes())
    docs = json.loads((HERE/"example_returns.json").read_bytes())["records"]
    grades = json.loads(gzip.decompress((ROOT/"transfer"/"grades.json.gz").read_bytes()))["profiles"]
    profiles, records = {}, {}
    for k, model in grades.items():
        wave = "transfer_"+k
        sub = [g for g in model if g["mode"]=="edit"]
        expected = {t for t,m in data["trials"].items() if m["wave"]==wave}
        check(len(sub)==len(expected)==720 and {g["trial_id"] for g in sub}==expected, "cohort")
        profiles[k] = []
        for g in sub:
            t, uid, s = g["trial_id"], g["uid"], g["start"]
            m = data["trials"][t]
            check((m["matched"],m["uid"],m["start"])==(g["joint"],uid,s), "label join")
            key = None
            if g["joint"] is not None:
                h = m["file"]
                info = data["files"][h]
                ref = digest(corpus()[uid][0]["files"][s])
                check(g["valid"] and g["joint"]==s and (h,uid,s,ref)==
                      (g["details"]["file"],info["uid"],info["matched"],info["reference"]), "unexpected repair")
                bad = bool(file_counts(docs[h]["examples"])["affected"])
                if h!=ref:
                    key = h
                    props = dict(uid=uid,start=s,examples_fail=bad,relation=m["relation"])
                    check(m["relation"]==info["relation"]!="exact" and
                          props==records.setdefault(key,props),"ambiguous key")
                else:
                    check(m["relation"]=="exact" and not bad,"unanchored reference")
            else:
                check("file" not in m,"ambiguous failure")
            profiles[k].append(dict(g,variable=key))
    check(set(profiles)=={"g","t"},"profile")
    return profiles, records


def signed_effects(rows, a, b, guard, denominator):
    deltas = Counter()
    relax = Counter()
    base = 0
    for view, sign in ((a,1),(b,-1)):
        group = [g for g in rows if g["view"]==view]
        score = aggregate(group,guard=guard)
        factor, rem = divmod(denominator,score["working_mass"])
        check(not rem and score["repaired_mass"]==0, "denominator or repair")
        base += sign * factor * score["kept_mass"]
        for g in group:
            if g["variable"] is not None:
                change = -sign * factor * weights(g)[0]
                deltas[g["variable"]] += change
                relax[g["trial_id"]] += change
    return base, deltas, relax


def evaluate(rows, a, b, rejected, guard, denominator):
    value = 0
    for view, sign in ((a,1),(b,-1)):
        subset = [dict(g,grade=None if g["variable"] in rejected else g["joint"])
                  for g in rows if g["view"]==view]
        r = aggregate(subset,endpoint="grade",guard=guard)
        check(not r["repaired_mass"] and denominator%r["working_mass"]==0,"reevaluation")
        value += sign * r["kept_mass"] * (denominator//r["working_mass"])
    return value


def measure(groups, contrast, mode, guard, records, removed):
    pp = {"t":{"t":1},"g":{"g":1},"t_minus_g":{"t":1,"g":-1}}[mode]
    data = {k:[g for g in groups[k] if g["uid"] not in removed] for k in pp}
    a,b = PAIR[contrast]
    keys = set(records)
    denominator = (len(corpus())-len(removed))*100
    base = 0
    values = dict.fromkeys(keys,0)
    per_trial = {}
    for k,sign in pp.items():
        fixed, changes, loose = signed_effects(data[k],a,b,guard,denominator)
        base += sign*fixed
        for h,x in changes.items():
            values[h] += sign*x
        check(per_trial.keys().isdisjoint(loose),"duplicate id")
        per_trial.update({t:sign*x for t,x in loose.items()})
    bad = {h for h,i in records.items() if i["examples_fail"]}
    syntax = {h for h,i in records.items() if i["relation"]=="same_syntax"}
    rules = rule_sets(keys,bad,syntax)
    bounds = {name:extrema(base,values,*rule) for name,rule in rules.items()}
    loose = extrema(base,per_trial,set(),set())
    points = {name:base+sum(values[h] for h in drop) for name,drop in
              [("original",set()),("examples",bad),("syntax_only",keys-syntax),("exact_only",keys)]}
    free = bounds["free"]
    low, high = free["min"]["value"], free["max"]["value"]
    check(loose["min"]["value"]<=low<=base<=high<=loose["max"]["value"],"bound inclusion")
    for name,band in bounds.items():
        for endpoint in band.values():
            reject = set(endpoint["reject"])
            must, prohibit = rules[name]
            check(must<=reject and not (reject & prohibit),"invalid witness")
            check(low<=endpoint["value"]<=high,"restriction widened interval")
            check(endpoint["value"]==sum(sign*evaluate(data[k],a,b,reject,guard,denominator)
                                          for k,sign in pp.items()),"witness mismatch")
    check(bounds["both"]["min"]["value"]<=points["examples"]<=bounds["both"]["max"]["value"]
          and low<=points["exact_only"]<=high,"incompatible rule")
    result = dict(denominator=denominator,rows={k:len(d) for k,d in data.items()},
                  delta_if_rejected={k:v for k,v in values.items() if v},
                  repeated_verdicts_relaxed={k:v["value"] for k,v in loose.items()},
                  repair_difference=0, specific_rules=points, bounds=bounds)
    if mode!="t_minus_g" and contrast=="raw_masked":
        result["any_joint_gain"] = {name:100*r["max"]["value"]>=5*denominator
                                    for name,r in bounds.items()}
    return result


def reweight(endpoints, target=5):
    """Smallest TV distance from equal project weights needed for a given gain.

    Scores are in percentage points. Any moved unit of probability can gain
    at most the range. Here one transfer from a minimum to a maximum suffices.
    Certify that construction instead of assuming it always works.
    """
    keys = sorted(endpoints)
    uniform = Fraction(1,len(keys))
    weights_now = dict.fromkeys(keys,uniform)
    mean = sum(endpoints.values())*uniform
    source = min(keys,key=endpoints.get)
    dest = max(keys,key=endpoints.get)
    if endpoints[dest]<target:
        return None
    need = Fraction(0)
    if target>mean:
        need = (target-mean)/(endpoints[dest]-endpoints[source])
        check(need<=uniform,"more than one transfer required")
        weights_now[source] -= need
        weights_now[dest] += need
    value = sum(weights_now[k]*endpoints[k] for k in keys)
    check(sum(weights_now.values())==1 and min(weights_now.values())>=0 and
          sum(abs(x-uniform) for x in weights_now.values())==2*need and
          value==max(mean,target),"reweighting witness")
    return dict(tv=str(need),project_weights={k:str(w) for k,w in weights_now.items()},gain_pp=str(value))


def breakdown(profiles, guard, files, model, summary, omissions, owners):
    each = {u:measure(profiles,"raw_masked",model,guard,files,set(corpus())-{u})
            for u in corpus()}
    out = {}
    for key in ("free","examples"):
        endpoints = {u:[r["bounds"][key][direction]["value"] for direction in ("min","max")]
                     for u,r in each.items()}
        for i,side in enumerate(("min","max")):
            total = sum(pair[i] for pair in endpoints.values())
            check(total==summary["bounds"][key][side]["value"],"nonseparable bounds")
            for owner,group in owners.items():
                check(total-sum(endpoints[u][i] for u in group)==omissions[owner][key][side]["value"],
                      "nonseparable omission")
        out[key] = dict(ranges_pp=endpoints, reach_five=reweight({u:v[1] for u,v in endpoints.items()}))
    return out


def result():
    profiles, files = load()
    check(all(g["joint"] is None or g["start"]==g["joint"]
              for rows in profiles.values() for g in rows),"not uniformly zero repair")
    owners = defaultdict(list)
    for uid,(_,info) in sorted(corpus().items()):
        owners[info["repository"].split("/")[0].lower()].append(uid)
    check(len(owners)==9,"owners")
    uses = {k:Counter(g["variable"] for g in rows) for k,rows in profiles.items()}
    eligible = {k:sum(uses[k][h] for h in files) for k in profiles}
    records = {h:dict(x,rows={k:uses[k][h] for k in profiles}) for h,x in files.items()}
    check(len(files)==15 and sum(eligible.values())==233,"accepted non-references")
    full = {}
    omission, parts = {}, {}
    impact = json.loads((HERE/"impact.json").read_bytes())
    for key,guard in (("guarded",True),("strict",False)):
        full[key] = {mode:{c:measure(profiles,c,mode,guard,files,set())
                           for c in (PAIR if mode!="t_minus_g" else ("raw_masked",))}
                     for mode in ("t","g","t_minus_g")}
        omission[key], parts[key] = {}, {}
        for model in profiles:
            q = full[key][model]["raw_masked"]
            check(q["specific_rules"]["examples"]==
                  impact["transfer_"+model][key]["both"]["raw_minus_masked_per_thousand"],
                  "example sensitivity")
            omission[key][model] = {}
            for owner,uids in owners.items():
                x = measure(profiles,"raw_masked",model,guard,files,set(uids))
                omission[key][model][owner] = dict(denominator=x["denominator"],rows=x["rows"][model],
                    original=x["specific_rules"]["original"],free=x["bounds"]["free"],
                    examples=x["bounds"]["examples"])
            parts[key][model] = breakdown(profiles,guard,files,model,q,omission[key][model],owners)
    return dict(projects=parts,assigned={k:len(d) for k,d in profiles.items()}, owners=owners, variable=eligible,
                files=records, full=full, omit_owner=omission)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    r = result()
    if args.write:
        OUT.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    check(dump(r)==dump(json.loads(OUT.read_bytes())),"file sensitivity drift")
    for guard, groups in r["full"].items():
        for name,table in groups.items():
            for what,x in table.items():
                print(guard,name,what,x["specific_rules"]["original"],
                      [(k,y["min"]["value"],y["max"]["value"]) for k,y in x["bounds"].items()],
                      "relaxed",x["repeated_verdicts_relaxed"])
