"""Check compact plans or, explicitly, a complete sealed study. Read-only and offline."""
import argparse
import json

from .delivery import one
from .estimates import check_profile, tool_table
from .execution import Archive, grade
from .plans import FIRST, STOP, VIEWS, WAVES, cell, inputs, review, schedule
from .records import (COMPACT, ROOT, archived, compare, document, key, raw, regular, require,
                      sha, subset, utc)


def usage(ends):
    return dict(planned=len(ends), received=len(ends), missing=0,
                cutoff=sum(e["finish"] == "length" for e in ends),
                prompt_tokens=sum(e["input_tokens"] for e in ends),
                output_tokens=sum(e["output_tokens"] for e in ends),
                reaches_context=sum(e["input_tokens"]+e["output_tokens"] >= 4096 for e in ends),
                client_us=sum(round(e["seconds"]*1_000_000) for e in ends))


def physical(ends):
    tally = usage(ends)
    return dict(assigned=len(ends), received=len(ends), missing=0, unresolved=0, no_record=0,
                input_tokens=tally["prompt_tokens"], output_tokens=tally["output_tokens"],
                max_output_tokens=len(ends)*384, client_us=tally["client_us"])


def chronology(now, earlier, heads, ends):
    require(earlier["combined"]["unresolved"] == 0 and earlier["assigned_rosters"] == 41
            and earlier["full_rows"]["status"] in {"complete", "partial", "absent"},
            "predecessor not settled")
    last = max(utc(earlier["as_of_utc"]), *(utc(h["frozen_utc"]) for h in heads.values()))
    sequence = [e for w, begin, end in schedule() for e in ends[w][begin:end]]
    require(len(sequence) == 656 and utc(sequence[0]["started_utc"]) < utc(FIRST), "late first toy")
    for item in sequence:
        begin, end = utc(item["started_utc"]), utc(item["finished_utc"])
        require(last <= begin <= end <= utc(now["as_of_utc"]) and begin < utc(STOP),
                "wrong dispatch order or deadline")
        last = end
    status = now["compact"]
    for stage, waves in (("toys", WAVES[:2]), ("projects", WAVES[2:]), ("totals", WAVES)):
        compare(status[stage], physical([e for w in waves for e in ends[w]]), "ledger "+stage)
    for w in WAVES:
        subset(status["profiles"][w], dict(status="sealed", **physical(ends[w])), w)
    combined = {k: earlier["combined"][k]+v for k, v in physical(sequence).items()}
    compare(now["combined"], combined, "combined ledger")
    compare(now["assigned_rosters"], 45, "roster count")


def prior_outcomes(roster, ends, bank):
    before, choices = {}, {}
    for trial, end in zip(roster.rows, ends, strict=True):
        m = trial["meta"]
        if m["mode"] == "edit":
            # Include the other transfer conditions for exact execution-key coverage.
            item = grade(trial, end, bank)
            if m["view"] in VIEWS:
                before[cell(m)] = item
        elif m["mode"] == "one" and m["view"] in VIEWS:
            choices[cell(m)] = one(m["labels"], end)
    return before, choices


def sealed(prior, rosters):
    # Precondition every archive before reading any response. No unsealed path exists here.
    for roster in [*rosters.values(), *prior.values()]:
        regular(roster.path / "seal.json")
        regular(roster.path / "events.jsonl.gz")
    regular(COMPACT / "executions.json.gz")
    regular(COMPACT / "results.json.gz")
    ledger = document(COMPACT / "final.json")
    require(ledger["compact"]["status"] == "complete", "complete compact schedule required")
    path = ROOT / "full_rows/final.json"
    compare(ledger["prior_sha256"], sha(raw(path)), "predecessor")
    compare(ledger["pins_sha256"], sha(raw(COMPACT / "rosters.sha256")), "pins")
    events = {name: archived(r) for name, r in rosters.items()}
    chronology(ledger, document(path), {name: r.head for name, r in rosters.items()}, events)
    for w, roster in rosters.items():
        seal = document(roster.path / "seal.json")
        subset(ledger["compact"]["profiles"][w], dict(
            freeze_sha256=key(roster.head), events_sha256=seal["events"], unresolved_event=None,
            first_start=events[w][0]["started_utc"], last_record=events[w][-1]["finished_utc"],
            frozen_utc=roster.head["frozen_utc"]), f"{w} ledger links")

    cases, info = inputs()
    original = Archive.load(cases, info, ROOT / "transfer", prior["g"].head["sources"])
    sources = rosters["compact_g"].head["sources"]
    current = Archive.load(cases, info, COMPACT, sources)
    controls = "mechanical/controls.json"
    compare(sha(raw(ROOT / controls)), sources[controls], "tool evidence")
    tools = tool_table(cases, document(ROOT / controls)["rows"])
    require(sum(tools.values()) == 30, "tool availability")
    constructed = {}
    for p in "gt":
        before, decisions = prior_outcomes(prior[p], archived(prior[p]), original)
        require(None not in decisions.values(), "unexpected invalid transfer One decision")
        wave = "compact_"+p
        direct = [grade(trial, end, current) for trial, end in
                  zip(rosters[wave].rows, events[wave], strict=True)]
        constructed[p] = (direct, before, decisions)
    original.counts()
    counts = current.counts()

    # Only now read the claimed estimates. No grade or delivery depends on them.
    results = document(COMPACT / "results.json.gz")
    compare(results["status"], "complete", "results status")
    compare(results["executions"], counts, "execution counts")
    require(set(results["profiles"]) == set("gt"), "result profiles")
    profiles = {}
    for p, (direct, before, decisions) in constructed.items():
        saved = results["profiles"][p]
        compare(saved["usage"], usage(events["compact_"+p]), "project usage")
        compare(saved["toys"], usage(events["toy_"+p]), "toy usage")
        profiles[p] = check_profile(p, direct, before, decisions, info, tools, saved)
    return dict(profiles=profiles, executions=counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true", help="reconstruct proposed rosters only")
    modes.add_argument("--plans", action="store_true", help="also check registered plans and pins")
    modes.add_argument("--sealed", action="store_true", help="also verify complete archived outcomes")
    args = parser.parse_args()
    prior, rosters = review(not args.preflight)
    report = dict(stage="sealed" if args.sealed else "plans" if args.plans else "preflight",
                  matched_project_prompts=640, toy_prompts=16)
    if args.sealed:
        report.update(sealed(prior, rosters))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
