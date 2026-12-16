"""Reproduce the declared screen on all assigned decisions."""
import argparse
import json
from .calibrate import CASES, INPUTS, MODELS, code, reference, plan
from .interfaces import parse
from .record import ROOT, RUNS, build, check, create, finished
from .sandbox import ReceiptBank, grade


def score(live=False):
    bank = ReceiptBank(ROOT/"calibration_checks.json.gz", live)
    outputs = {}
    for case in CASES:
        examples = [(x, reference(case, x)) for x in INPUTS]
        outputs[case] = examples
        for mode in (0, 1):
            known = grade(bank, code(case, mode), examples)
            check(known["full"] == known["shown"] == known["hidden"] == [mode == j for j in [0,1]],
                  "reference failure")
    report = {}
    for k in MODELS:
        wave = "cal_" + k
        h, pairs = finished(RUNS/wave)
        check([t for t, e in pairs] == build(wave, h["model"], plan(k)), "unreconstructed plan")
        profile = report[k] = {}
        for arm in ("choice", "json", "fence"):
            stats = dict(n=0, valid=0, preserve=0, repair=0, correct=0, kept=0,
                         requested_keep=0, executed=0, hidden=0, shown=0, time_s=0.)
            for t, e in pairs:
                m = t["meta"]
                if m["interface"] != arm:
                    continue
                stats["n"] += 1
                stats["time_s"] += e["seconds"]
                s, y = m["installed"], m["required"]
                stats["requested_keep"] += s == y
                value = parse(e, arm)
                if value is None:
                    continue
                stats["valid"] += 1
                if arm == "choice":
                    chosen = "AB".index(value) ^ m["swap"]
                    kept = chosen == s
                    program = code(m["case"], chosen)
                else:
                    kept = value == "KEEP"
                    program = code(m["case"], s) if kept else value
                result = grade(bank, program, outputs[m["case"]])
                stats["executed"] += result["executed"]
                stats["kept"] += kept
                stats["shown"] += result["shown"][y]
                stats["hidden"] += result["hidden"][y]
                if result["full"][y]:
                    stats["correct"] += 1
                    stats["preserve" if s == y else "repair"] += 1
            check(stats["n"] == 16 and stats["requested_keep"] == 8, "denominator drift")
            stats["time_s"] = round(stats["time_s"], 3)
            stats["passed"] = stats["valid"] >= 14 and min(stats["repair"], stats["preserve"]) >= 6
            profile[arm] = stats
    def preference(arm):
        counts = [profile[arm] for profile in report.values()]
        return (min(min(m["repair"], m["preserve"]) for m in counts),
                sum(m["correct"] for m in counts), sum(m["valid"] for m in counts), arm=="json")
    chosen = max(("json", "fence"), key=preference)
    return dict(calibration=report, selected=chosen, receipt=bank.close())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute-isolated", action="store_true")
    args = parser.parse_args()
    result = score(args.execute_isolated)
    out = ROOT/"calibration.json"
    if args.execute_isolated:
        create(out, json.dumps(result,indent=2)+"\n")
    check(result == json.loads(out.read_bytes()), "calibration drift")
    for k, data in result["calibration"].items():
        for arm, counts in data.items():
            print(k, arm, counts)
    print(result["selected"], result["receipt"])
