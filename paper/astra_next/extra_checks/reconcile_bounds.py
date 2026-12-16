"""Compare a separate exhaustive enumeration with the analytic file bounds."""
import json
from .bounds import OUT
from .enumerate_rules import enumerate_rules
from ..record import check


def match(s, e):
    check(e["enumerated"]==dict(free=32768,syntax=8192,examples=64,both=16),"rule counts")
    check(sorted(e["files"])==sorted((v["uid"],v["start"],h) for h,v in s["files"].items()),
          "file roster")
    omitted = {name.lower():r for name,r in e["omit"].items()}
    check(e["repair_change"]==0 and len(omitted)==len(e["omit"]) and set(omitted)==set(s["owners"]),"scope")
    for k,c in e["counts"].items():
        check(c["assigned"]==c["assessed"]==s["assigned"][k] and
              c["optional"]==s["variable"][k],"assignment census")
    endpoints = 0
    def check_pair(x, pair, masks, rule, cell, removed):
        nonlocal endpoints
        for side,y,mask in zip(("min","max"),pair,masks,strict=True):
            check(x[side]["value"]==y,"different endpoint")
            excluded = {f[2] for j,f in enumerate(e["files"]) if (mask>>j)&1}
            check(mask>>len(e["files"])==0,"unknown file")
            check(all(not (rule in ("examples","both") and v["examples_fail"] and h not in excluded)
                      and not (rule in ("syntax","both") and v["relation"]=="same_syntax" and h in excluded)
                      for h,v in s["files"].items()),"ineligible witness")
            value = cell["specific_rules"]["original"]+sum(
                d for h,d in cell["delta_if_rejected"].items()
                if h in excluded and s["files"][h]["uid"] not in removed)
            check(value==y,"enumerated witness does not attain bound")
            endpoints += 1

    for policy,models in s["full"].items():
        for k,measures in models.items():
            name = "t-g" if k=="t_minus_g" else k
            for contrast,cell in measures.items():
                pair = contrast.replace("_","-")
                removed = set()
                check(cell["denominator"]==e["denominator"] and cell["repair_difference"]==0,
                      "full denominator or repair")
                for rule,r in cell["bounds"].items():
                    check_pair(r,e["bounds"][rule][policy][name][pair],e["witnesses"][rule][name][pair],rule,cell,removed)
                    if "any_joint_gain" in cell:
                        status = e["targets_both_tolerances"][rule][policy][name]
                        check((status!="none")==cell["any_joint_gain"][rule],"joint target")
                for rule,value in cell["specific_rules"].items():
                    key = rule.removesuffix("_only")
                    check(e["particular"][key][policy][name][pair]==value,"particular verdicts")
                check(e["per_response"][policy][name][pair]==
                      [cell["repeated_verdicts_relaxed"][side] for side in ("min","max")],"relaxation")
            if k=="t_minus_g":
                continue
            for owner,d in s["omit_owner"][policy][k].items():
                removed = set(s["owners"][owner])
                cell = dict(measures["raw_masked"],specific_rules=dict(original=d["original"]))
                o = omitted[owner]
                check(o["denominator"]==d["denominator"] and 100*d["rows"]==72*d["denominator"],"omission")
                for rule,field in (("free","bounds"),("examples","examples")):
                    check_pair(d[rule],o[field][policy][k],o["witnesses"][rule][k],rule,cell,removed)
    check(endpoints==256,"endpoint count")
    return endpoints


if __name__=="__main__":
    n = match(json.loads(OUT.read_bytes()),enumerate_rules())
    print(f"Enumerated 32,768 common rules. Matched {n} endpoints and witnesses, "
          "both margins, particular rules and response-level bounds.")
