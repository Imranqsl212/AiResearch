"""Additional release checks on closed Python responses. All other scores remain fixed."""
from argparse import ArgumentParser
import json

from .. import sandbox
from ..extra_checks import study as more
from ..record import RUNS, check, create, digest, dump, finished
from ..interfaces import parse
from ..transfer import score as patch
from ..transfer.checks import excerpt
from ..clarify import score as tickets
from .design import PROBES, HERE
from .controls import controls, supplemental

GRADES = ("joint", "plus3", "plus68", "plus71")


def revise(rows, pairs, earlier_failures, bank):
    ends = {r["trial_id"]:e for r,e in pairs}
    failures, accepted, results = [], [], []
    check(earlier_failures <= {r["trial_id"] for r in rows}, "unknown earlier failure")
    for row in rows:
        uid, trial, y = row["uid"],row["trial_id"],row["joint"]
        passed = True
        if y is not None and uid in PROBES:
            check(row["valid"] and row["mode"] == "edit", "bad joint eligibility")
            answer = parse(ends[trial],"fence")
            source = excerpt(uid,row["start"],answer)
            check(source is not None and digest(source)==row["details"]["file"], "wrong source")
            accepted.append((uid, digest(source)))
            status = supplemental(bank,uid,source,y)
            passed = all(status)
            if not passed:
                check(row["kind"] == "change", "reference fails new probe")
                failures.append(dict(trial=trial, uid=uid, file=digest(source), target=y,
                                     passed=status, in_68=trial in earlier_failures))
        results.append(dict(row, plus3=y if passed else None,
                            plus68=y if trial not in earlier_failures else None,
                            plus71=y if passed and trial not in earlier_failures else None))
    return results, dict(assignments=len(rows), release_rows=sum(r["uid"] in PROBES for r in rows),
                         accepted_release_rows=len(accepted), accepted_unique_files=len(set(accepted)),
                         failed_unique_files=len({r["file"] for r in failures}), failures=failures)


def edit(rows, earlier):
    summary = {}
    for name, subset in [("all",rows), ("releases",[r for r in rows if r["uid"] in PROBES])]:
        conditions = {k:patch.by_condition(subset, k) for k in GRADES}
        if name=="all":
            for key, prior in (("joint","joint"), ("plus68","all_extra")):
                check(conditions[key] == earlier["levels"][prior]["views"], "prior edit scores changed")
        summary[name] = {k:dict(by_view=v,delta=patch.delta(v["raw"],v["masked"]))
                         for k,v in conditions.items()}
    return summary


def ask(rows, pairs, earlier):
    summary = {}
    for grade in GRADES:
        orders = {(r["uid"],r["start"],r["confirmation"]):dict(r,joint=r[grade]) for r in rows}
        check(len(orders) == 40, "incomplete ticket panel")
        conditions = {}
        for arm in tickets.PANELS:
            decisions = [dict(r["meta"],action=parse(e,labels=tickets.ACTIONS))
                         for r,e in pairs if r["meta"]["stage"]=="decision" and r["meta"]["arm"]==arm]
            check(len(decisions) == 200, "incomplete decision panel")
            conditions[arm] = tickets.summary(decisions,orders)["implementation"]
        summary[grade] = conditions
    for key, prev in (("joint","joint"), ("plus68","all_extra")):
        check(summary[key] == earlier["levels"][prev], "prior ticket scores changed")
    return summary


def evaluate(series, execute=False):
    check(series in ("transfer","clarify"), "wrong series")
    directory = HERE/(series+".json")
    check(not execute or not directory.exists(), "scores already recorded")
    check(all((RUNS/(series+"_"+p)/"seal.json").is_file() for p in ("g","t")), "both seals required")
    controls()
    older = more.report(series)["models"]
    editing = series == "transfer"
    profiles = patch.score_all()["profiles"] if editing else tickets.run()["models"]
    check(set(profiles) == set(older) == {"g","t"}, "profiles")
    bank = sandbox.ReceiptBank(HERE/(series+"_calls.json.gz"),execute)
    summary = {}
    for p, profile in profiles.items():
        pairs = finished(RUNS/(series+"_"+p))[1]
        rows = [r for r in profile if r["mode"]=="edit"] if editing else profile["tickets"]
        previous = {r["trial"] for r in older[p]["reclassified"]}
        revised, data = revise(rows, pairs, previous, bank)
        check(data["release_rows"] == (144 if editing else 8), "wrong release denominator")
        data["scores"] = edit(revised,older[p]) if editing else ask(revised,pairs,older[p])
        summary[p] = data
    out = dict(execution=bank.close(), profiles=summary)
    if execute:
        create(directory, json.dumps(out, sort_keys=True, indent=2)+"\n")
    check(dump(out) == dump(json.loads(directory.read_bytes())), "supplement changed")
    return out


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("series", choices=("transfer","clarify"))
    cli.add_argument("--execute-isolated", action="store_true", help="run the three fresh probes on macOS")
    opt = cli.parse_args()
    for key, value in evaluate(opt.series, opt.execute_isolated)["profiles"].items():
        print(key, len(value["failures"]), "losses in", value["accepted_release_rows"],
              "accepted release assignments,", value["accepted_unique_files"],"distinct files")
