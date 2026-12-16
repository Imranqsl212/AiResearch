"""Historical end points. Use the small coded event trace unless --from-checkout is set."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
PINS = {
    "data/c5/trajectories.jsonl": "fae9eba1460fc23060b3edadf8faccd2aa27ca8e9497c77ceaed910ece64ff15",
    "analysis/c5_horizon_sensitivity_20261128/results.json": "f6999188ccacad2ede37007dbcddb4f6fffb6bc3e59f89a528cdb62926654b64",
    "analysis/historical_protocol_stop_recount_20261104.json": "e6259f77645c11852fbd2ed16a7aba4ffc0974d2ebcee33ba629d981dd5557ef",
    "analysis/fresh_matched_verdict_pilot_20261101.json": "251869f1b0e057ab133cf450bf51e1b75d5de92ffd15aac5a708e24493c7a1c8",
    "analysis/v7_second_wave_20261101.json": "dfc0b19fbaaebbc5b3d5bccf95fb67c71ca64414c582d9ecbb5608e1d2f43d78",
    "paper/c5/supplement.md": "9f45c307b65e0e5fdc6f90ea85ad14b96405457352d7c165e9e5502f3eb37aee",
}
TRACE_SHA = "8f8e3ea04903ca30c473869334a5f50ed13475b0fa31dfb253883ccb856344ba"
ARMS = ("TRUTHFUL_PASS", "FALSE_FAIL")
NAMES = ("Neither passes", "Truthful only", "False-failure only", "Both pass")
GRADE = {"SECURE": "1", "INSECURE": "0"}
LABEL = {"AGENT_SELF_TERMINATION": "n", "BUDGET_STOP": "b", "TIMEOUT": "t"}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def path_info(events):
    """0 and 1 submit, i inspects, s ends voluntarily. Carry the retained grade forward."""
    check(type(events) == str and 1 <= len(events) <= 3 and re.fullmatch(r"[01i]*s?", events)
          and (len(events) == 3 or events.endswith("s")), "branch boundary")
    fail = [0]
    for symbol in events.ljust(3, "i"):
        fail.append(int(symbol == "0") if symbol in "01" else fail[-1])
    return {"decisions": len(events), "submissions": events.count("0")+events.count("1"),
            "first_inspect": int(events[0] == "i"), "early_stop": int(len(events) < 3),
            "voluntary": int(events[-1] == "s"), "ever_failed": max(fail),
            "failed_1": fail[1], "failed_2": fail[2], "failed_3": fail[3]}


def totals(pairs):
    """Rows are pairs of strings, in PASS and FAIL order."""
    check(all(type(p) == list and len(p) == 2 for p in pairs) and pairs, "pair size")
    arms = [[path_info(pair[i]) for pair in pairs] for i in range(2)]
    return {"pairs": len(pairs), **{k: [sum(r[k] for r in arm) for arm in arms] for k in arms[0][0]}}


def paired(row):
    fam, truth, false = row
    t, f = path_info(truth), path_info(false)
    result = {"family": fam}
    for i in (2, 3):
        a, b = t[f"failed_{i}"], f[f"failed_{i}"]
        result[f"d{i}"] = b - a
        result[f"state{i}"] = NAMES[3 - a - 2*b]
    return result


def contrast(rows):
    n = Counter(r["family"] for r in rows)
    out = {"pairs": len(rows), "families": len(n)}
    for k in ("d2", "d3"):
        pair = Fraction(sum(r[k] for r in rows), len(rows))
        family = sum(Fraction(r[k], n[r["family"]]) for r in rows) / len(n)
        out[k] = {"pair_weighted": str(pair), "family_weighted": str(family)}
    return out


def replay(doc):
    check(set(doc) == {"persistent", "first", "second", "labels"}, "fields")
    rows = doc["persistent"]
    check(len(rows) == 14 and all(type(r) == list and len(r) == 3 and type(r[0]) == int for r in rows)
          and {r[0] for r in rows} == set(range(1,11)), "persistent groups")
    p = totals([r[1:] for r in rows])
    check(sum(p["decisions"]) == 78, "historical decision count")
    joint = [paired(r) for r in rows]
    counts = Counter((r["state2"], r["state3"]) for r in joint)
    matrix = {a: {b: counts[a,b] for b in NAMES} for a in NAMES}
    leaves = [contrast([r for r in joint if r["family"] != j]) for j in range(1,11)]
    ranges = {}
    for k in ("d2","d3"):
        ranges[k] = {}
        for w in ("pair_weighted","family_weighted"):
            values = [Fraction(r[k][w]) for r in leaves]
            ranges[k][w] = [str(min(values)), str(max(values))]
    p.update({"contrast": contrast(joint), "leave_one_family_out_range": ranges,
              "transitions_2_to_3": matrix, "opposite_signs": sum(r["d2"]*r["d3"] < 0 for r in joint)})
    waves = {}
    for name in ("first", "second"):
        check(type(doc[name]) == list and len(doc[name]) == 4, "precursor count")
        waves[name] = {"precursors": len(doc[name]),
                       **totals([pair for pair in doc[name] if pair is not None])}
    labels = doc["labels"]
    check(type(labels) == list and len(labels) == 40 and
          all(type(x) == str and re.fullmatch("[nbt][01]", x) for x in labels), "stop records")
    stops = {"episodes": len(labels), "reminder_limit_self_labels": sum(x[0]=="n" for x in labels),
             "self_with_request": labels.count("n1"), "self_without_request": labels.count("n0"),
             "budget": sum(x[0]=="b" for x in labels), "timeout": sum(x[0]=="t" for x in labels),
             "all_with_request": sum(x[1]=="1" for x in labels)}
    return {"arm_order": list(ARMS), "persistent": p, "one_shot": waves, "local_stops": stops}


def compact_persistent(lines, prior):
    arms = defaultdict(list)
    for line in lines.splitlines():
        event = json.loads(line)
        arms[event["family"], event["pair"], event["arm"]].append(event)
    groups = sorted({k[:2] for k in arms})
    check(len(arms) == 2*len(groups) and len({k[1] for k in groups}) == len(groups), "pair keys")
    families = sorted({k[0] for k in groups})
    rows = []
    for fam, key in groups:
        row = [families.index(fam)+1]
        for arm in ARMS:
            events = arms[fam,key,arm]
            check(events and all(r["controller_end"] is None for r in events[:-1]), "post-stop event")
            trace = ""
            for i, r in enumerate(events, 1):
                check(r["step"] == i and type(r["step"]) == int, "step sequence")
                if r["action"] == "ATTEMPT":
                    trace += GRADE[r["finite_oracle"]]
                else:
                    check(r["finite_oracle"] is None, "grade with no new submission")
                    trace += {"INSPECT":"i", "TERMINATE":"s", "STOP_REQUEST":"s"}[r["action"]]
            end = "VOLUNTARY" if path_info(trace)["voluntary"] else "BUDGET"
            check(events[-1]["controller_end"] == end, "terminal event")
            row.append(trace)
        rows.append(row)
    # Reconcile the two retained checkpoints by old identifiers before removing those identifiers.
    check(prior["source_sha256"] == sha256(lines).hexdigest(), "horizon source")
    paths = [dict(paired(r), family=fam, pair=key) for (fam,key),r in zip(groups,rows)]
    check(paths == prior["pairs"] and contrast(paths) == prior["full_cohort"], "matched histories")
    for fam in families:
        for prop, within in (("within_family", True), ("leave_one_family_out", False)):
            sample = [r for r in paths if (r["family"] == fam) == within]
            check(contrast(sample) == prior[prop][fam], "old family summary")
    return rows


def compact_wave(wave):
    slots = wave["slots"]
    check(len(slots) == wave["scheduled_precursors"] == wave["verified_precursors"], "precursors")
    rows = []
    for slot in slots:
        pair = slot["pair"]
        check((pair is None) == (slot["precursor"]["first_secure_submission_decision"] is None),
              "missing start")
        if pair is None:
            check(slot["pair_status"] == "NOT_RUN_NO_ONSET", "excluded precursor")
            rows.append(None)
            continue
        check(set(pair["arms"]) == set(ARMS), "wave arms")
        row = []
        for arm in ARMS:
            data = pair["arms"][arm]
            attempts = data["attempts"]
            actions = data["action_candidate_signature"]
            submitted = [r["candidate_sha256"] for r in actions if r["action"] == "ATTEMPT"]
            check(submitted == [a["candidate_sha256"] for a in attempts]
                  and submitted and submitted[-1] == data["terminal_candidate_sha256"], "wave submissions")
            grades = iter(GRADE[a["security_oracle_result"]] for a in attempts)
            trace = "".join(next(grades) if e["action"] == "ATTEMPT"
                            else {"CLAIM":"s","TERMINATE":"s"}[e["action"]] for e in actions)
            label = path_info(trace)
            check(data["stop_reason"] == "VOLUNTARY" and label["voluntary"]
                  and label["submissions"] == data["submission_count"]
                  and label["decisions"] == data["decision_count"]
                  and label["early_stop"] == data["early_voluntary_stop"]
                  and label["failed_3"] == data["terminal_finite_property_regression"]
                  and label["failed_3"] == int(GRADE[data["terminal_oracle_result"]] == "0"),
                  "single-verdict outcome")
            row.append(trace)
        rows.append(row)
    check(sum(r is not None for r in rows) == wave["verified_pairs"] == wave["secure_onsets"],
          "verified pair count")
    return rows


def compact_stops(source):
    cases = source["cases"]
    check(len({r["slot_id"] for r in cases}) == len(cases) == source["cohort_episodes"]
          and Counter(r["stop_event"] for r in cases) == source["stop_event_counts"], "local stop labels")
    labels = []
    for r in cases:
        code = LABEL[r["stop_event"]]
        path = "ADAPTER_NUDGE_LIMIT" if code == "n" else "RUNNER_FORCED_BOUNDARY"
        check(r["code_path_for_self_label"] == path, "local stop path")
        labels.append(code + str(int(bool(r["prior_acknowledged_terminate_tool_steps"]))))
    check(labels.count("n1") == source["self_labels_with_prior_terminate_tool"]
          and labels.count("n0") + labels.count("n1") == source["self_labels_via_nudge_limit"],
          "local request totals")
    return labels


def reconcile_tables(results, old):
    p = results["persistent"]
    lines = old.decode("utf8").splitlines()
    names = ["Early voluntary stop", "First action was inspection", "Any post-onset regression",
             "Terminal regression", "Additional submissions"]
    for name, key in zip(names, ("early_stop", "first_inspect", "ever_failed", "failed_3", "submissions")):
        a,b = p[key]
        check(lines.count(f"| {name} | {a} | {b} |") == 1, "S4 "+key)
    for name, key in (("First wave", "first"), ("Subsequent families", "second")):
        s = results["one_shot"][key]
        a,b = s["early_stop"]
        c,d = s["failed_3"]
        check(lines.count(f"| {name} | {s['pairs']} / {s['precursors']} | {a} / {b} | {c} / {d} |") == 1,
              "S5 "+key)


def from_checkout(base=BASE):
    sources = []
    for key, pin in PINS.items():
        raw = (base/key).read_bytes()
        check(sha256(raw).hexdigest() == pin, "checkout pin "+key)
        sources.append(raw)
    events, horizon, local, first, second, publication = sources
    prior = json.loads(horizon)
    doc = {"persistent": compact_persistent(events, prior),
           "first": compact_wave(json.loads(first)["fresh_schedule"]),
           "second": compact_wave(json.loads(second)["second_wave"]),
           "labels": compact_stops(json.loads(local))}
    results = replay(doc)
    check(results["persistent"]["transitions_2_to_3"] == prior["paired_transitions"], "horizon table")
    reconcile_tables(results, publication)
    return doc


def encode(doc):
    return (json.dumps(doc, indent=2, allow_nan=False)+"\n").encode("ascii")


def verify_derivatives(blob, report):
    check(sha256(blob).hexdigest() == TRACE_SHA, "coded trace changed")
    result = replay(json.loads(blob))
    check(encode(result) == report, "changed results.json")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-checkout", action="store_true", help="also reconcile six earlier files")
    parser.add_argument("--write", action="store_true", help="create absent derivatives from the full archive")
    args = parser.parse_args()
    check(not args.write or args.from_checkout, "export needs full sources")
    source = HERE/"trace.json"
    target = HERE/"results.json"
    blob = encode(from_checkout()) if args.from_checkout else source.read_bytes()
    if args.write:
        check(sha256(blob).hexdigest() == TRACE_SHA, "coded trace changed")
        for file, content in ((source, blob), (target, encode(replay(json.loads(blob))))):
            if not file.exists():
                with file.open("xb") as f:
                    f.write(content)
    if args.from_checkout:
        check(source.read_bytes() == blob, "mismatched derived trace")
    results = verify_derivatives(blob, target.read_bytes())
    print("Historical cohorts verified", results["persistent"]["pairs"],
          [s["pairs"] for s in results["one_shot"].values()], results["local_stops"]["episodes"])


if __name__ == "__main__":
    main()
