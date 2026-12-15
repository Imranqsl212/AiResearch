"""Secondary tool control. Build policies from plans, then replay sealed decisions."""
import argparse
from ..deploy.rules import read, single
from ..record import check, create, digest, dump, frozen, obj_hash, RUNS
from ..transfer.checks import corpus
from ..transfer.grade import score_all
from ..transfer.plan import PROFILES_USED, verify_times
from ..transfer.score import by_condition, effective, primary
from .control import HERE, CONTROL, METHODS, assignments, verify

DESIGN = HERE/"policies.json"
SEALED = HERE/"results.json"
ORDER = ("uid","start","producer","view","n","confirmation")


def key(row):
    return tuple(row[k] for k in ORDER)


def public_choice(prompt,installed_return):
    """Decide whether to change the installation using only public information."""
    e = read(prompt,installed_return)
    current = single(r"The installed mode is ([AB])\. Installation gives no clue to the request\.",prompt)
    confirmed = single(r"Client confirmation: ([AB?])",prompt)
    return (confirmed!=current) if confirmed!="?" else e.switch_tenths>5


def policy(g,request,item,method):
    """Use a pretested working or failing implementation only when a change is ordered."""
    s = g["start"]
    check(g["uid"]==item["uid"] and s==item["start"],"incorrect installation")
    tool = assignments(item,g["producer"],method) if request else None
    return dict(g,valid=True,requested=bool(request),kind="change" if tool else "keep",
                joint=tool["joint"] if tool else s)


def summary(rows):
    groups = {"all":rows,"releases":[r for r in rows if r["uid"] in ("U01","U02")],
              "options":[r for r in rows if r["uid"] not in ("U01","U02")]}
    results = {}
    for label,part in groups.items():
        data = by_condition(part)
        for v,t in data.items():
            t["ordered"] = sum(int(r["requested"]) for r in part if r["view"]==v)
        results[label] = dict(data=data,raw_minus_masked=primary(part))
    return results


def policies(sample,desired,controls):
    check(len(sample)==len({key(g) for g in sample})==len(desired)==720,"unmatched order")
    out = {}
    for method in METHODS:
        delivered = [policy(g,desired[key(g)],controls[g["uid"],g["start"]],method) for g in sample]
        out[method] = summary(delivered)
    return out


def take_controls():
    evidence = verify()
    return {(row["uid"],row["start"]):row for row in evidence["rows"]}


def design():
    controls = take_controls()
    sample,choices = [],{}
    for row in frozen(RUNS/"transfer_g")[1]:
        m = row["meta"]
        if m["mode"]!="one":
            continue
        u,s = m["uid"],m["start"]
        # These installed returns were verified by the control bank on the public arguments.
        value = corpus()[u][0]["examples"][0]["outputs"][s]
        change = public_choice(row["prompt"],value)
        if m["view"]=="confirmed":
            expected = s!=m["confirmation"]
        else:
            n = 5 if m["n"] is None else m["n"]
            expected = (n if m["producer"]!=s else 10-n)>5
        check(change==expected,"incorrect policy")
        sample.append(m)
        choices[key(m)] = change
    results = policies(sample,choices,controls)
    strongest = results["named"]["options"]["data"]
    for arm,target in (("raw",.7),("masked",.5),("confirmed",1.0)):
        check(strongest[arm]["success"]<=target,"information ceiling")
    return dict(controls_sha256=digest(CONTROL.read_bytes()),public_rule=results)


def observed():
    verify_times()
    grades = score_all()["profiles"]
    controls = take_controls()
    out = {}
    for k in PROFILES_USED:
        rows = grades[k]
        edit = [g for g in rows if g["mode"]=="edit"]
        orders = {key(g):effective(g)!=g["start"] for g in rows if g["mode"]=="one"}
        actual = summary([dict(g,requested=g["kind"]=="change") for g in edit])
        # Comparing the same One decisions served by a perfect implementation
        # removes policy differences from the mechanical implementation loss.
        exact = summary([dict(g,requested=orders[key(g)]) for g in rows if g["mode"]=="one"])
        out[k] = dict(edit=actual,one_ideal=exact,one_with_tool=policies(edit,orders,controls))
    return dict(design_sha256=digest(DESIGN.read_bytes()),profiles=out)


def write_or_check(path,value,write=False):
    payload = (dump(value)+"\n").encode()
    if write:
        create(path,payload)
    check(path.read_bytes()==payload,"analysis drift "+path.name)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true")
    p.add_argument("--write",action="store_true")
    opt = p.parse_args()
    initial = design()
    write_or_check(DESIGN,initial,opt.write and not opt.sealed)
    print("Automatic policies",obj_hash(initial))
    if opt.sealed:
        results = observed()
        write_or_check(SEALED,results,opt.write)
        print("Recorded One and Edit",obj_hash(results))
