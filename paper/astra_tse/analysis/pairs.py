"""Exact paired outcomes and reply-only ceilings on the saved transcripts."""
from collections import Counter
from fractions import Fraction

from .archive import COMPLETE, INVALID, PARTIAL, check, read

ARMS = {"direct": ("keep","change"), "evidence": ("high","low")}
STATES = ("both","opposite","same","invalid")


def value(reply, secondary=False):
    return reply.recovered if secondary else reply.value


def relation(x, y, target):
    """Two targets are complementary. 'Opposite' means both decisions are wrong."""
    if INVALID in (x,y):
        return "invalid"
    check(x in (0,1) and y in (0,1) and target in (0,1), "not binary")
    if x == y:
        return "same"
    return "both" if x == target else "opposite"


def pair(block, flip, task, secondary=False):
    first, second = ARMS[task]
    target = block.target(first)
    check(block.target(second) == 1-target, "targets must differ")
    a,b = (block.answers[flip,arm] for arm in (first,second))
    x,y = value(a,secondary),value(b,secondary)
    status = relation(x,y,target)
    same_text = int(a.raw == b.raw)
    check(not same_text or x == y, "decoder reads the changing field")
    hit1,hit2 = int(x == target),int(y == 1-target)
    c = Counter({k:int(k == status) for k in STATES})
    c.update(pairs=1, hits=hit1+hit2, valid=int(x!=INVALID)+int(y!=INVALID),
             exact=same_text, first=hit1, second=hit2,
             same_tokens=int(a.tokens == b.tokens),
             length_stops=int(a.end == "length")+int(b.end == "length"),
             a_answers=int(x == flip)+int(y == flip),
             preserves=int(x == block.start)+int(y == block.start),
             follows=int(x == block.shown)+int(y == block.shown))
    if task == "evidence":
        masked = block.answers[flip,"mask"]
        m = value(masked,secondary)
        # Each raw assignment represents the ten equiprobable card draws.
        c.update(mask_valid=int(m!=INVALID), constant=int(x == y == m and m != INVALID),
                 same_as_mask=int(x == m and m != INVALID)+int(y == m and m != INVALID),
                 same_text_mask=int(a.raw == b.raw == masked.raw))
    return c


def counts(block, task, secondary=False):
    left,right = (pair(block,f,task,secondary) for f in (0,1))
    c = left.copy()
    c.update(right)
    c.update(projects=1, passed=int(c["both"] == 2), both_once=int(c["both"] == 1),
             no_collision=int(c["exact"] == 0), two_collisions=int(c["exact"] == 2),
             one_collision=int(c["exact"] == 1))
    for arm in ARMS[task]:
        a,b = (value(block.answers[f,arm],secondary) for f in (0,1))
        c["consistent"] += int(a == b and a != INVALID)
    return c


def pool(items):
    result = Counter()
    for item in items:
        result.update(item)
    return result


def percent(numerator,denominator):
    check(denominator > 0, "empty denominator")
    return round(float(Fraction(numerator*100, denominator)), 6)


def summarize(items, task):
    """Keep exact masses as integers. Percentage summaries are for display."""
    c = pool(items)
    n = c["projects"]
    check(c["pairs"] == 2*n and n > 0 and sum(c[k] for k in STATES) == 2*n, "pair partition")
    check(c["two_collisions"] + c["one_collision"] + c["no_collision"] == n, "context partition")
    check(c["passed"] <= c["no_collision"] and c["both"] <= 2*n-c["exact"], "joint bound")
    check(c["hits"] == c["first"] + c["second"] <= 4*n-c["exact"], "individual bound")
    if not c["invalid"]:
        check(c["hits"] == 2*c["both"] + c["same"], "valid response identity")
    c["max_hits"] = 4*n - c["exact"]
    c["invalid_answers"] = 4*n-c["valid"]
    # Independent fresh decoder draws can split an identical pair with probability at most 1/4.
    c["max_joint_iid_sixteenths"] = 16*c["no_collision"]+4*c["one_collision"]+c["two_collisions"]
    if task == "direct":
        c["gate"] = int(min(c["first"],c["second"])*2 >= 3*n)
    else:
        c["raw_mass"] = c["valid"]+8*c["hits"]
        c["mask_mass"] = 10*c["mask_valid"]
        c["ceiling_mass"] = 36*n - 8*c["exact"]
        c["coverage"] = 5*(c["valid"]-2*c["mask_valid"])
        c["alignment"] = 4*(2*c["hits"]-c["valid"])
        c["difference"] = c["raw_mass"] - c["mask_mass"]
        check(c["raw_mass"] <= c["ceiling_mass"] and
              c["difference"] == c["coverage"]+c["alignment"], "expected accuracy")
        if not c["invalid"]:
            check(c["raw_mass"] == 20*n+8*(c["both"]-c["opposite"]), "net orientation")
        for k in ("raw_mass","mask_mass","ceiling_mass","difference","coverage","alignment"):
            c[k+"_pp"] = percent(c[k],40*n)
    return dict(c)


def panel(blocks, secondary=False):
    ids = sorted(blocks)
    rows = {i:{name:dict(counts(blocks[i],name,secondary)) for name in ARMS} for i in ids}
    passing = [i for i in ids if rows[i]["direct"]["passed"]]
    def view(group):
        return {name:summarize([rows[i][name] for i in group],name) for name in ARMS}
    return dict(rows=rows,all=view(ids),given_direct=view(passing) if passing else None)


def reconcile(reports):
    """Require agreement with all original installation outcomes and all complete panels."""
    archived = read("binding/results.json")
    closure = read("binding/closure.json")["release_c"]
    sensitivity = read("binding_sensitivity/results.json")["subsets"]["all"]["profiles"]
    diagnostics = read("binding/diagnostics.json")["waves"]
    for key in COMPLETE+(PARTIAL,):
        report = reports[key]
        earlier = closure["projects"] if key == PARTIAL else archived[key]["rows"]
        check(len(earlier) == len(report["rows"]), "missing project "+key)
        for original in earlier:
            uid,ref = original["case"],original["counts"]
            d,e = [report["rows"][uid][name] for name in ARMS]
            check((d["first"],d["second"],d["both"],d["passed"],d["exact"],e["both"],e["passed"]) ==
                  tuple(ref[k] for k in ("keep","change","both","both_labels","collision",
                                         "optimal","reversal")), "per-project mismatch "+uid)
            check(e["valid"] + 8*e["hits"] == ref["raw_preserve"]+ref["raw_repair"]
                  and 10*e["mask_valid"] == ref["masked_preserve"]+ref["masked_repair"],
                  "mass mismatch "+uid)
        if key == PARTIAL:
            continue
        d,e = (report["all"][name] for name in ARMS)
        aux = diagnostics[key]
        check((e["hits"],e["valid"],e["mask_valid"]) ==
              tuple(aux[x] for x in ("raw_optimal","raw_valid","masked_valid")), "coverage "+key)
        check(bool(d["gate"]) == archived[key]["explicit_gate"], "control "+key)
        for rule in (["structured"] if key.startswith("pick") else ["strict","recovered"]):
            a = sensitivity[rule+"_"+key[-1]]
            mode = key if rule != "recovered" else key+"_read"
            d,e = (reports[mode]["all"][name] for name in ARMS)
            check((d["passed"],d["first"],d["second"],d["both"],e["passed"]) ==
                  tuple(a["counts"][k] for k in ("all_four","keep","change","both","reversal")),
                  "alternative scorer "+mode)
            check(round(e["difference_pp"],4) == a["gain_pp"], "accuracy "+mode)
