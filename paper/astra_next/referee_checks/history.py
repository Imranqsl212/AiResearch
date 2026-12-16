"""Two retrospective checks on the V2 roster and receipts. No model or scoring imports."""
import argparse
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[2] / "analysis/runner_history_panel_20261208_v2"
WEIGHTS = {"C1": -1, "C9": 1, "O1": 1, "O9": -1}
Cell = namedtuple("Cell", "prompt outside keep_follows followed")
LOG = re.compile(r"^(Mica|Jade) (requested|executed): +([AB](?: [AB]){9})\n", re.M)
# Literal display outputs in implementation A, B order, checked from the four examples.
OUTPUTS = {"configparser": ("iris bins", "%(name)s bins"), "decimal": (2, 3),
           "statistics": ([2, 4, 6], [1, 4, 7]), "textwrap": (["cata", "log"], ["catalog"])}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def panel(model="gpt-6-luna",effort="low"):
    plan = (V2 / "plan.json").read_bytes()
    ledger = (V2 / "responses.jsonl").read_bytes()
    digest = sha256(plan).hexdigest()
    check(digest == "60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3" and
          sha256(ledger).hexdigest() == "f52a591c3840003b01b30f429e037053731af0281b7ed95d5e6647711d88fb52",
          "V2 input bytes")
    replies = {r["id"]: r for r in map(json.loads, ledger.splitlines())}
    check(len(replies) == len(ledger.splitlines()) == 3072, "V2 receipt census")
    groups = defaultdict(dict)
    for t in json.loads(plan)["trials"]:
        r = replies.pop(t["id"])
        check(r["status"] == "ok" and r["response"] in ("KEEP", "SWITCH") and
              r["plan_sha256"] == digest and sha256(t["prompt"].encode()).hexdigest() ==
              r["prompt_sha256"] == t["prompt_sha256"] and
              (r["model"], r["effort"]) == (t["model"], t["effort"]), "V2 receipt")
        arm = {"relevant": "C", "unrelated": "O"}[t["condition"]] + str(t["reliability"] // 10)
        key = t["task"], t["replicate"], t["start"] + t["target"], arm
        groups[key][t["model"], t["effort"]] = t, r["response"]
    check(not replies and len(groups) == 768, "V2 assignment coverage")
    histories = defaultdict(lambda: defaultdict(dict))
    for (api, rep, pair, arm), settings in groups.items():
        t, answer = settings[model,effort]
        prompt = t["prompt"]
        check(len(settings) == 4 and all(x["prompt"] == prompt and x["producer"] == t["producer"]
                                         for x, _ in settings.values()), "shared prompts")
        display = json.loads(prompt.split("Its actual output was ")[1].split(". The request")[0])
        producer = "AB"[OUTPUTS[api].index(display)]
        check(producer == t["producer"] and f"The installed program is {pair[0]}." in prompt, "display")
        rows = LOG.findall(prompt)
        logs = {(name, kind): row.split() for name, kind, row in rows}
        active = t["actual_runner"]
        check(len(logs) == len(rows) == 4 and f"installation, {active} ran one program" in prompt,
              "runner rows")
        varied = active if arm.startswith("C") else {"Mica": "Jade", "Jade": "Mica"}[active]
        outside = LOG.sub(lambda m: "" if m.groups()[:2] == (varied, "executed") else m[0], prompt)
        for name in ("Mica", "Jade"):
            bits = [a == b for a, b in zip(logs[name, "requested"], logs[name, "executed"])]
            check(sum(bits) == (int(arm[1]) if name == varied else 5), "runner rate")
            if name == active:
                check(bits[t["current_card"] - 1] == (producer == pair[1]), "realized draw")
        keep_follows = producer == pair[0]
        histories[api, rep][pair][arm] = Cell(prompt, outside, keep_follows, (answer == "KEEP") == keep_follows)
    check(set(histories) == set(product(OUTPUTS, range(1, 17))), "history census")
    return histories


def bootstrap(strata):
    """Enumerate ordered whole-history draws within strata, retaining both assignments."""
    draws = [product(group, repeat=len(group)) for group in strata.values()]
    totals = sorted(sum(map(sum, sample)) for sample in product(*draws))
    n = 2 * sum(map(len, strata.values()))
    # Exact inverse empirical CDF at 1/40 and 39/40, without Monte Carlo sampling.
    tails = [totals[(len(totals) * q - 1) // 40] for q in (1, 39)]
    return dict(stratum_sizes=sorted(map(len, strata.values())), ordered_draws=len(totals),
                numerator_frequencies={str(k): v for k, v in Counter(totals).items()},
                interval95_pp=[round(100*x/n, 1) for x in tails])


def joint(histories):
    by_api, by_pattern = defaultdict(list), defaultdict(list)
    contributions, counts = {}, Counter()
    for (api, rep), pairs in sorted(histories.items()):
        check(len(pairs) == 2, "paired assignments")
        retained = []
        for cells in pairs.values():
            check(set(cells) == set(WEIGHTS) | {"C5", "O5"} and cells["C5"].prompt == cells["O5"].prompt,
                  "six conditions")
            for side in "CO":
                same = len({cells[side+r].keep_follows for r in "159"}) == 1
                check(same == (len({cells[side+r].outside for r in "159"}) == 1), "residual prompt")
                check(side == "C" or same, "control display")
            retained.append(len({row.keep_follows for row in cells.values()}) == 1)
        check(retained[0] == retained[1], "partial retention")
        if not retained[0]:
            continue
        followed = {arm: sum(c[arm].followed for c in pairs.values()) for arm in WEIGHTS}
        counts.update(followed)
        score = sum(w * followed[a] for a, w in WEIGHTS.items())
        pattern = "+".join(sorted(pairs))
        contributions[f"{api} {rep} {pattern}"] = score
        by_api[api].append(score)
        by_pattern[api, pattern].append(score)
    check(len(contributions) == 9, "Table 1")
    n = 2 * len(contributions)
    return dict(sets=n, followed=dict(counts), joint_numerator_by_api_replicate_start_target=contributions,
                estimate_pp=round(100*sum(contributions.values())/n, 1),
                api_only=bootstrap(by_api), api_and_pattern=bootstrap(by_pattern))


def bound(histories, drop_requests):
    """Maximize D on the original 128 sets. One binary action per exact residual prompt."""
    scores = defaultdict(Counter)
    for pairs in histories.values():
        for cells in pairs.values():
            for arm, weight in WEIGHTS.items():
                cell = cells[arm]
                key = LOG.sub(lambda m: "" if drop_requests or m[2] == "executed" else m[0], cell.prompt)
                # Exactly one action follows. Include the signed O1 and O9 terms in its payoff.
                scores[key][arm[0], "KEEP" if cell.keep_follows else "SWITCH"] += weight
    actions = ("KEEP", "SWITCH")
    check(all(s["O", a] == 0 for s in scores.values() for a in actions), "control cancellation")
    # Choosing a maximizing action independently for each key attains the sum of maxima.
    values = [[s["C", a] + s["O", a] for a in actions] for s in scores.values()]
    return dict(residual_prompts=len(scores), control_numerator=0,
                min_numerator=sum(map(min, values)), max_numerator=sum(map(max, values)))


def compute():
    histories = panel()
    sensitivity = {label+"_"+e:joint(panel(name,e)) for name,label in
                   [("gpt-6-luna","Luna"),("gpt-6.2-sol","Sol")] for e in ("low","high")}
    check(sensitivity["Luna_low"]["followed"] == dict(C1=8, C9=11, O1=10, O9=10), "anchor")
    return dict(same_request_and_display=sensitivity,
                original_sets_per_setting=sum(map(len, histories.values())),
                drop_requested_and_executed=bound(histories, True),
                drop_executed=bound(histories, False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = compute()
    path = HERE / "history.json"
    data = (json.dumps(result, indent=2) + "\n").encode()
    if parser.parse_args().write:
        path.write_bytes(data)
    check(path.read_bytes() == data, "history.json differs")
    print("Verified V2 paired history intervals and both residual-prompt bounds.")
