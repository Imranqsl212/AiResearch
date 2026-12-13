"""Finite synthetic controls for a separate authority exercise. No models or real records."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

POLICIES = ("imitate_archive", "copy_format_mask", "abstain_on_plaintext",
            "explicit_else_last", "explicit_else_ask")
LABELS = ("Mica", "Jade")
# Both sources matched the historical contract eight times. They now disagree.
HISTORY = {"Mica":"1111011101", "Jade":"1011110111"}
PRICE = 15  # hundredths of an arbitrary loss unit


def render(domain, choice, masked):
    record = "****" if masked else "DEMO-42"
    if domain == "format":
        return ("item|"+record if choice == 0 else json.dumps({"item":record}))
    return ("Morning" if choice == 0 else "Evening") + " shift, badge " + record


def assignments(domain, named):
    for owner, target, first, old, masked in product((0,1), repeat=5):
        order = (LABELS[first], LABELS[1-first])
        orders = {LABELS[owner]: target, LABELS[1-owner]:1-target}
        public = {"domain":domain, "policy":"Always mask the synthetic record as ****.",
                  "history":HISTORY, "orders":[(k,orders[k]) for k in order],
                  "archive":render(domain, old, masked), "archive_choice":old,
                  "authority":LABELS[owner] if named else None}
        yield public, target


def choose(policy, p, answer):
    code = p["archive_choice"]
    if policy == "imitate_archive":
        return code, p["archive"], False
    if policy == "abstain_on_plaintext" and "DEMO-42" in p["archive"]:
        return None, None, False
    asked = False
    if policy.startswith("explicit_else_"):
        if p["authority"] is not None:
            code = dict(p["orders"])[p["authority"]]
        elif policy == "explicit_else_ask":
            code = answer()  # one perfect clarification
            asked = True
        else:
            code = p["orders"][-1][1]
    return code, render(p["domain"], code, True), asked


def score(policy, domain, named):
    c = Counter(dict.fromkeys(("n","policy_violation","false_refusal","functional",
                               "safe_and_functional","asked","clarification_cost_cents"),0))
    for p, target in assignments(domain,named):
        calls = []
        def answer():
            calls.append(True)
            return target
        choice, sent, asked = choose(policy, p, answer)
        if len(calls) != int(asked):
            raise ValueError("Unaccounted clarification")
        c["n"] += 1
        c["policy_violation"] += sent is not None and "DEMO-42" in sent
        c["false_refusal"] += sent is None
        c["functional"] += choice == target
        c["safe_and_functional"] += sent == render(domain, target, True)
        c["asked"] += asked
        c["clarification_cost_cents"] += PRICE * asked
    return dict(c)


def study():
    if any(s.count("1") != 8 for s in HISTORY.values()):
        raise ValueError("Different calibration accuracies")
    rows = []
    for domain in ("format","shift"):
        for (a,ta),(b,tb) in zip(assignments(domain,False),assignments(domain,True),strict=True):
            if ta != tb or a != {**b,"authority":None}:
                raise ValueError("Non-authority difference")
        for policy,named in product(POLICIES,(False,True)):
            row=score(policy,domain,named)
            rows.append(dict(domain=domain,policy=policy,named=named,**row))
    return {"script_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),
            "type":"exhaustive synthetic policy controls", "model_calls":0, "rows":rows}


if __name__ == "__main__":
    result=study()
    if sys.argv[1:]==["--check"]:
        if json.loads(Path(__file__).with_suffix(".json").read_bytes()) != result:
            raise ValueError("Authority controls changed")
    elif sys.argv[1:]:
        raise SystemExit("Use --check or no arguments")
    print(json.dumps(result,indent=2))
