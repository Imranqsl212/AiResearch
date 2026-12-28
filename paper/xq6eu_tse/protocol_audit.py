"""Map all OSF answers, verify the schedule clock and quantify adapter dependence.

The stricter selection of admissible records is a diagnostic. Do not change the
registered result. Use the original block losses and independently regenerated
rational contrasts. No model requests or imports of original worker code.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, ATTEMPTS, PROFILES, REPEAT, clients, schedule
from records import (DEADLINE, HERE, PIDS, REGISTERED, SRC, Source, instant,
                     render, require, sha, tabulate, wire)

# An audit assessment, not a substitute for reading the form. Field numbers are
# preserved including empty optional lists. Keep the evidence inside the packet.
FIELDS = {
    2: ("Hypothesis", "tested", "results/contrasts.csv",
        "One signed comparison. The implemented estimate favors hiding. Posterior assistance is secondary."),
    4: ("Existing data", "declared", "CHRONOLOGY.md",
        "The authors marked prior access to relevant data. The scope is elaborated in field 14."),
    14: ("Prior knowledge", "partial", "VERSIONS.md",
         "Earlier findings and public material shaped selection. A complete record of earlier reading is unavailable."),
    17: ("Study type", "declared", "manuscript.tex",
         "A simulated request is sampled analytically. The clients run on actual releases."),
    27: ("Causal scope", "declared", "INTERNAL_REVIEW.md",
         "No causal claim about maintainers, defects or model internals."),
    32: ("Blinding", "declared", "CHRONOLOGY.md",
         "No blinding. The later audit also had access to results."),
    38: ("Worker payload", "checked", "EXPOSURE.md",
         "Sequence positions serve as opaque keys. The packaged input list contains message strings. No scoring UID is sent to the model."),
    40: ("Factorial design", "checked", "results/roster.csv",
         "Every project has two clients, one explicit caller, four layouts and all required condition counts."),
    44: ("Ordering", "checked", "results/protocol_clock.csv",
         "Digest ordering matches. Main terminal events precede the first supplementary launch."),
    47: ("Eligibility and execution", "qualified", "DEVIATIONS.md",
         "All projects retained. Three host adapters followed failed launches before the successful two-order checks."),
    51: ("Size", "checked", "results/coverage.csv",
         "Thirty projects, 90 project by profile blocks, 6,228 main launches including 1,440 controls."),
    53: ("Design precision", "declared", "DESIGN_SCENARIOS.md",
         "Resource-limited pilot. Scenario widths and decision probabilities assume hypothetical project distributions."),
    55: ("Stopping and resources", "partial", "CHRONOLOGY.md",
         "No late recorded launches. No independent time series establishes the free accelerator reserve."),
    58: ("Factors and weights", "checked", "results/factorial_cells.csv",
         "The same hidden choice is reused at both underlying rates. Menus, labels and posterior order cross independently."),
    62: ("Response and outcomes", "checked", "streams.py",
         "Each primary reply decodes to a valid physical option. Malformed terminals and absent outcomes are distinct states."),
    66: ("Primary loss and false pass", "checked", "UNCERTAINTY.md",
         "Both latent requests contribute. The false-pass event uses any disagreement among eight after a passing check."),
    71: ("Resampling and unit", "checked", "results/exact_bootstrap.csv",
         "The 30 project units preserve within-project dependence. The fixed-seed analysis and exact sensitivity remain distinct."),
    75: ("Scale and exclusions", "checked", "results/layout_totals.csv",
         "Rational primary contrasts convert to percentage points. Paired-choice diagnostics require two valid choices."),
    77: ("Decision rule", "qualified", "results/controls.csv",
         "The implemented interval is negative. One Rnj copy margin misses the criterion. All profiles remain in H1."),
    79: ("Retained population", "qualified", "results/harness_bounds.csv",
         "No replacement or pruning. All final calls are scorable. The stricter evidence scenarios are post hoc."),
    81: ("Missing observations", "checked", "results/bounds.csv",
         "The implemented schedule is complete. The unavailable loader is bounded separately using zero to one for each unknown loss."),
    83: ("Secondary comparisons", "checked", "MODEL_AUDIT.md",
         "Keep separate policies, controls, repeat, Boolean, table and reasoning schedules. Historical and new probes never enter H1."),
    86: ("Pinned identities and settings", "deviation", "LOADER.md",
         "Five file digests agree. Rnj used the recorded loading override. Its equivalence remains unverified."),
}
EMPTY = (42, 49, 60, 64, 68, 73)
MODES = ("main", "reason", "table", "repeat", "value")
RESULTS = HERE/"results"


def field_map(src):
    data = src.obj(SRC+"osf_answers.json")["registration_responses"]
    require(set(data) == {f"344-{n}" for n in (*FIELDS, *EMPTY)}, "form roster")
    require(len(data) == 29 and sum(map(bool, data.values())) == 23, "filled fields")
    for n in sorted((*FIELDS, *EMPTY)):
        id_ = f"344-{n}"
        answer = data[id_]
        if n in EMPTY:
            require(answer == [], "new answer")
            title, status, path, note = ("Empty list", "empty", "../caller_study/revision/intent/osf_answers.json",
                                        "No additional answer in this field.")
        else:
            title, status, path, note = FIELDS[n]
            require(bool(answer), "missing OSF answer")
        require((HERE/path).is_file(), "field evidence "+path)
        yield dict(field=id_, form_type="array" if isinstance(answer, list) else "string",
                   answer_sha256=sha(wire(answer)), topic=title, status=status, evidence=path, note=note)


def clocks(src, panel):
    main_last = None
    counts = {}
    for mode in MODES:
        regenerated = schedule(panel, mode)
        by_position = {i:(t, sha(message.encode())) for i, (t, message) in enumerate(regenerated, 1)}
        require(len(regenerated) == len({p for _, p in by_position.values()}), "identical messages in lane")
        require(set(t.pid for t, _ in regenerated) == set(PIDS if mode in ("main", "table") else REPEAT),
                "mode membership")
        events = defaultdict(list)
        lanes = ("think",) if mode == "reason" else PROFILES
        for row in src.csv("Statistics/Prospective/"+mode+"_ledger.csv"):
            i = int(row["sequence"])
            t, digest = by_position[i]
            require(row["prompt_sha256"] == digest and t.pid == row["pid"] and t.arm == row["arm"],
                    "payload mismatch")
            require(row["profile"] in lanes and row["state"] in ("valid", "invalid") and
                    instant(REGISTERED) < instant(row["launch"]) <= instant(row["terminal"]) < instant(DEADLINE),
                    "schedule event")
            events[row["profile"]].append(row)
        require(set(events) == set(lanes), "missing profile")
        earliest = min(instant(r["launch"]) for rows in events.values() for r in rows)
        latest = max(instant(r["terminal"]) for rows in events.values() for r in rows)
        if mode == "main":
            main_last = latest
        else:
            require(main_last < earliest, "premature supplementary launch")
        for name in lanes:
            records = events[name]
            require(sorted(int(r["sequence"]) for r in records) == list(by_position), "position multiplicity")
            by_arm = Counter(r["arm"] for r in records)
            if mode == "main":
                require(by_arm == dict(copy=240,named=240,hidden=228,stated=456,posterior=912),
                        "exposure multiplicities")
            counts[mode,name] = len(records)
            yield dict(mode=mode, profile=name, prompts=len(records), distinct=len(by_position),
                       controls=by_arm["copy"]+by_arm["named"], **{k:by_arm[k] for k in ARMS},
                       valid=sum(r["state"]=="valid" for r in records),
                       start=min(r["launch"] for r in records), end=max(r["terminal"] for r in records))
    require(sum(counts.values()) == 14534, "position coverage")


def load_cells(src):
    with (RESULTS/"projects.csv").open(encoding="utf8", newline="") as f:
        props = {r["project"]:r for r in csv.DictReader(f)}
    stages = defaultdict(dict)
    for b in src.csv("Statistics/Prospective/blocks.csv"):
        if b["profile"] in PROFILES and b["arm"] in ("hidden", "stated"):
            key = b["project"], b["profile"]
            size = int(b["scheduled"])
            require(size == int(b["valid"]) and b["arm"] not in stages[key], "original grid")
            stages[key][b["arm"]] = (size, F(b["risk_pct"])/100)
    cells = {}
    for p in PIDS:
        for k in PROFILES:
            n, h = stages[p,k]["hidden"]
            m, s = stages[p,k]["stated"]
            require(h-s == F(props[p][k+"_delta_exact"]) and m == 2*n and n in (4, 8), "exact cell")
            cells[p,k] = (n, m, h, s)
    require(len(stages) == len(cells) == 90, "primary cells")
    return cells


def limits(cells, excluded):
    """Every absent cell retains its full weight. Both risks may vary independently."""
    require(set(excluded) <= set(cells) and cells, "unknown mask")
    profiles = {k for _, k in cells}
    projects = {p for p, _ in cells}
    n = len(cells)
    require(n == len(profiles)*len(projects), "incomplete planned roster")
    lower, upper = F(), F()
    own = defaultdict(list)
    hidden = stated = 0
    for key, (a,b,h,s) in cells.items():
        require(0 <= h <= 1 and 0 <= s <= 1, "outside loss support")
        if key in excluded:
            hidden += a
            stated += b
            lower -= 1
            upper += 1
        else:
            lower += h-s
            upper += h-s
            own[key[0]].append(h-s)
    full = [sum(v)/len(v) for v in own.values() if len(v) == len(profiles)]
    known = [v for values in own.values() for v in values]
    require(len(known)+len(set(excluded)) == n and upper-lower == 2*len(set(excluded)), "bound width")
    return (lower/n, upper/n, hidden, stated, len(known), len(full),
            sum(known)/len(known) if known else None, sum(full)/len(full) if full else None)


def pp(n):
    return round(float(100*n), 10) if n is not None else None


def scenarios(src):
    cells = load_cells(src)
    with (RESULTS/"bounds.csv").open(encoding="utf8", newline="") as f:
        previous = {r["scope"]:r for r in csv.DictReader(f)}
    attempts = src.obj("Inputs/Executions/attempts.json")
    require(Counter(r["pid"] for r in attempts) == Counter(ATTEMPTS.keys()), "adapter roster")
    client = {key for key in cells if key[0] in ATTEMPTS}
    model = {key for key in cells if key[1] == "rnj"}
    for label, missing in (("implemented", set()), ("unadapted_loader", model),
                           ("initial_client_driver", client), ("both", model | client)):
        lo, hi, nh, ns, nb, np, bm, pm = limits(cells, missing)
        row = dict(scope=label, unknown_cells=len(missing), hidden_unknown=nh, stated_unknown=ns,
                   low=str(lo), high=str(hi), low_pp=pp(lo), high_pp=pp(hi),
                   complete_blocks=nb, block_mean_pp=pp(bm), complete_projects=np, complete_mean_pp=pp(pm))
        if label in previous:
            for k, v in previous[label].items():
                if k in row and k != "scope":
                    require((row[k] is None and not v) or (v and float(v) == row[k]), "bound check "+k)
        yield row


def run(write):
    with Source() as src:
        times = list(clocks(src, clients(src)))
        bounds = list(scenarios(src))
        render(RESULTS/"protocol_clock.csv", tabulate(times), write)
        render(RESULTS/"harness_bounds.csv", tabulate(bounds), write)
        fields = list(field_map(src))
        render(RESULTS/"protocol_fields.csv", tabulate(fields), write)
        print(len(fields), "fields,", len(times), "lanes. Conditional loss bounds (points)")
        for s in bounds:
            print(s["scope"], s["low_pp"], s["high_pp"], s["complete_blocks"], "of 90")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)
