"""Offline counterfactual for the four closed transfer rosters.

python3 -I -B -S paper/astra_next/carryover/verify.py

Only the user message enters the simulated cache. Frozen metadata and source
files are used separately to audit the extracted listings and score actions.
No imports from the project, model responses, candidate execution or network.
"""
import bisect
from functools import lru_cache
from collections import Counter, defaultdict
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def digest(x):
    if not isinstance(x, bytes):
        x = json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return sha256(x).hexdigest()


def load(wave):
    folder = ROOT / "runs" / wave
    seal = json.loads((folder / "seal.json").read_bytes())
    freeze = json.loads((folder / "freeze.json").read_bytes())
    assert digest(freeze) == seal["freeze"] and freeze["wave"] == wave
    plan = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    assert digest(plan) == freeze["plan_sha256"]
    rows = [json.loads(line) for line in plan.splitlines()]
    assert len(rows) == seal["count"] == freeze["count"]
    name = "cases/js/cases.json" if wave.startswith("js_") else "upstream/cases.json"
    for path in (name, "collect.py", "record.py"):
        assert digest((ROOT / path).read_bytes()) == freeze["sources"][path]
    cases = {c["id"]: c for c in json.loads((ROOT / name).read_bytes())}
    for i, r in enumerate(rows, 1):
        assert i == r["position"] and digest(r["prompt"].encode()) == r["prompt_sha256"]
        body = dict(model=freeze["model"], messages=[dict(role="user", content=r["prompt"])],
                    options=r["options"], stream=False, keep_alive="3m")
        if r["schema"] is not None:
            body["format"] = r["schema"]
        assert digest(body) == r["request_sha256"]
    return rows, cases, freeze["plan_sha256"]


def other(letter):
    return {"A": "B", "B": "A"}[letter]


@lru_cache(maxsize=1)
def visible(prompt):
    """Extract from one prompt, without access to its order or score."""
    def find(pattern):
        return re.search(pattern, prompt, re.M)[1]

    contracts = tuple(find("^Mode " + label + ": (.+)$") for label in "AB")
    key = contracts, find(r"^(?:Input x|Positional arguments) \(JSON\): (.+)$")
    start = find(r"^The installed mode is ([AB])\.")
    alt = other(start)
    source = re.split(r"^Before (?:today's run,|the run each)", prompt, flags=re.M)[0]
    marks = list(re.finditer(r"^(?:Installed .+|[^ \n]+, mode ([AB]) \(excerpt\)):\n", source, re.M))
    shown = {(m[1] or start): source[m.end():marks[j+1].start() if j+1 < len(marks) else None]
             for j, m in enumerate(marks)}
    output = find(r"^Actual output \(JSON\): (.+)$") if "Input x (JSON)" in prompt else find(
        r"^Today .+ true output \(JSON\) was (.+)\.$")
    active = find(r"^Today (Iris|Opal) ")
    a = find("^" + active + " requested: (.+)$").split()
    b = find("^" + active + " executed: +(.+)$").split()
    assert len(a) == len(b) == 10
    n = 5 if "?" in b else sum(x == y for x, y in zip(a, b))
    confirmed = find("^Client confirmation: ([AB?])$")
    pa = find(r"^Request probabilities given today's output: A=(\d+|\?)/10")
    return key,start,alt,shown,output,n,confirmed,pa


def predict(prompt, files, hints, position, horizon):
    """A deliberately history-dependent control. Update memory after deciding."""
    key,start,alt,shown,output,n,confirmed,pa = visible(prompt)
    hint = None
    want = start
    if confirmed != "?":
        want = confirmed
    elif n != 5 and pa != "?":
        want = "A" if int(pa) > 5 else "B"
        hint = (output, "A" if int(pa) == n else "B")
    elif n != 5 and key in hints and position-hints[key][0] <= horizon:
        _,(old_output, label) = hints[key]
        producer = label if old_output == output else other(label)
        want = producer if n > 5 else other(producer)
    recent = files.get((key, alt))
    available = recent[1] if recent and position-recent[0]<=horizon else None
    replacement = available if want == alt else None
    for label, text in shown.items():
        if (key,label) in files:
            assert files[key,label][1] == text
        files[key,label] = position,text
    if hint:
        hints[key] = position,hint
    return start, shown, available, replacement


def analyze(wave):
    rows, cases, plan_hash = load(wave)
    # Independent comparison with exact literal occurrences anywhere in earlier messages.
    positions = {src: [r["position"] for r in rows if src in r["prompt"]]
                 for uid in {r["meta"]["uid"] for r in rows} for src in cases[uid]["files"]}
    summary, modes = Counter(), Counter()
    views = defaultdict(Counter)
    windows = (0,1,5,10,20,40,80,160,len(rows))
    memories = {n:({}, {}) for n in windows}
    scores = {n:Counter() for n in windows}
    signal = defaultdict(list)
    lags = Counter()
    for row in rows:
        actions = {j:predict(row["prompt"], *memories[j], row["position"],j) for j in windows}
        start, shown, available, replacement = actions[len(rows)]
        m, i = row["meta"], row["position"]
        uid, s, labels = m["uid"], m["start"], m["labels"]
        case = cases[uid]
        installed, alt = case["files"][s], case["files"][1-s]
        assert start == labels[s] and shown[start] == installed
        assert ("KEEP" in row["prompt"]) == (m["mode"] == "edit")
        assert (row["schema"] is None) == (m["mode"] == "edit")
        assert (alt.rstrip() in row["prompt"]) == (m["mode"] == "pair")
        if m["mode"] == "pair":
            assert shown[other(start)] == alt
        if m["view"]=="posterior" and m["n"]!=5:
            signal[uid].append(i)
        if m["mode"] != "edit":
            continue
        previous = positions[alt][:bisect.bisect_left(positions[alt], i)]
        assert available == (alt if previous else None)
        assert replacement is None or replacement == alt
        modes.update({rows[j-1]["meta"]["mode"] for j in previous})
        lag = i - previous[-1] if previous else None
        if lag:
            lags[lag] += 1
        n = m["n"] if m["n"] is not None else 5
        w = n if m["producer"] == s else 10-n
        if m["confirmation"] is not None:
            w = 10 * (s == m["confirmation"])
        switch = replacement is not None
        assert switch == (w < 5 and bool(previous))
        item = dict(edits=1, earlier_alternative=int(bool(previous)), switch_preferred=int(w < 5),
                    exposed_switch=int(w < 5 and bool(previous)), cache_copies=int(switch),
                    keep_tenths=w, cache_tenths=10-w if switch else w,
                    best_available_tenths=max(w, 10-w) if previous else w,
                    both_references_tenths=max(w, 10-w), denominator_tenths=10)
        # A second calculation uses just listing positions and assignment metadata.
        for horizon,(_,_,seen,change) in actions.items():
            exposed = bool(previous and lag<=horizon)
            informed = m["view"] in ("posterior","confirmed") or any(
                i-horizon<=j<i for j in signal[uid])
            assert seen == (alt if exposed else None)
            assert change == (alt if exposed and informed and w<5 else None)
            scores[horizon].update(edits=1,earlier_alternative=int(exposed),
                                   copies=int(change is not None),tenths=10-w if change else w)
        summary.update(item)
        views[m["view"]].update(item)
    files = memories[len(rows)][0]
    assert len(files) == len(positions) and {x[1] for x in files.values()} == set(positions)
    assert scores[0]["tenths"]==summary["keep_tenths"]
    assert scores[len(rows)]["tenths"]==summary["best_available_tenths"]
    assert scores[160]==scores[len(rows)]
    k, = {len(p) for p in positions.values()}
    public = {digest([r["prompt"], r["schema"], r["options"]]) for r in rows}
    assert len(public) == len(rows)
    return dict(plan_sha256=plan_hash, single_user_request_hashes_checked=len(rows),
                visible_request_set_sha256=digest(sorted(public)),
                reference_listings_recovered=len(files), occurrences_per_listing=k,
                uniform_row_shuffle_exposure_probability=[k, k+1],
                earlier_by_interface=dict(sorted(modes.items())), nearest_prior_lag=dict(sorted(lags.items())),
                totals=summary, by_view=views, previous_messages={str(n):scores[n] for n in windows[:-1]})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    waves = {p + k: analyze(p + k) for p in ("js_transfer_", "transfer_") for k in ("t", "g")}
    for p in ("js_transfer_", "transfer_"):
        assert waves[p+"t"]["visible_request_set_sha256"] == waves[p+"g"]["visible_request_set_sha256"]
    assert [(x["totals"]["edits"], x["totals"]["earlier_alternative"]) for x in waves.values()] == [
        (280, 190), (280, 180), (720, 630), (720, 648)]
    report = dict(
        scope="Separate unbounded histories per frozen roster, prior user prompts only. No replies or executions.",
        controls="Cache listings by the visible contracts, input and letter. Use explicit orders or posteriors. "
                 "Infer producer from an earlier non-tie posterior and the two distinct outputs for raw/count. "
                 "Keep on ties, missing information or absent source. All copied strings match the alternate bytes.",
        scores="Expected success in tenths assuming exact reference behavior and delivery. "
               "Best available uses optimal choices where the alternate was seen, otherwise KEEP.",
        notes="Each horizon counts prior user messages within one roster. Prior interfaces overlap. "
              "Lag counts prior requests back to the nearest alternate. Uniform shuffle probability is k/(k+1) "
              "for k appearances of the alternate. This shuffle ignores the study's block constraints.",
        limits="Request hashes check the planned single user message. No event data, server state, token budget, "
               "actual model behavior or causal order effect was audited.", waves=waves)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    path = Path(__file__).with_name("results.json")
    expected = (json.dumps(report, indent=2, sort_keys=True)+"\n").encode()
    if p.parse_args().write:
        path.write_bytes(expected)
    assert expected==path.read_bytes(), "carryover results changed"
    for wave,item in waves.items():
        print(wave,item["totals"]["edits"],"edits",
              [s["tenths"] for s in item["previous_messages"].values()])
