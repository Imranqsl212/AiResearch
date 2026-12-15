"""Verification of the fresh factorial control, before intervention data."""
import argparse
import json
from .interfaces import parse
from .record import RUNS, ROOT, build, check, create, finished
from .sandbox import grade, ReceiptBank
from .screen import plan, examples, code, ARMS, CASES


def paired(a, b):
    check(a.keys() == b.keys(), "mismatched conditions")
    return {kind: {str(x)+str(y): sum((int(a[k]), int(b[k])) == (x,y)
                                     for k in a if (k[1] == k[2]) == flag)
                   for x in (0,1) for y in (0,1)}
            for kind, flag in [("working", True), ("faulty", False)]}


def score(live=False):
    from .profiles import PROFILES
    bank = ReceiptBank(ROOT/"screen_checks.json.gz", live)
    scores = {}
    for case in CASES:
        for mode in (0, 1):
            known = grade(bank, code(case, mode), examples(case))
            check(known["full"] == known["hidden"] == known["shown"] == [mode==j for j in (0,1)],
                  "bad reference")
    for profile in PROFILES:
        wave = "screen_" + profile
        h, pairs = finished(RUNS/wave)
        check([t for t, e in pairs] == build(wave, h["model"], plan(profile)), "prompt drift")
        scores[profile] = {}
        matches = {}
        for arm in ARMS:
            stats = dict(n=0, valid=0, keep=0, executed=0, repair=0, preserve=0, shown=0, hidden=0, full=0)
            successes = matches[arm] = {}
            for t,e in pairs:
                m = t["meta"]
                if m["arm"] != arm:
                    continue
                stats["n"] += 1
                key = m["case"], m["installed"], m["required"]
                case, start, target = key
                check(key not in successes, "duplicate")
                successes[key] = False
                answer = parse(e, arm.split("-")[-1])
                if answer is None:
                    continue
                stats["valid"] += 1
                if arm == "choice":
                    chosen = "AB".index(answer) ^ m["swap"]
                    keep = start == chosen
                    program = code(case, chosen)
                else:
                    keep = answer == "KEEP"
                    program = code(case, start) if keep else answer
                stats["keep"] += keep
                result = grade(bank, program, examples(case))
                stats["executed"] += result["executed"]
                for name in ("shown", "hidden", "full"):
                    stats[name] += result[name][target]
                if result["full"][target]:
                    stats["preserve" if start == target else "repair"] += 1
                    successes[key] = True
            check(len(successes) == stats["n"] == 16 and sum(s==y for c,s,y in successes) == 8, "unbalanced")
            stats["passed"] = stats["valid"] >= 14 and min(stats["repair"], stats["preserve"]) >= 6
            scores[profile][arm] = stats
        scores[profile]["changes"] = {a+" -> "+b:paired(matches[a],matches[b]) for a,b in [
            ("letter-json","letter-fence"), ("words-json","words-fence"),
            ("letter-json","words-json"), ("letter-fence","words-fence")]}
    return dict(scores=scores, receipt=bank.close())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--execute-isolated", action="store_true")
    args = p.parse_args()
    result = score(args.execute_isolated)
    path = ROOT/"screen.json"
    if args.execute_isolated:
        create(path,json.dumps(result,indent=2)+"\n")
    check(json.loads(path.read_bytes()) == result,"screen drift")
    for k, arms in result["scores"].items():
        for arm in ARMS:
            print(k, arm, *[arms[arm][v] for v in ("valid","preserve","repair","keep","passed")])
    print(result["receipt"])
