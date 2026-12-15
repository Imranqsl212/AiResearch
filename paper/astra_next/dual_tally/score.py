"""Two equivalent summaries by two complementary events, with exact scores."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from itertools import product

from ..interfaces import parse
from ..record import check, create, dump, finished
from ..transfer import plan as base
from ..usage.reader import regular
from . import design as d
from .bounds import bounds

RESULTS = d.HERE / "results.json"
# A-agreements, B-agreements, A-mismatches, B-mismatches.
ORDER = tuple(product(d.STATS,d.TARGETS))
OWNERS = {u: info["repository"].split("/")[0].lower() for u, (_, info) in base.corpus().items()}


def components(f, p, printed):
    """Each sum is four times a coefficient on the tenths scale."""
    check(len(f)==4 and all(type(v) is int and 0<=v<=10 for v in f), "reports")
    h = abs(p[0]-5)
    t = [1 if q>5 else -1 for q in p]
    a = [1 if q>5 else -1 for q in printed]
    check(len(t) == len(a) == 4 and set(zip(t,a)) == set(product((-1,1),repeat=2))
          and h and all(abs(q-5)==h for q in (*p,*printed)), "balanced contrasts")
    j = [x*y for x,y in zip(t,a)]
    bias, question, digit, joint = [sum(s*(y-5) for s,y in zip(sign,f))
                                     for sign in ([1]*4,t,a,j)]
    energy = dict(offset=bias**2, target=(question-4*h)**2, digit=digit**2, joint=joint**2)
    check(sum(energy.values()) == 4*sum((x-y)**2 for x,y in zip(f,p)), "excess decomposition")
    # A decoder with only the reports and their question labels can form this sum.
    qa = f[0]+10-f[1]+f[2]+10-f[3]
    check(qa == 20+t[0]*question and (qa-4*p[0])**2 == energy["target"], "pooling identity")
    return energy, qa


def measure(n, producer, f):
    """Record additive sufficient statistics for one quartet."""
    check(n in d.RATES and producer in d.TARGETS and len(f)==4 and
          all(x is None or type(x) is int and 0<=x<=10 for x in f), "invalid quartet")
    p = tuple(n if lab == producer else 10-n for _,lab in ORDER)
    digits = (n,n,10-n,10-n)
    out = Counter(quartets=1,valid=0,invalid=0,exact=0,copied=0,Brier100=0,
                  printed=0,correct=0,constant=0,both_sums=0,both_stable=0,
                  complete=0,pooled_half=0,pooled_exact=0,pooled_loss1600=0,
                  offset=0,target=0,digit=0,joint=0)
    for x,q,u in zip(f,p,digits):
        name = "aligned" if q == u else "opposed"
        out["valid"] += x is not None
        out["invalid"] += x is None
        out["exact"] += x == q
        out["copied"] += x == u
        out[name+"_valid"] += x is not None
        out[name+"_exact"] += x == q
        out[name+"_copied"] += x == u
        if x is not None:
            out["Brier100"] += q*(10-q)+(x-q)**2
    for kind, pairs in (("summary", ((0,2),(1,3))), ("question", ((0,1),(2,3)))):
        for i,k in pairs:
            valid = f[i] is not None and f[k] is not None
            out[kind+"_valid"] += valid
            out[kind+"_changed"] += valid and f[i]!=f[k]
            out[kind+"_complement"] += valid and f[i]+f[k]==10
    if None not in f:
        out["complete"] = 1
        out["printed"] = int(tuple(f) == digits)
        out["correct"] = int(tuple(f) == p)
        out["constant"] = int(len(set(f))==1)
        out["both_sums"] = int(out["question_complement"]==2)
        out["both_stable"] = int(out["summary_changed"]==0)
        energy, pooled = components(f,p,digits)
        out.update(energy)
        out["pooled_half"] = int(pooled==20)
        out["pooled_exact"] = int(pooled==4*p[0])
        out["pooled_loss1600"] = 16*n*(10-n)+energy["target"]
        check(4*out["Brier100"] - out["pooled_loss1600"] ==
              energy["offset"]+energy["digit"]+energy["joint"], "wrong gain")
    return out


def aggregate(rows):
    c = Counter()
    for row in rows:
        c.update(row)
    n = 4*c["quartets"]
    check(n and c["valid"]+c["invalid"] == n and c["exact"] <= c["valid"] and
          c["printed"]+c["correct"] <= c["complete"], "response count")
    total = c["Brier100"]
    return dict(c, Brier=str(F(total,100*c["valid"])) if c["valid"] else None,
                penalized=str(F(total+100*c["invalid"],100*n)),
                pooled=str(F(c["pooled_loss1600"],1600*c["complete"])) if c["complete"] else None)

def grouping(rows, axis):
    groups = sorted({key[axis] for key in rows})
    return {str(a): aggregate(v for key,v in rows.items() if key[axis]==a) for a in groups}


def sensitivity(projects):
    check(projects.keys() == OWNERS.keys() and len(set(OWNERS.values())) == 9, "projects")
    weighted, deleted = {}, {}
    for o in sorted(set(OWNERS.values())):
        for include, results in ((True,weighted),(False,deleted)):
            items = [x for uid,x in projects.items() if (o==OWNERS[uid])==include]
            a,b = (sum(x[key] for x in items) for key in ("printed","quartets"))
            results[o] = dict(printed=a,quartets=b,rate=str(F(a,b)))
    return dict(owners=weighted,omit_owner=deleted,
                equal_owner=str(sum(F(row["rate"]) for row in weighted.values())/len(weighted)))


def summarize(p,pairs):
    grid = {}
    for (row,end), planned in zip(pairs,d.rows(p),strict=True):
        check(end is not None and row["request_sha256"]==end["request_sha256"] and
              all(row[k]==v for k,v in planned.items()), "receipt alignment")
        m = row["meta"]
        producer = m["labels"][m["producer"]]
        key = m["uid"],m["start"],m["producer"],m["n"],producer
        tag = m["stat"],m["target"]
        answers = grid.setdefault(key,{})
        check(tag not in answers, "duplicate")
        report = parse(end,labels=d.LABELS)
        answers[tag] = None if report is None else int(report)
    check(len(grid)==160 and all(v.keys()==set(ORDER) for v in grid.values()), "incomplete grid")
    rows = {key: measure(key[3],key[4],tuple(g[slot] for slot in ORDER)) for key,g in grid.items()}
    result = aggregate(rows.values())
    focus = {k:result[k] for k in ("printed","correct")}
    focus["difference"] = focus["printed"]-focus["correct"]
    limits = bounds(pairs)
    prediction = 2*result["printed"]>result["quartets"]
    check(focus == limits["minimum"] == limits["maximum"] and
          result["invalid"] == limits["invalid"] and not limits["missing"] and
          prediction == limits["forced"] == limits["possible"], "full-data bounds")
    projects = grouping(rows,0)
    usage = dict(input_tokens=sum(e["input_tokens"] for _,e in pairs),
                 output_tokens=sum(e["output_tokens"] for _,e in pairs),
                 client_us=sum(round(e["seconds"]*1000000) for _,e in pairs),
                 context_limit=sum(e["input_tokens"]+e["output_tokens"]>=4096 for _,e in pairs),
                 length=sum(e["finish"]=="length" for _,e in pairs))
    return dict(all=result, projects=projects, rates=grouping(rows,3), producers=grouping(rows,4),
                primary=(p=="g"), majority=prediction, sensitivity=sensitivity(projects), usage=usage)


def report():
    from .run import admission, chronology
    paths = {p: d.ROSTERS / ("dual_" + p) for p in "gt"}
    for path in paths.values():
        regular(path / "seal.json")
        regular(path / "events.jsonl.gz")
    last = admission()
    profiles = {p: finished(path)[1] for p,path in paths.items()}
    check(chronology(profiles,last)==2*d.N, "incomplete paired schedule")
    return {p:summarize(p,pairs) for p,pairs in profiles.items()}


def score(write=False):
    result = report()
    body = (dump(result)+"\n").encode()
    if write:
        create(RESULTS,body)
    check(regular(RESULTS).read_bytes()==body, "different dual-tally scores")
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    for p,z in score(parser.parse_args().write).items():
        print(p,dump(z["all"]),dump(z["usage"]))
