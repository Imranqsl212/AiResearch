"""Check site weights, subset counts and release proxies independently of analysis.selection."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import comb
import re

from . import behavior
from .combined import prompts, RESULT, SERIES

DENOM = dict(one=1,two=1,delta=40,evidence=1,direct=1,exact=2)


def profile(rec):
    assert len(rec)==10
    trials = {(r["option"],r["arm"]):r for r in rec}
    assert len(trials)==10
    def success(arms):
        return int(all(r["target"]==r["action"] for r in rec if r["arm"] in arms))
    def cards(arm):
        strings = {re.search(r"Cards: ([HF]{10})\.", r["prompt"])[1] for r in rec if r["arm"]==arm}
        s, = strings
        return s
    collisions = delta = 0
    for side in ("old","new"):
        hi,lo,mask = (trials[side,t] for t in ("high","low","mask"))
        collisions += hi["raw"] == lo["raw"]
        for r in (hi,lo):
            prob = {r["target"]:9,"X":0}
            delta += prob.get(r["action"],1) - 5*(mask["action"]!="X")
    return dict(high=cards("high"),low=cards("low"),exact=collisions,delta=delta,
                evidence=success(("high","low")),direct=success(("change","keep")),
                one=int(collisions==0),two=int(collisions<2))


def verify_weights(table, scores):
    n = len(scores)
    codes = {uid:(s["low"],s["high"]) for uid,s in scores.items()}
    count = Counter(codes.values())
    mult = Counter(str(x) for x in count.values())
    assert table["sites"]==n and table["keys"]==len(count) and table["multiplicity"]==mult
    for k,d in DENOM.items():
        assert table["totals"][k] == sum(scores[i][k] for i in scores)
        for i in scores:
            assert table["delete"][i][k]==sum(r[k] for k2,r in scores.items() if i!=k2)
        full = sum(Fraction(s[k],n*d) for s in scores.values())
        balanced = sum(Fraction(s[k],len(count)*count[codes[uid]]*d) for uid,s in scores.items())
        assert table["per_key"][k]==str(balanced) and table["per_site"][k]==str(full)


def ways(values,n):
    """Use category multiplicities, without constructing individual subsets."""
    m = Counter(values)
    assert set(m) <= {-1,0,1}
    counts = Counter()
    for plus in range(m[1]+1):
        for minus in range(m[-1]+1):
            ties = n-plus-minus
            if 0<=ties<=m[0]:
                counts[str(plus-minus)] += comb(m[1],plus)*comb(m[-1],minus)*comb(m[0],ties)
    return dict(counts)


def verify():
    totals = json.loads((RESULT/"selection.json").read_bytes())
    expected = behavior.indexed("selection","series","case")
    cases = json.loads((behavior.BASE/"release_expansion/cases.json").read_bytes())
    receipts = json.loads((behavior.BASE/"source_patch/receipts.json").read_bytes())
    traces = json.loads((behavior.BASE/"runtime_pairs/calls.json").read_bytes())["records"]
    tests,_,_ = behavior.check_lookups(traces,{c["project"]:c for c in cases},receipts)
    passed,selected = {},defaultdict(dict)
    for code in SERIES:
        by_case = defaultdict(list)
        for r in prompts(code):
            by_case[r["uid"]].append(r)
        passed[code] = {}
        scores = {}
        for uid,group in by_case.items():
            name = group[0]["name"]
            result = scores[uid] = profile(group)
            assert expected.pop((code,uid))==dict(series=code,case=uid,project=name,
                                                   **{k:str(v) for k,v in result.items()})
            passed[code][name] = result["direct"]
            if name not in traces:
                continue
            b = group[0]["base"]
            picked = {"invalid" if r["action"]=="X" else b if r["action"]==b else b+"_patch"
                      for r in group if r["arm"]=="change"}
            selected[code][name] = picked,b
            selected["keep"][name] = {b},b
            selected["switch"][name] = {b+"_patch"},b
        verify_weights(totals["deck"][code],scores)
    assert not expected
    events = defaultdict(dict)
    for policy,sites in selected.items():
        for name,(files,base) in sites.items():
            for idx in (0,1):
                status,marks,tag = tests[name,base,idx]
                if status in ("same","different"):
                    matches = all(marks[file] for file in files)
                    right = files=={base+"_patch"}
                    events[policy][name,idx] = matches,matches and right
    observed = {p for p,i in events["keep"]}
    sample = set(traces)
    panel = totals["control"]
    assert panel["missing"]==sorted(sample-observed)
    for arm,group in (("all",set(passed[SERIES[0]])),("attempted",sample),
                      ("returning",observed),("excluded",sample-observed)):
        actual = {c:sum(r[k] for k in group) for c,r in passed.items()}
        assert panel["marks"][arm]==dict(n=len(group),counts=actual)
    for code in ("release_t","release_m"):
        difference = {k:passed["pick"+code][k]-passed[code][k] for k in traces}
        assert panel["subsets"][code]==dict(advantage=difference,counts=ways(difference.values(),len(observed)))
    reports = totals["proxy"]
    assert reports["delete"].keys() == observed
    for omit,result in [(None,reports["full"]),*reports["delete"].items()]:
        sites = observed-{omit}
        assert result["suites"]==len(sites) and set(result["results"])==set(events)
        for policy,decisions in events.items():
            rows = [x for x in decisions if x[0]!=omit]
            assert result["inputs"]==len(rows)
            for j,key in enumerate(("matched","intended")):
                failures = {x for x in rows if not decisions[x][j]}
                assert result["results"][policy][key]==dict(inputs=len(rows)-len(failures),
                    suites=len(sites-{p for p,i in failures}))
    print("Verified deck weights, deletions, selection and all release-proxy scores from receipts.")


if __name__=="__main__":
    verify()
