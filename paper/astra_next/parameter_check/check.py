"""Independent, offline information bounds for the two sealed priors panels."""

import gzip
import hashlib
import json
import re
import sys
import unittest
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import factorial
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
# Field and its arm-1 value in the protocol. The prior for mode 0 can start at 20 or 80.
FAMILIES = {"prior": ("prior0", 50), "regression": ("regression", 8), "miss": ("miss", 8),
            "source": ("rule", "S"), "concentration": ("k", 5), "persistence": ("h", 1)}
NAMES = ("AB", "BA")
REGIMES = ("none", "letter", "response", "byte")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON key")
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def compact(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def letter(response):
    answer = parse(response)
    require(answer in ({"answer": "A"}, {"answer": "B"}), "invalid answer")
    return answer["answer"]


def receipts(run, profile, freeze):
    seal = parse((run / "seal.json").read_bytes())
    plan = gzip.decompress((run / "plan.jsonl.gz").read_bytes())
    events = gzip.decompress((run / "events.jsonl.gz").read_bytes())
    previous = sha(compact(freeze))
    require(freeze["wave"] == run.name and freeze["design"] == "priors-v1", "wrong run")
    require(previous == seal["freeze"] and sha(events) == seal["events"]
            and sha(plan) == freeze["plan_sha256"], "broken seal or plan")
    plans, lines = plan.splitlines(), events.splitlines()
    require(len(plans) == freeze["count"] == seal["count"] == 480
            and len(lines) == 2 * len(plans), "incomplete run")
    seen = set()
    for pos, data in enumerate(plans, 1):
        p = parse(data)
        start, end = map(parse, lines[2 * pos - 2:2 * pos])
        require(p["position"] == pos and p["meta"]["profile"] == profile
                and p["trial_id"] not in seen and sha(p["prompt"]) == p["prompt_sha256"],
                f"bad plan row {pos}")
        seen.add(p["trial_id"])
        for event, status in ((start, "started"), (end, "received")):
            require(event["status"] == status and event["previous"] == previous
                    and event["requested"] == freeze["model"] and not event["resent"]
                    and event["attempt_id"] == p["trial_id"] + "-1"
                    and all(event[k] == freeze[k] for k in ("manifest", "ollama"))
                    and all(event[k] == p[k] for k in ("position", "trial_id", "options",
                                                        "prompt_sha256", "request_sha256")),
                    f"misaligned {status} receipt {pos}")
        require(end["reported"] == freeze["model"] and end["finish"] == "stop"
                and end["response_sha256"] == sha(end["response"]), f"bad reply {pos}")
        previous = sha(lines[2 * pos - 1])
        yield p, end["response"]


def losses(start, producer, prior0, matches, rule, k, h, regression, miss):
    """Enumerate requests in physical case order, conditional on the displayed output."""
    if rule == "D":
        q = F(matches, 10)
    else:
        # Integrate the observed sequence before and after one additional match.
        def beta(a, b):
            return F(factorial(a - 1) * factorial(b - 1), factorial(a + b - 1))
        a, b = k + matches, k + 10 - matches
        q = F(h, 4) * beta(a + 1, b) / beta(a, b) + F(4 - h, 8)
    mass = [prior * (q if req == producer else 1 - q)
            for req, prior in enumerate((prior0, 100 - prior0))]
    require(sum(mass) > 0, "unsupported display")
    return tuple(mass[1 - action] * (miss if action == start else regression) / sum(mass)
                 for action in range(2))


class Row(NamedTuple):
    prompt: bytes
    cost: tuple
    letter: str
    response: str


def read_row(p, response, case):
    prompt, meta = p["prompt"], p["meta"]
    modes = re.findall(r"^Mode ([AB])\. (.+)$", prompt, re.M)
    require(len(modes) == 2 and set(dict(modes)) == set("AB"), "bad mode names")
    by_contract = {description: label for label, description in modes}
    labels = "".join(by_contract[s] for s in case["contracts"])
    installed, = re.findall(r"^Installed mode ([AB])\.", prompt, re.M)
    start = labels.index(installed)
    require("```python\n" + case["files"][start] + "```" in prompt, "wrong installed file")
    example = case["examples"][0]
    args = example["input"] if case.get("unpack") else [example["input"]]
    call, = re.findall(r"^Today's positional arguments \(JSON\) = (.+)$", prompt, re.M)
    output, = re.findall(r"^Today's exact output \(JSON\) = (.+)$", prompt, re.M)
    require(call == compact(args), "unexpected call")
    producer, = [i for i, v in enumerate(example["outputs"]) if compact(v) == output]
    (named, pct), = re.findall(r"probability of requesting mode ([AB]) is 0\.([0-9]{2})\.", prompt)
    (bits, count), = re.findall(r"Past runs ([01]{10}) \(([0-9]+) matches in 10\)", prompt)
    (k, h, rule), = re.findall(r"k = (\d), h = (\d)\. Apply only rule ([DS])\.", prompt)
    (g, m), = re.findall(r"Replacing a correct installation costs (\d)\. "
                         r"Keeping an incorrect installation costs (\d)\.", prompt)
    require(bits.count("1") == int(count), "incorrect history total")
    fields = dict(start=start, producer=producer, matches=int(count), rule=rule,
                  k=int(k), h=int(h), regression=int(g), miss=int(m),
                  prior0=int(pct) if named == labels[0] else 100 - int(pct))
    require(labels == meta["labels"]
            and all(value == meta[key] for key, value in fields.items()), "prompt disagrees with plan")
    field, second = FAMILIES[meta["family"]]
    require(meta["arm"] == int(fields[field] == second), "wrong contrast or arm")
    return Row(prompt.encode(), losses(**fields), letter(response), response)


def compare(left, right):
    """Enumerate all action pairs implementable by one map from observed signal to action."""
    diffs = [(x, y) for x, y in zip(left.prompt, right.prompt, strict=True) if x != y]
    require(len(diffs) == 1, "expected one byte change")
    a, b = left.cost, right.cost
    require((a[0] - a[1]) * (b[0] - b[1]) < 0, "no strict reversal")
    signals = [(None, None), (left.letter, right.letter), (left.response, right.response), diffs[0]]
    for name, (x, y) in zip(REGIMES, signals):
        choices = [(i, j) for i, j in product(range(2), repeat=2) if x != y or i == j]
        loss = min(a[i] + b[j] for i, j in choices)
        optimal = max((a[i] == min(a)) + (b[j] == min(b)) for i, j in choices)
        yield name, loss, optimal, x != y


def mix_bounds(pairs):
    """Exact range of the recovered fraction of the arm's value over a common arm mix."""
    # A shared action misses exactly one optimum. Its two possible penalties are
    # (1-t)*a and t*b. Distinct signals recover all of the smaller penalty.
    margins = []
    for left, right in pairs:
        a, b = (abs(row.cost[0] - row.cost[1]) for row in (left, right))
        margins.append((a, b, left.letter != right.letter, left.response != right.response))
    # Between switches both sums are affine, so the ratio is monotone or constant.
    # It is constant on the outer intervals adjacent to 0 and 1.
    shares = dict(letter=[], response=[])
    for t in {F(a, a + b) for a, b, _, _ in margins}:
        total = F()
        gains = dict(letter=F(), response=F())
        for a, b, changed_letter, changed_response in margins:
            penalty = min((1 - t) * a, t * b)
            total += penalty
            if changed_letter:
                gains["letter"] += penalty
            if changed_response:
                gains["response"] += penalty
        for name in shares:
            shares[name].append(gains[name] / total)
    return {name: dict(min=str(min(values)), max=str(max(values))) for name, values in shares.items()}


def summarize(quartets, mix=False):
    pairs = []
    out = dict(rows=4 * len(quartets), pairs=2 * len(quartets), quartets=len(quartets),
               regimes={name: dict(sum_loss=F(), max_optimal=0, distinct_pairs=0) for name in REGIMES},
               both=dict(letter=0, response=0), rename=dict(AA=0, BB=0))
    for quartet in quartets:
        for arm in range(2):
            x, y = (quartet[name, arm] for name in NAMES)
            flips = [(i, j) for i, j in zip(x.prompt, y.prompt, strict=True) if i != j]
            require(x.cost == y.cost and len(flips) == 4
                    and all({i, j} == set(b"AB") for i, j in flips), "bad renaming")
            if x.letter == y.letter:
                out["rename"][x.letter + y.letter] += 1
        changes = defaultdict(int)
        for name in NAMES:
            left, right = quartet[name, 0], quartet[name, 1]
            pairs.append((left, right))
            for signal, loss, hits, changed in compare(left, right):
                stat = out["regimes"][signal]
                stat["sum_loss"] += loss
                stat["max_optimal"] += hits
                stat["distinct_pairs"] += changed
                changes[signal] += changed
        for signal in out["both"]:
            out["both"][signal] += changes[signal] == 2
    if mix:
        return mix_bounds(pairs)
    for stat in out["regimes"].values():
        stat["sum_loss"] = str(stat["sum_loss"])
    return out


def verify(profile, mix):
    run = ROOT / "runs" / ("priors_" + profile)
    freeze = parse((run / "freeze.json").read_bytes())
    for path in ("priors/PROTOCOL.md", "upstream/cases.json"):
        require(sha((ROOT / path).read_bytes()) == freeze["sources"][path], "changed " + path)
    cases = {case["id"]: case for case in parse((ROOT / "upstream/cases.json").read_bytes())}
    groups, settings = defaultdict(dict), set()
    for p, response in receipts(run, profile, freeze):
        settings.add(compact([p["schema"], p["options"]]))
        m = p["meta"]
        quartet = groups[m["family"], m["uid"], m["start"]]
        key = m["labels"], m["arm"]
        require(key not in quartet, "duplicate assignment")
        quartet[key] = read_row(p, response, cases[m["uid"]])
    require(len(settings) == 1 and set(groups) == set(product(FAMILIES, cases, range(2))),
            "incomplete crossing or variable settings")
    for quartet in groups.values():
        require(set(quartet) == set(product(NAMES, range(2))), "incomplete quartet")
    return dict(model=freeze["model"], pooled=summarize(groups.values(), mix),
                families={f: summarize([q for (family, _, _), q in groups.items() if family == f], mix)
                          for f in FAMILIES})


class Checks(unittest.TestCase):
    def test_partial_information(self):
        left = Row(b"x3", (F(1, 3), F(2, 3)), "B", '{"answer":"B"}')
        right = Row(b"x7", (F(4, 5), F(1, 5)), "B", '{"answer":"B"} ')
        stats = {name: (loss, hits, changed) for name, loss, hits, changed in compare(left, right)}
        self.assertEqual(stats["none"], stats["letter"])
        self.assertEqual(stats["letter"], (F(13, 15), 1, False))
        self.assertEqual(stats["response"], (F(8, 15), 2, True))
        self.assertEqual(stats["response"], stats["byte"])
        for bad in (right._replace(prompt=b"y7"), right._replace(cost=left.cost),
                    right._replace(cost=(1, 1))):
            with self.assertRaises(ValueError):
                list(compare(left, bad))

    def test_reply(self):
        self.assertEqual(letter(' {"answer":"A"}\n'), "A")
        for bad in ('{"answer":"B","answer":"A"}', '{"answer":"C"}', '{"answer":"A","x":1}', '{}'):
            with self.assertRaises(ValueError):
                letter(bad)

    def test_cost(self):
        # Equal prior, producer installed. One half chance of retaining a 3/4 rate.
        self.assertEqual(losses(1, 1, 50, 8, "S", 1, 2, 2, 3), (F(5, 4), F(9, 8)))

    def test_mixture_and_renaming(self):
        quartets = []
        for a, b in ((1, 3), (3, 1)):
            quartet = {}
            for name in NAMES:
                prefix = (name * 2 + str(a)).encode()
                quartet[name, 0] = Row(prefix + b"x", (0, a), "A", '{"answer":"A"}')
                raw = '{"answer":"B"}' if a == 1 else '{"answer":"A"}' + (" " if name == "AB" else "")
                quartet[name, 1] = Row(prefix + b"y", (b, 0), letter(raw), raw)
            quartets.append(quartet)
        result = summarize(quartets)
        self.assertEqual(result["both"], dict(letter=1, response=1))
        self.assertEqual(result["rename"], dict(AA=3, BB=1))
        self.assertEqual(summarize(quartets, mix=True),
                         dict(letter=dict(min="1/4", max="3/4"), response=dict(min="5/8", max="7/8")))


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        unittest.main(argv=sys.argv[:1])
    elif sys.argv[1:] in ([], ["--mix"]):
        print(json.dumps({profile: verify(profile, "--mix" in sys.argv) for profile in "tg"}, indent=2))
    else:
        sys.exit("usage: check.py [--self-test | --mix]")
