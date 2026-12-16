"""Count paired behavior from four closed transfer archives. Never load candidate code."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# SHA-256 of uncompressed bytes. Each seal in turn pins the freeze, plan and events.
PINS = {
    "runs/transfer_t/seal.json": "133488380339513c7a038c34e44da7607a297596066ea5823ecbac3759d7edee",
    "runs/transfer_g/seal.json": "edc6f7c0109d63f917f271458db23714fec064cd731a29953d32c35b36ecc7b7",
    "runs/js_transfer_t/seal.json": "6ce995eb026de0271a45fef0e57495bd6fea28feca3182c3767f405325a55582",
    "runs/js_transfer_g/seal.json": "5f33e2845a7d6de259029f0e7a614c4173dd71180621ab9e1acfa242da2c406d",
    "recount_transfer/ledger.jsonl.gz": "cbb96d6a3fd8fa1b14726dc61f0b2ab36d96a03898edc8ef542c52dfa0ab1b14",
    "js_transfer/grades_t.json.gz": "74559689bd43a43794e1d8848738df34f10d997dd4991527385f54a0f93ff4ec",
    "js_transfer/grades_g.json.gz": "7d1d38af3cf195b85865886b07b1adc144c0a0a6a9db9755d053684751365263",
    "mechanical/controls.json": "640c0d078104a5f2c4e35ddf774bb453c472580aaa366a728d5ac75df071929a",
    "js_handoff/controls.json.gz": "5b25408ce21fd867dcc590c9f9a19aa54dd00ac92c1e311950583a8c8c652648",
}
PY = tuple(f"U{i:02}" for i in range(1, 11))
JS = tuple(f"C{i:02}" for i in (8, 9, 11, 12, 15, 16, 19, 20, 23, 24, 27, 28, 31, 32))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def read(name, expected=None):
    raw = (ROOT / name).read_bytes()
    if name.endswith(".gz"):
        raw = gzip.decompress(raw)
    check(digest(raw) == (expected or PINS[name]), f"changed input {name}")
    return json.loads(raw) if ".jsonl" not in name else [json.loads(line) for line in raw.splitlines()]


def tools(js):
    """Map context to (installed source hash, delivered behavior on a switch order)."""
    result = {}
    if js:
        data = read("js_handoff/controls.json.gz")["data"]
        for key, r in data["results"].items():
            task, side = key.split("/")
            item = data["manifest"][key]
            check(r["declined"] == (item["proposed"] is None), "JS proposal")
            check(not r["declined"] or r["primary"] == int(side), "declined switch")
            for p in range(2):
                result[task, int(side), p] = item["installed"], r["primary"]
    else:
        for r in read("mechanical/controls.json")["rows"]:
            for shown in r["probes"]:
                if shown["kind"] != "shown":
                    continue
                key = r["uid"], r["start"], shown["producer"]
                check(key not in result, "duplicate displayed probe")
                eligible = shown["eligible"]
                switch = r["start"]
                if len(eligible) == 1:
                    c = r["alternatives"][eligible[0]]
                    hits = [i for i in range(2) if c["errors"][i] == 0 and c["tree"]["passes"][i]]
                    check(len(hits) <= 1 and c["tree"]["status"] == "ok", "control tests")
                    switch = next(iter(hits), None)
                    check(switch == c["joint"], "Python control joint")
                result[key] = r["source_sha256"], switch
    check(set(result) == set(product(JS if js else PY, range(2), range(2))), "control grid")
    return result


def weight(m, prompt):
    """Recover producer probability in tenths, including the two binding orders."""
    runner = re.search(r"^Today (Iris|Opal) ", prompt, re.M)[1]
    cards = [re.search(rf"^{runner} {verb}: +(.*)$", prompt, re.M)[1].split()
             for verb in ("requested", "executed")]
    n = sum(a == b for a, b in zip(*cards, strict=True))
    check(len(cards[0]) == 10 and n == m["n"], "wrong active match count")
    labels, p = m["labels"], m["producer"]
    confirmation = re.search(r"^Client confirmation: (.)$", prompt, re.M)[1]
    order = None if confirmation == "?" else labels.index(confirmation)
    check(order == m["confirmation"] and (order is not None) == (m["view"] == "confirmed"),
          "wrong binding order")
    if order is not None:
        check(n == 5, "unexpected confirmed history")
        return 10 * (order == p)
    if m["view"] in ("count", "posterior"):
        check(f"\n{runner} matches out of 10: {n}\n" in prompt, "count cue")
    if m["view"] == "posterior":
        a = n if labels[p] == "A" else 10-n
        check(f"A={a}/10 B={10-a}/10\n" in prompt, "posterior cue")
    return n


def guarded(g, reply):
    """Invalid delivery keeps the installation. A valid failure keeps its zero credit."""
    y = g["joint"]
    if not g["valid"]:
        check(y is None and g["kind"] in ("invalid", "rejected"), "invalid delivery")
        return g["start"]
    check(g["finish"] == "stop", "valid length stop")
    if g["mode"] == "one":
        check(json.loads(reply) == {"answer": g["labels"][y]}, "wrong choice")
    elif g["kind"] == "keep":
        check(reply.strip() == b"KEEP" and y == g["start"], "wrong keep")
    elif "tree_goals" in g:
        behavior = g["complete"]
        check(y == (behavior if behavior in g["tree_goals"] else None), "wrong Python joint")
    else:
        hits = [i for i, count in enumerate(g["matches"]) if count == 8]
        check(len(hits) <= 1 and y == next(iter(hits), None), "wrong JS joint")
    return y


def paired(wave, grades, seal, controls):
    folder = f"runs/{wave}/"
    freeze = json.loads((ROOT / folder / "freeze.json").read_bytes())
    check(freeze["wave"] == wave and digest(canonical(freeze)) == seal["freeze"], "freeze")
    plan = read(folder + "plan.jsonl.gz", freeze["plan_sha256"])
    events = read(folder + "events.jsonl.gz", seal["events"])
    index = {r["trial_id"]: r for r in grades}
    check(len(index) == len(grades) == len(plan) == seal["count"] == freeze["count"], "roster")
    grouped = defaultdict(lambda: defaultdict(dict))
    for row, begin, end in zip(plan, events[::2], events[1::2], strict=True):
        m, prompt = row["meta"], row["prompt"]
        trial = digest(canonical([wave, m]))[:24]
        check(trial in index and trial == row["trial_id"] == begin["trial_id"] == end["trial_id"],
              "unmatched receipt")
        g = index.pop(trial)
        reply = end["response"].encode()
        check(end["status"] == "received" and end["finish"] == g["finish"]
              and digest(reply) == end["response_sha256"] and all(g[k] == v for k, v in m.items()),
              "grade/receipt mismatch")
        binding_pair = m["view"] == "confirmed" and wave.startswith("transfer_")
        if m["mode"] == "pair" or m["view"] == "masked" or (m["n"] == 5 and not binding_pair):
            continue
        ctx = m["uid"], m["start"], m["producer"]
        source = re.search(r"^Installed [^\n]+:\n(.*?)^Before (?:today|the run)", prompt, re.M | re.S)[1]
        check(digest(source.encode()) == controls[ctx][0], "tool for wrong installation")
        w = weight(m, prompt)
        y = guarded(g, reply)
        if "goal_tenths" in g:
            check(g["goal_tenths"] == [w if j == ctx[2] else 10-w for j in range(2)]
                  and g["guarded_joint"] == y, "ledger mass or guard mismatch")
        low = min(w, 10-w)
        label = "confirmed" if binding_pair else f"{m['view']}_{low}_{10-low}"
        cell = grouped[label][ctx]
        slot = w, m["mode"]
        check(slot not in cell, "duplicate arm")
        evidence = prompt[:prompt.index("\n", prompt.index("Client confirmation: "))]
        cell[slot] = y, reply, evidence
    check(not index, "unused grade")
    return grouped


def tally(groups, controls, low):
    check(groups.keys() == controls.keys(), "incomplete context grid")
    counts = dict(pairs=0, one_good=0, edit_good=0, both_good=0, one_same=0, one_tool=0,
                  one_decoder=0, different=0)
    arms = (low, 10-low)
    for ctx, cell in groups.items():
        _, start, producer = ctx
        check(set(cell) == set(product(arms, ("one", "edit"))), "missing or extra arm")
        check(all(cell[w, "one"][2] == cell[w, "edit"][2] for w in arms), "different evidence")
        targets = (1-producer, producer)
        one, edit = (tuple(cell[w, mode][0] for w in arms) == targets for mode in ("one", "edit"))
        replies = [cell[w, "edit"][1] for w in arms]
        different = replies[0] != replies[1]
        # A single lookup per fixed context must map each exact text to one feasible mode.
        available = {start, controls[ctx][1]}
        tool = set(targets) <= available
        reachable = product(available, repeat=2) if different else ((a, a) for a in available)
        decoder = targets in reachable
        counts["pairs"] += 1
        counts["one_good"] += one
        counts["edit_good"] += edit
        counts["both_good"] += one and edit
        counts["one_same"] += one and not different
        counts["one_tool"] += one and tool
        counts["one_decoder"] += one and decoder
        counts["different"] += different
    return counts


def report():
    seals = {w: read(f"runs/{w}/seal.json") for w in ("transfer_t", "transfer_g",
                                                     "js_transfer_t", "js_transfer_g")}
    ledger = read("recount_transfer/ledger.jsonl.gz")
    output = {}
    for language, family in (("python", "transfer"), ("javascript", "js_transfer")):
        js = language == "javascript"
        controls = tools(js)
        rows = ({"raw_1_9": 1, "posterior_1_9": 1} if js else
                {"raw_1_9": 1, "count_1_9": 1, "posterior_1_9": 1, "raw_4_6": 4,
                 "count_4_6": 4, "posterior_4_6": 4, "confirmed": 0})
        output[language] = {}
        for profile in "tg":
            wave = f"{family}_{profile}"
            if js:
                archive = read(f"js_transfer/grades_{profile}.json.gz")["data"]
                check(archive["binding"]["seal"] == PINS[f"runs/{wave}/seal.json"], "JS grade binding")
                grades = archive["grades"]
            else:
                grades = [g for g in ledger if g["profile"] == profile]
            groups = paired(wave, grades, seals[wave], controls)
            check(groups.keys() == rows.keys(), "wrong contrast roster")
            output[language][profile] = {k: tally(groups[k], controls, lo) for k, lo in rows.items()}
    return output


def render():
    return (json.dumps(report(), indent=2) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", action="store_true", help="emit the reconstructed JSON")
    if parser.parse_args().print:
        print(render().decode(), end="")
    else:
        check(render() == (HERE / "counts.json").read_bytes(), "counts.json differs")
        print("All 18 paired rows agree.")
