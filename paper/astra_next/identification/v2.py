"""Retrospective V2 fit only. No new model outputs, requests, hidden requests or cards."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2] / "analysis"
ASTRA = BASE / "runner_history_20261201"
V2 = BASE / "runner_history_panel_20261208_v2"
OUTPUT = HERE / "v2.json"
POSITIONS = tuple(range(10))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def frozen(directory):
    data = (directory / "plan.json").read_bytes()
    freeze = json.loads((directory / "freeze.json").read_bytes())
    require(digest(data) == freeze["plan_sha256"], "Plan digest")
    trials = json.loads(data)["trials"]
    require(len(trials) == len({t["id"] for t in trials}), "Duplicate assignment")
    for t in trials:
        require(digest(t["prompt"].encode()) == t["prompt_sha256"], "Prompt digest")
    return trials, digest(data)


def display(prompt):
    return prompt.split("Its actual output was ")[1].split(". The request itself")[0]


def data():
    earlier, astra_sha = frozen(ASTRA)
    lookup = {}
    for t in earlier:
        value = (t["producer"], t["actual_runner"])
        require(lookup.setdefault(display(t["prompt"]), value) == value, "Ambiguous producer")
    require(len(lookup) == 8, "Display vocabulary")
    trials, v2_sha = frozen(V2)
    ledger = (V2 / "responses.jsonl").read_bytes()
    receipts = [json.loads(line) for line in ledger.splitlines()]
    by_id = {r["id"]: r for r in receipts}
    require(len(receipts) == len(by_id) == len(trials) == 3072, "V2 coverage")

    # Sorting within identical prompts cannot affect a deterministic rule's fit.
    ordered = defaultdict(list)
    for t in trials:
        r = by_id[t["id"]]
        require(r["status"] == "ok" and r["plan_sha256"] == v2_sha, "V2 receipt")
        require(r["prompt_sha256"] == t["prompt_sha256"], "V2 prompt")
        require((r["model"], r["effort"]) == (t["model"], t["effort"]), "V2 routing")
        choice = r["response"].strip()
        require(choice in ("KEEP", "SWITCH"), "V2 response")
        ordered[t["model"] + " " + t["effort"]].append((t["prompt"], choice))
    require(len(ordered) == 4, "V2 settings")
    settings = sorted(ordered)
    for rows in ordered.values():
        rows.sort()
    prompts = [p for p, _ in ordered[settings[0]]]
    require(len(prompts) == 768 and len(set(prompts)) == 640, "V2 roster")
    for rows in ordered.values():
        require(prompts == [p for p, _ in rows], "Unmatched V2 rosters")

    contexts = {}
    features = []
    for prompt in prompts:
        producer, name = lookup[display(prompt)]
        start = re.search(r"The installed program is ([AB])\.", prompt)[1]
        require(f"installation, {name} ran one program" in prompt, "Runner mismatch")
        req, run = [re.search(rf"^{name} {key}: +([AB](?: [AB]){{9}})$", prompt, re.M)
                    for key in ("requested", "executed")]
        mask = prompt[:run.start(1)] + "?" + prompt[run.end(1):]
        bits = sum((x == y) << i for i, (x, y) in
                   enumerate(zip(req[1].split(), run[1].split(), strict=True)))
        require(bits.bit_count() in (1, 5, 9), "Unexpected current-runner count")
        features.append((bits, producer == start, contexts.setdefault(mask, len(contexts))))
    # All labels are follow-producer indicators. The count policy keeps the start on ties.
    labels = {"count_then_keep": [p if x.bit_count() == 5 else x.bit_count() == 9
                                  for x, p, _ in features]}
    for name in settings:
        labels[name] = [(reply == "KEEP") == p for (_, reply), (_, p, _) in
                        zip(ordered[name], features, strict=True)]
    hashes = dict(astra_plan=astra_sha, v2_plan=v2_sha, v2_ledger=digest(ledger))
    return features, labels, hashes


def masks(k):
    for cols in combinations(POSITIONS, k):
        yield cols, sum(1 << j for j in cols)


def fit(features, labels, unrestricted):
    """Exhaust the common position set. Each distinct projected cell votes separately."""
    inputs = [((context if unrestricted else int(same)) << 10) | bits
              for bits, same, context in features]
    label_sets = {name: sum(1 << i for i, y in enumerate(ys) if y) for name, ys in labels.items()}
    profiles = {name: [] for name in labels}
    for k in range(11):
        hist = defaultdict(Counter)
        first = {}
        for cols, selected in masks(k):
            # The remaining prompt context is never masked.
            mask = selected | ~1023
            cells = defaultdict(int)
            for i, x in enumerate(inputs):
                cells[x & mask] |= 1 << i
            for name, yes in label_sets.items():
                err = sum(min((cell & yes).bit_count(), (cell & ~yes).bit_count())
                          for cell in cells.values())
                hist[name][err] += 1
                first.setdefault((name, err), cols)
        for name, scores in hist.items():
            best = min(scores)
            profiles[name].append(dict(k=k, min_errors=best, max_errors=max(scores),
                                       n_best=scores[best], first=list(first[name, best])))
    return profiles


def rules(features, labels):
    def matches(guess):
        return {name: sum(a == b for a, b in zip(guess, ys, strict=True))
                for name, ys in labels.items()}

    # A single example of a retrospective unanimity rule. Its columns are zero-based.
    unanimity_cols = (3, 5, 9)
    selected = sum(1 << i for i in unanimity_cols)
    unanimous = [True if (x & selected) == selected else False if not (x & selected) else same
                 for x, same, _ in features]
    informative = [x for x, _, _ in features if x.bit_count() != 5]
    for _, mask in masks(3):
        require(all(((x & mask).bit_count() >= 2) == (x.bit_count() == 9)
                    for x in informative), "Three-column majority")

    # Isolate rate identification from action agreement when a KEEP prediction
    # happens to coincide with copying or inverting the producer.
    threshold = {}
    for k in (5, 6, 7):
        perfect_rate = []
        perfect_action = []
        for cols, mask in masks(k):
            bucket = [1 if (x & mask).bit_count() <= 1 else
                      9 if (x & mask).bit_count() >= k - 1 else 5 for x, _, _ in features]
            guess = [p if q == 5 else q == 9 for q, (_, p, _) in zip(bucket, features, strict=True)]
            if all(q == x.bit_count() for q, (x, _, _) in zip(bucket, features, strict=True)):
                perfect_rate.append(list(cols))
            if guess == labels["count_then_keep"]:
                perfect_action.append(list(cols))
        threshold[str(k)] = dict(subsets=sum(1 for _ in masks(k)), rate_exact=len(perfect_rate),
                                 action_exact=len(perfect_action),
                                 first_rate_exact=perfect_rate[0] if perfect_rate else None)
    return dict(informative=len(informative), majority_triples_exact_on_informative=120,
                unanimous_else_keep=dict(columns=list(unanimity_cols), matches=matches(unanimous)),
                count_then_keep_matches=matches(labels["count_then_keep"]), threshold=threshold)


def compute():
    features, labels, hashes = data()
    return dict(scope="Retrospective in-sample fits on the original V2 panel",
                input_sha256=hashes, columns="zero-based", scheduled_per_setting=len(features),
                masked_prompts=len({context for _, _, context in features}), rules=rules(features, labels),
                start_equals_producer=fit(features, labels, False),
                other_visible_bytes=fit(features, labels, True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate v2.json")
    result = compute()
    text = json.dumps(result, indent=2) + "\n"
    if parser.parse_args().write:
        OUTPUT.write_text(text, encoding="utf-8")
    if OUTPUT.read_bytes() != text.encode("utf-8"):
        raise ValueError("v2.json differs from replay")
    print(result["rules"])
