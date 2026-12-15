"""Adapt the completed independent recount to the released score schema for exact comparison."""

from .contrasts import FACTORS
from .plans import WAVES, check, compact

KINDS = {"invalid": "malformed", "changed_other": "changed_alternative"}


def compare(expected, actual, location):
    if isinstance(expected, dict):
        check(isinstance(actual, dict) and actual.keys() == expected.keys(), location + " keys")
        for key, value in expected.items():
            compare(value, actual[key], f"{location}/{key}")
    else:
        check(compact(expected) == compact(actual), location)


def paired_report(pair):
    return dict(assigned=pair["n"], net_bounds=pair["bounds"],
                **{k: pair[k] for k in ("observed", "missing", "gain", "loss", "both", "neither")})


def lattice(table, policy):
    data = table[policy]
    cells = {cell: dict(n=d["n"], observed=d["observed"], missing=d["missing"],
                        passed=d[policy]["successes"], bounds=d[policy]["bounds"])
             for cell, d in table["cells"].items()}
    edges = {k.replace("-", "_"): paired_report(p)
             for k, p in data["pairs"].items() if k != "000-111"}
    main = {key: paired_report(value) for key, value in data["factors"].items()}
    interactions = {}
    if all(c["missing"] == 0 for c in cells.values()):
        for label, item in data["interactions"].items():
            free, _, fixed = label.partition("|")
            code = "".join("x" if bit in free.split("*") else fixed[-1] for bit in FACTORS)
            lo, hi = item["bounds"]
            check(lo == hi, label + " unresolved")
            interactions[code] = lo
    return dict(rule=policy, cells=cells, focus=paired_report(data["pairs"]["000-111"]),
                edges=edges, main=main, interactions=interactions or None)


def groups_report(groups):
    result = {}
    for scope, group in groups.items():
        label = "release" if scope == "versions" else scope.replace("without_", "omit_")
        result[label] = {}
        for state, table in group.items():
            kinds = {cell: {KINDS.get(k, k): n for k, n in dict(c["kinds"], missing=c["missing"]).items() if n}
                     for cell, c in table["cells"].items()}
            result[label]["repair" if state == "change" else "preserve"] = dict(
                kind=kinds, guarded=lattice(table, "guarded"), strict=lattice(table, "strict"))
    return result


def expected_profile(replay, wave):
    usage = replay["usage"][wave]
    ends = {e["trial_id"]: e for e in replay["logs"][wave]}
    rows = []
    for item in replay["profiles"][wave].values():
        trial_id = item["trial_id"]
        end = ends[trial_id]
        category = item["category"]
        status = dict(kind=KINDS.get(category, category), guarded=int(item["guarded_success"]),
                      strict=int(item["strict_success"]), valid=item["accepted"], delivered=item["guarded"])
        rows.append(dict(grade=replay["grades"][wave][trial_id], status=status, seconds=end["seconds"],
                         length=end["finish"] == "length", prompt=end["input_tokens"], generated=end["output_tokens"]))
    counts = dict(assigned=320, received=len(rows), shortfall=320 - len(rows), truncated=usage["limits"],
                  prompt_tokens=usage["input_tokens"], output_tokens=usage["output_tokens"],
                  seconds=round(usage["seconds"], 6), reaches_context=usage["reaches_context"])
    drift = replay["drift"][wave]
    match = dict(expected=40, observed=len(drift), same_text=sum(d["same_text"] for d in drift.values()),
                 same_behavior=sum(d["same_guarded"] for d in drift.values()),
                 same_validity=sum(d["same_validity"] for d in drift.values()))
    return dict(usage=counts, drift=match, results=groups_report(replay["groups"][wave]), rows=rows)


def index(rows):
    by_id = {row["grade"]["trial_id"]: row for row in rows}
    check(len(by_id) == len(rows), "duplicate score ID")
    return by_id


def reconcile(replay, report):
    check(set(report) == {"executions", "profiles", "status"}, "report fields")
    check(replay["status"] == report["status"], "report disposition")
    check(set(report["profiles"]) == {w[-1] for w in WAVES}, "profile names")
    compare(replay["executions"], report["executions"], "executions")
    for wave in WAVES:
        expected = expected_profile(replay, wave)
        observed = report["profiles"][wave[-1]]
        compare(dict(expected, rows=index(expected["rows"])),
                dict(observed, rows=index(observed["rows"])), wave)
