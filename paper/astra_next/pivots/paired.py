"""Reconcile two readers of the two menus. Run after all four ledgers seal."""
from argparse import ArgumentParser
from fractions import Fraction
import json

from .design import HERE,ROSTERS
from .length import DETAIL
from .score import aggregate,FACTORS
from ..pivot_audit import design as audit_design,scored
from ..priors.score import score
from ..record import check,create,dump,finished,RUNS

TO_CHECK=dict(rows="n",invalid="invalid",valid="valid",model_correct="correct",
              model_perfect_16="perfect",blocks="blocks",cubes="cubes",
              perfect_8="perfect_cubes",above_six="above_six")


def agree(one,two,labels):
    for k,v in labels.items():
        check(one[k]==two[v],"recount "+k+" "+v)


def matched_old(report,other):
    # Both arm changes in the smaller menu must flip the optimum.
    for family,group in {"all":report["pooled"],**report["families"]}.items():
        raw=other["total"] if family=="all" else other["family"][family]
        agree(group["choices"],raw,dict(n="n",invalid="invalid",optimal="correct",
                                        keep="keep",follow="follow",select_a="A"))
        agree(group["physical"],raw,dict(n="blocks",all_four_optimal="perfect"))
        p=group["pairs"]
        c=other["edges"][family+"/arm/flip"]
        check((p["n"],p["both_optimal"],p["both_wrong"],p["invalid"],
               p["same_keep"]+p["same_change"],p["signed"])==
              (c["n"],c.get("both",0),c.get("reversed",0),c.get("invalid",0),
               c.get("same",0),float(Fraction(c["signed"]))),"old pairs")
        r=group["renaming"]
        c=other["edges"][family+"/rename/stable"]
        check((r["n"],r["invalid"],r["same_mode"],r["same_letter"])==
              (c["n"],c.get("invalid",0),c.get("same",0),c.get("different",0)),"old names")
    t=report["pooled"]["choices"]
    check(t["mean_loss_bounds"]+t["mean_regret_bounds"]==
          list(map(lambda v:float(Fraction(v)),other["mean_loss_regret_bounds"])),"loss bounds")


def matched_new(report,other):
    a=report["pooled"]
    agree(a,other["total"],dict(TO_CHECK,exceptions="min_errors"))
    for one,two in (("by_family","family"),("projects","project"),("constant_mode","favored")):
        check(report[one].keys()==other[two].keys(),"stratum keys")
        for k,row in report[one].items():
            agree(row,other[two][k],TO_CHECK)
    for one,two in (("responsive","responsive"),("constant_arm","constant")):
        agree(a,other["arms"][two],{one+"_rows":"n",one+"_correct":"correct"})
    for one,two in dict(keep="keep",A="A",fields="eight",producer="producer",signal="sign",constant="C").items():
        agree(a,other["baselines"][two],{one+"_correct":"correct",one+"_perfect_16":"perfect"})
    for family,row in {"all":a,**report["by_family"]}.items():
        for left,right in zip(FACTORS,audit_design.AXES,strict=True):
            for typ,sign in (("pivotal","flip"),("stable","stable")):
                prefix=left+"_"+typ+"_"
                tally=other["edges"][family+"/"+right+"/"+sign]
                check(row[prefix+"edges"]==tally["n"] and row[prefix+"one"]==
                      tally.get("first",0)+tally.get("second",0),"edge count")
                for suffix in ("both","reversed","same","different","invalid"):
                    check(row[prefix+suffix]==tally.get(suffix,0),"edge "+suffix)
        c=other["edges"][family+"/rename/stable"]
        check((row["renames"],row["rename_invalid"],row["same_physical"],row["changed_physical"])==
              (c["n"],c.get("invalid",0),c.get("same",0),c.get("different",0)),"new names")


def reconcile(sealed,old=None,new=None,effect=None):
    other=scored.audit(sealed)
    for k in "gt":
        first=score(k,sealed["priors_"+k][1])
        second=aggregate(sealed["pivot_"+k][1])
        matched_old(first,other["priors_"+k])
        matched_new(second,other["pivot_"+k])
        if old is not None and new is not None:
            check(old[k]==first and new[k]==second,"saved score disagreement")
        if effect is not None:
            bounds=effect[k]["bounds"]
            strata={}
            for cue in ("byte","plain","byte+plain"):
                projects=sorted(u for u,row in bounds[cue]["projects"].items() if row["all_equal"]==12)
                check(len(projects)==(6 if cue=="plain" else 2),"length subset")
                sums={field:sum(second["projects"][u][field] for u in projects) for field in TO_CHECK}
                strata[cue]=dict(projects=projects,**sums)
            other["pivot_"+k]["equal_length_subsets"]=strata
    return other


def compare(write=False):
    waves={w:finished((RUNS if w.startswith("priors_") else ROSTERS)/w) for w in audit_design.PINS}
    data=reconcile(waves,*(json.loads(p.read_bytes()) for p in
                            (HERE.parent/"priors/results.json",HERE/"results.json",HERE/DETAIL)))
    path=HERE.parent/"pivot_audit/results.json"
    raw=(dump(data)+"\n").encode()
    if write:
        create(path,raw)
    check(path.read_bytes()==raw,"audit result disagreement")
    for k in "gt":
        print(k,"equal byte and token counts",data["pivot_"+k]["equal_length_subsets"]["byte+plain"])


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    compare(**vars(parser.parse_args()))
