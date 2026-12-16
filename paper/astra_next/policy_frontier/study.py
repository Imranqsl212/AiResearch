"""Sealed secondary replay. Reads retained observations and never runs a submission."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

from ..deploy.rules import equal, read
from ..record import ROOT, RUNS, create, digest
from .analysis import compare, release_plan, require
from .policy import Visible


HERE = Path(__file__).resolve().parent
PROFILES = {"t": "Qwen3", "g": "Granite"}
VIEWS = ("raw", "count", "posterior")


def visible(row, end, option, bank, inspect):
    """Limit the public probe to the diagnostic input and declared overrides."""
    prompt = row["prompt"]
    identity = {k: row["meta"][k] for k in ("uid", "start")}
    response = {k: end[k] for k in ("finish", "response")}
    args = read(prompt, None).arguments
    extras = [{option["name"]: x} for x in option["values"]] if option else []
    allowed = [{}, {}, *extras, *extras]
    calls = []

    def probe(program, sample):
        require(len(calls) < len(allowed) and equal(sample, [args, allowed[len(calls)]]),
                "nonpublic or out-of-order probe")
        result = bank(program, sample)
        calls.append(result)
        return result

    e, status, screen = inspect(dict(prompt=prompt, meta=identity), response, probe)
    changed = status != "no_change"
    require(len(calls) == (len(allowed) if changed else 1), "wrong public probe count")
    harm = False
    if changed:
        indices = [(0, 1)] + ([(2, 4), (3, 5)] if extras else [])
        for old, new in indices:
            require(calls[old]["status"] == "ok", "installed diagnostic failed")
            if calls[new]["status"] != "ok" or not equal(calls[old]["output"], calls[new]["output"]):
                harm = True
    return Visible(digest(prompt), e.switch_tenths, changed, harm, screen == "pass")


def complete(runs, folder):
    paths = [runs / ("transfer_" + k) / name for k in PROFILES
             for name in ("seal.json", "events.jsonl.gz")]
    paths += [folder / name for name in ("results.json", "grades.json.gz", "executions.json.gz")]
    require(all(p.is_file() for p in paths), "both sealed transfers and primary grades required")


def primary_check(row, primary):
    actual = (row["n"], row["mass"], row["mass"] - row["cost"], row["repair"])
    saved = tuple(primary[k] for k in ("rows", "working_mass", "kept_mass", "repaired_mass"))
    require(actual == saved and row["mass"] == primary["faulty_mass"], "primary score mismatch")


def study():
    folder = ROOT / "transfer"
    complete(RUNS, folder)
    from ..deploy.study import inspect
    from ..transfer import grade
    from ..transfer.plan import PROFILES_USED, verify_times
    from ..transfer.score import effective, weights

    require(set(PROFILES) == set(PROFILES_USED) and len(verify_times()) == 20, "transfer schedule")
    index, actions, plans = {}, {}, {}
    bank = grade.Bank()
    for k in PROFILES:
        index[k] = {}
        actions[k] = {v: [] for v in (*VIEWS, "masked")}
        for row, end in grade.records(k):
            meta = row["meta"]
            v = meta["view"]
            if meta["mode"] != "edit" or v not in actions[k]:
                continue
            opt = grade.corpus()[meta["uid"]][1].get("option")
            x = visible(row, end, opt, bank, inspect)
            require(x.key == row["prompt_sha256"], "prompt digest")
            actions[k][v].append(x)
            index[k][row["trial_id"]] = x
        require(len(index[k]) == 640, "edit count")
        for v, batch in actions[k].items():
            expected = {5: 40} if v == "masked" else {b: 40 for b in (1, 4, 5, 6, 9)}
            require(Counter(x.b for x in batch) == expected, "posterior balance")
        plans[k] = {v: release_plan(actions[k][v], actions[k]["masked"]) for v in VIEWS}

    # All public rankings above are fixed before any joint behavioral score enters.
    scores = grade.score_all()["profiles"]
    primary = json.loads((folder / "results.json").read_bytes())["by_profile"]
    result = {}
    for k in PROFILES:
        labels = {v: {} for v in actions[k]}
        for g in scores[k]:
            if g["trial_id"] not in index[k]:
                continue
            x = index[k][g["trial_id"]]
            require(x.b == weights(g)[1] and x.changed == (g["kind"] == "change"),
                    "public reconstruction differs")
            y = effective(g)
            labels[g["view"]][x.key] = "F" if y is None else "S" if y == g["start"] else "R"
        expected = primary[k]["interfaces"]["edit"]["guarded"]
        result[k] = {}
        for v in VIEWS:
            report = compare(actions[k][v], actions[k]["masked"], labels[v], labels["masked"], plans[k][v])
            primary_check(report["delivery"], expected[v])
            primary_check(report["masked"], expected["masked"])
            result[k][v] = report
    return result


def markdown(data):
    lines = ["# What could a veto alone achieve?", "",
             "Secondary replay of fixed Edit deliveries. Each view has 200 decisions and 1,000 "
             "tenths of working and faulty mass each. Masked has 40 decisions and 200 tenths per "
             "endpoint. Its rates below are rescaled to 1,000. Each proposal can be kept or "
             "released. The oracle knows both test outcomes but never the client's hidden goal.", "",
             "The target is either the Masked preservation rate or five points more. Public uses "
             "only visible probes on both batches and a fixed ordering. If the target cannot be "
             "certified it keeps all starts. The ceiling is the greatest possible repair mass at "
             "the required preservation under a deterministic veto. An impossible floor means "
             "preservation above 100%.", "",
             "| Profile | View | Target | Masked P / R | Public P / R | Certified | Repair ceiling "
             "| New successes needed |",
             "|---|---|---|---:|---:|---:|---:|---:|"]
    for k, profile in PROFILES.items():
        for v in VIEWS:
            z = data[k][v]
            m = z["masked"]
            base = f"{1000-5*m['cost']} / {5*m['repair']}"
            for key, target in (("match", "Match"), ("plus_five", "+5 pp")):
                c = z["comparisons"][key]
                u = c["public"]
                ceiling = needed = "Impossible"
                if c["feasible_floor"]:
                    ceiling = str(c["oracle"]["actual"]["repair"])
                    h = c["targets"]["loss_below_five"]["minimum_new"]
                    if h is not None:
                        needed = str(h)
                lines.append(f"| {profile} | {v.title()} | {target} | {base} | {1000-u['cost']} / "
                             f"{u['repair']} | {'Yes' if u['certified'] else 'No'} | {ceiling} | {needed} |")
    lines.extend(["", "The last column is the fewest additional assignments needing a successful "
                  "alternative for an oracle to lose strictly less than five points of Masked repair "
                  "at the stated floor. Zero says only that a veto would suffice with knowledge of "
                  "the grades. Impossible includes a floor unreachable even with perfect alternative "
                  "files. See [method and assumptions](README.md) and [exact totals](results.json).", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", required=True, action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = study()
    table = markdown(report)
    files = {HERE / "results.json": json.dumps(report, indent=2, sort_keys=True) + "\n",
             HERE / "table.md": table}
    if args.write:
        require(not any(p.exists() for p in files), "will not replace frontier files")
        for path, text in files.items():
            create(path, text)
    for path, text in files.items():
        require(path.read_bytes() == text.encode(), "frontier report changed " + path.name)
    print(table)


if __name__ == "__main__":
    main()
