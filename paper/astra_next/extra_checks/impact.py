"""What if working examples were also required? Leave archived scores intact."""
import argparse
import gzip
import json

from ..record import ROOT, check, digest, dump
from ..transfer.score import by_condition
from .examples import SUMMARY, file_counts
from .material import HERE, REPORT, PINS

OUT = HERE / "impact.json"


def mass(g):
    if g["view"]=="confirmed":
        return 10 if g["confirmation"]==g["start"] else 0
    if g["view"]=="masked":
        return 5
    return sum(g["start"]==(g["producer"] if j<g["n"] else 1-g["producer"]) for j in range(10))


def changes(scores, flags, guard):
    out = {}
    for level in ("original","outputs","prompts","both"):
        changed = [g for g in scores if level in flags.get(g["trial_id"],())]
        ids = {g["trial_id"] for g in changed}
        check(all(g["valid"] and g["joint"]==g["start"] for g in changed),"invalid loss")
        revised = [dict(g,doc=None if g["trial_id"] in ids else g["joint"]) for g in scores]
        base = by_condition(scores,"joint",guard)
        out[level] = {}
        for view,row in by_condition(revised,"doc",guard).items():
            exposures = [g for g in changed if g["view"]==view]
            loss = sum(mass(g) for g in exposures)
            check(row["kept_mass"]+loss==base[view]["kept_mass"] and
                  row["repaired_mass"]==base[view]["repaired_mass"],"exposure discrepancy")
            items = ("rows","working_mass","faulty_mass","kept_mass","repaired_mass")
            out[level][view] = dict({k:row[k] for k in items},exposed=len(exposures))
        a,b = out[level]["raw"],out[level]["masked"]
        check(a["working_mass"]==1000 and b["working_mass"]==200,"mass")
        out[level]["raw_minus_masked_per_thousand"] = a["kept_mass"]-5*b["kept_mass"]
    return out


def result():
    data = json.loads(REPORT.read_bytes())["trials"]
    docs = json.loads(SUMMARY.read_bytes())
    files = {k:file_counts(r["examples"]) for k,r in docs["records"].items()}
    flags = {}
    for key,row in data.items():
        if "file" not in row:
            continue
        c = files[row["file"]]
        if c["affected"]:
            tags = {k for k,name in (("outputs","call_errors"),("prompts","prompt_errors")) if c[name]}
            check(tags and row["matched"]==row["start"],"bad example assignment")
            flags[key] = tags | {"both"}
    check(set(flags)=={t for m in docs["by_wave"].values() for t in m["trials"]},"exposure list")
    output = {}
    for series,name,field in (("transfer","grades","profiles"),("clarify","results","models")):
        path = f"{series}/{name}.json.gz"
        raw = (ROOT/path).read_bytes()
        check(digest(raw)==PINS[path],"grade drift")
        for k,model in json.loads(gzip.decompress(raw))[field].items():
            wave = series+"_"+k
            scores = [g for g in model if g["mode"]=="edit"] if series=="transfer" else model["tickets"]
            check({g["trial_id"] for g in scores}=={t for t,r in data.items() if r["wave"]==wave},"roster")
            if series=="transfer":
                output[wave] = {label:changes(scores,flags,guard)
                                for label,guard in (("guarded",True),("strict",False))}
            else:
                trials = [g for g in scores if g["trial_id"] in flags]
                output[wave] = dict(assigned=len(scores),exposed=len(trials),
                                    otherwise_satisfied=sum(g["joint"]==g["confirmation"] for g in trials))
    return output


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    r = result()
    if p.parse_args().write:
        OUT.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    check(dump(r)==dump(json.loads(OUT.read_bytes())),"example sensitivity drift")
    for k,x in r.items():
        if k.startswith("transfer"):
            for a,t in x.items():
                print(k,a,[(v,d["raw"]["kept_mass"],d["masked"]["kept_mass"],d["raw_minus_masked_per_thousand"])
                           for v,d in t.items()])
        else:
            print(k,x)
