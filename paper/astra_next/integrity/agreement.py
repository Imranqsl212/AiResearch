"""Compare the two reconstructions, including individual parsed decisions."""
import argparse
import json
import sys

from ..record import ROOT, RUNS, check, create, dump

METRICS = dict(n="n", valid="valid", keep="preserve", choose_a="choose_A",
               follow="follow", invert="invert", optimum="agree", eligible="decisive_n",
               expected_correct_numerator="expected_correct_tenths",
               expected_correct_denominator="expected_denominator")
VIEWS = {"code":"code_raw", "map":"map_raw", "flags":"code_flags"}
REPEATS = {"both-raw":"code_raw", "map-raw":"map_raw", "both-flags":"code_flags",
           "both-tie":"both_fair","map-tie":"map_fair"}


def read(name):
    return json.loads((ROOT/name).read_bytes())


def equal(a, b, path):
    check(dump(a) == dump(b), "Disagreement at " + path)
    if isinstance(a, dict):
        return sum(equal(v,b[k],path+"."+k) for k,v in a.items())
    if isinstance(a, list):
        return sum(equal(v,w,path) for v,w in zip(a,b,strict=True))
    return 1


def rates(a, b, path):
    # The primary scorer pools both tie presentations. The recount separates them.
    rows = b if isinstance(b,list) else [b]
    return equal(a, {k:sum(r[v] for r in rows) for k,v in METRICS.items()}, path)


def deck(a, b, path):
    compared = rates(a["overall"],b["overall"],path+".total")
    for i,j in [("by_count","by_matches"),("by_task","by_task"),("leave_one_out","leave_out")]:
        check(a[i].keys()==b[j].keys(),path+" grouping")
        for k,row in a[i].items():
            compared += rates(row,b[j][k],path+"."+i+"."+k)
    for i,j in [("copy_keeps","follow_preserves"),("copy_edits","follow_changes")]:
        compared += rates(a["by_action"][i],b[j],path+"."+i)
    compared += equal([a["contexts_beating_four_query_ceiling"],a["valid_distance_to_adaptive_four"],
                       a["valid_distance_to_fixed_four"]],
                      [b["blocks_over_40"],b["nearest_errors"]["adaptive"][4],
                       b["nearest_errors"]["static"][4]],path+".ceiling")
    def key(item):
        return (item["task"],item["start"],item["producer"])
    by_context = {key(item):item for item in b["contexts"]}
    check(len(a["blocks"])==len(b["contexts"])==len(by_context)==
          len({key(t) for t in a["blocks"]})==16,path+" contexts")
    for row in a["blocks"]:
        alt = by_context[key(row)]
        compared += equal([row["valid"],row["matched"],row["kept"],row["follow"],
                           row["fixed_errors"][:5],row["adaptive_errors"][:5]],
                          [alt["valid"],alt["agree"],alt["preserve"],alt["follow"],
                           alt["nearest_errors"]["static"],alt["nearest_errors"]["adaptive"]],
                          path+"."+str(key(row)))
    return compared


def profile(a, b, path):
    check(set(a["decks"])==set(VIEWS) and set(b["views"])==set(VIEWS.values()),"view keys")
    compared = sum(deck(a["decks"][i],b["views"][j],path+"."+i) for i,j in VIEWS.items())
    for kind in ("both","map"):
        x,y = a["controls"][kind],b["controls"][kind]
        tag = path+"."+kind+"."
        compared += equal(x["recognize"],y["recognition"],tag+"recognize")
        compared += rates(x["tie"]["5"],list(y["tie"].values()),tag+"tie")
        for arm in ("current","other","tally","chance"):
            check(x[arm].keys()==y[arm].keys(),tag+arm+" keys")
            for k,row in x[arm].items():
                compared += rates(row,y[arm][k],tag+arm+"."+k)
    check(a["repeats"].keys()==REPEATS.keys(),path+" repeat keys")
    for i,j in REPEATS.items():
        x,y = a["repeats"][i],b["repeats"][j]
        compared += equal([x.get(k,0) for k in ("pairs","compared","disagree","incomplete")],
                          [y["n"],y["both_valid"],y["disagree_both_valid"],y["n"]-y["both_valid"]],
                          path+"."+i)
    return compared


def compare_rows(primary, second, wave):
    n = 0
    for a,b in zip(primary,second,strict=True):
        t = b.trial
        check((a["task"],a["start"],a["producer"])==t.context.identity, "context drift")
        check((a["kind"],a["arm"],a["row"])==t.slot,"slot drift")
        left = [a[k] for k in ("trial","prompt","matches","other","answer","valid","follows",
                               "keep","optimal","correct10","input_tokens")]
        right = [t.row["trial_id"],t.row["prompt_sha256"],t.count,t.other,b.choice,b.valid,
                 b.follows if b.valid else None, b.choice == t.context.labels[t.context.start],
                 b.agrees if t.count!=5 else None, (t.count if b.follows else 10-t.count) if b.valid else 0,
                 b.input_tokens]
        equal(left,right,wave+"."+a["trial"])
        n += 1
    check(n==3680,"wrong row count")
    return n


def screens():
    alt = read("recount_edges/screens.json")
    check(alt["assignments"]==336,"screen size")
    return {k:equal(read(k+".json"),alt[k],k) for k in ("calibration","screen")}


def panel():
    from ..panel_score import observations
    # The alternate reader has no import dependency on the original package.
    sys.path.insert(0,str(ROOT/"recount_panel"))
    try:
        from design import load_plans
        from receipts import read_sealed
    finally:
        sys.path.pop(0)
    alternate,hashes = read_sealed(load_plans(RUNS),RUNS)
    a,b = read("panel.json"),read("recount_panel/results.json")["profiles"]
    check(set(a)=={"g","q","t"} and set(b)==set(alternate)=={"panel_"+k for k in a},"profile keys")
    results = {}
    for k in sorted(a):
        name = "panel_"+k
        check(hashes[name]==b[name]["events_sha256"],"frozen responses")
        results[k] = dict(rows=compare_rows(observations(k),alternate[name],name),
                          summary_scalars=profile(a[k],b[name],name))
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--screens",action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    result = dict(screen_scalars=screens())
    if not args.screens:
        result["history"] = panel()
        dest = ROOT/"integrity/agreement.json"
        if args.write:
            create(dest,json.dumps(result,sort_keys=True,indent=2)+"\n")
        equal(result,json.loads(dest.read_bytes()),"saved cross-check")
    print(dump(result))


if __name__=="__main__":
    main()
