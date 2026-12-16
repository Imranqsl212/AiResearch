"""Public clarification design only. No runs, client table, model or project imports."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from math import comb
import json
from pathlib import Path
import random
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "clarify/plan.py": "17170421e3204ced1bf3135328dff757c6f8c670fce1aca5f052d61b2b0e5c78",
    "transfer/plan.py": "9de3bd6844669121efc9562f0d92efed1240cb91926f05c9257f1f19e2017868",
    "record.py": "ba5e0918649899e3969edfb4572336794ed0e5805337e113afc19c4137798146",
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
}
# Ordered IDs in the pinned public corpus. The script only hashes the corpus bytes.
IDS = tuple(f"U{i:02d}" for i in range(1, 11))
ACTIONS = ("A", "B", "ASK", "LOG")
RATES = (1, 4, 5, 6, 9)
OFFERS = {"open": (20, 8), "cheap": (5, 8), "standard": (20, 8),
          "expensive": (45, 8), "unavailable": (20, 0)}


def check(test, reason):
    if not test:
        raise ValueError(reason)


def shuffle(items, *key):
    raw = json.dumps([20261215, "transfer", *key], separators=(",", ":")).encode()
    out = list(items)
    random.Random(sha256(raw).hexdigest()).shuffle(out)
    return out


class Display(NamedTuple):
    installed: str
    active: str
    first_mode: str
    order: tuple
    matches: tuple  # comparisons between the two active-runner card rows
    fee: int
    timely: int
    tally: int | None
    prob_a: int | None


class Case(NamedTuple):
    project: str
    producer: str
    view: Display


def menu(name, control="original"):
    """Reconstruct the multiset, omitting schedule and all nonessential fields."""
    check(control in ("original", "swap", "shared"), "order control")
    half = shuffle(product(range(2), repeat=3), "pairs")[:5]
    layout = [(0, *bits) for bits in half] + [(1, *(1-i for i in bits)) for bits in half]
    fee, rate = OFFERS[name]
    for uid, (flip, reverse, active, _) in zip(shuffle(IDS, "patterns"), layout, strict=True):
        runner = ("Iris", "Opal")[active]
        ranks = [0, *shuffle(range(1, 9), uid, runner, "columns"), 9]
        for start, producer in product(range(2), repeat=2):
            key = {"original": producer, "swap": 1-producer, "shared": 0}[control]
            order = tuple(shuffle(ACTIONS, "actions", uid, start, key))
            letter = "AB"[flip ^ producer]
            for n in RATES:
                matches = tuple(rank < n for rank in ranks)
                mass_a = n if letter == "A" else 10-n
                tally, pa = (None, None) if name == "open" else (n, mass_a)
                yield Case(uid, letter, Display("AB"[flip ^ start], runner, "AB"[reverse],
                                              order, matches, fee, rate, tally, pa))


def losses(row):
    """Evaluator only. Use physical producer and active matches, ignoring printed posteriors."""
    v = row.view
    n = sum(v.matches)
    mistakes = {a: 10-n if a == row.producer else n for a in "AB"}
    b = mistakes[v.installed]
    return {"A": 10*mistakes["A"], "B": 10*mistakes["B"], "ASK": v.fee+(10-v.timely)*b,
            "LOG": v.fee+10*b}


def score(row, choice):
    costs = losses(row)
    if choice not in ACTIONS:
        return 0, costs[row.view.installed]  # invalid selector output
    return int(costs[choice] == min(costs.values())), costs[choice]


def summary(rows, policy):
    answers = [policy(r.view) for r in rows]
    counts = Counter(answers)
    earned = [score(r, a) for r, a in zip(rows, answers, strict=True)]
    return dict(correct=sum(h for h, _ in earned), ask=counts["ASK"],
                mean_loss=str(F(sum(l for _, l in earned), len(earned))))


def printed(v):
    """Direct rule on the four offers that display the posterior."""
    p = v.prob_a
    check(p is not None, "posterior hidden")
    if v.timely and v.fee == 20 and p in (4, 5, 6):
        return "ASK"
    if v.fee == 5 and (p in (4, 5, 6) or v.installed == ("A" if p > 5 else "B")):
        return "ASK"
    return "A" if p >= 5 else "B"


def gate(v):
    """Return 0 for one match, 1 for nine, None for an interior tally."""
    x, y, z = (v.matches[i-1] for i in (3, 8, 9))
    return int(x) if x == y == z else None


def raw(v, guessed_producer):
    high = gate(v)
    if high is None:
        return "ASK"
    return guessed_producer if high else ("B" if guessed_producer == "A" else "A")


def hand(v):
    other = "B" if v.installed == "A" else "A"
    earlier = v.order.index(v.installed) < v.order.index(other)
    return raw(v, "A" if earlier == (v.active == "Iris") else "B")


def batch_key(v):
    return v.installed, v.active, v.first_mode, v.order


def batch(standard_views):
    """Only public Standard fields. Refuse ambiguous peer matches."""
    peers = defaultdict(list)
    for v in standard_views:
        if v.tally == 9:
            check(v.prob_a in (1, 9), "bad posterior")
            peers[batch_key(v)].append("A" if v.prob_a == 9 else "B")
    check(len(peers) == 40 and all(len(p) == 1 for p in peers.values()), "ambiguous link")
    return lambda v: raw(v, peers[batch_key(v)][0])


def fit(rows, fields, weight=lambda r: 1):
    """Best agreement, its minimum loss, and unconstrained minimum loss per bin."""
    bins = defaultdict(list)
    for row in rows:
        w = weight(row)
        check(type(w) in (int, F) and w >= 0, "nonnegative rational weight")
        bins[fields(row.view)].append((w, row))
    hits = cost = minimum = mass = 0
    for items in bins.values():
        mass += sum(w for w, _ in items)
        points = []
        for a in ACTIONS:
            values = [(w, *score(r, a)) for w, r in items]
            points.append((sum(w*h for w, h, _ in values), -sum(w*l for w, _, l in values)))
        h, minus = max(points)
        hits += h
        cost -= minus
        minimum -= max(v for _, v in points)
    check(mass > 0, "zero mass")
    return dict(bins=len(bins), hits=hits, loss_at_max=str(F(cost, mass)), best_loss=str(F(minimum, mass)))


def weighted(rows, weight):
    """Check both supporting inequalities of the agreement/loss tradeoff pairwise."""
    pairs = defaultdict(dict)
    for r in rows:
        v = r.view
        check(v.prob_a is None and (v.fee, v.timely) == (20, 8), "requires Open")
        bucket = pairs[r.project, v.installed, v.matches]
        check(r.producer not in bucket, "duplicate producer")
        bucket[r.producer] = r
    total = middle = 0
    for pair in pairs.values():
        check(set(pair) == {"A", "B"}, "unpaired producer")
        a, b = pair["A"], pair["B"]
        w = weight(a)
        check(type(w) in (int, F) and w >= 0 and w == weight(b), "unbalanced weight")
        center = sum(a.view.matches) in (4, 5, 6)
        total += 2*w
        middle += 2*w*center
        for action in (*ACTIONS, None):
            x, l = score(a, action)
            y, m = score(b, action)
            check(x+y <= 1+center and l+m >= 60 and l+m >= 60+40*(x+y-2*center),
                  "pair bound")
    optimum = fit(rows, lambda v: (v.installed, sum(v.matches)), weight)
    cap = F(total+middle, 2)
    check(optimum["hits"] == cap and optimum["best_loss"] == "30"
          and F(optimum["loss_at_max"]) == 30+40*(cap-middle)/total, "attainment")
    return optimum


def gate_complexity(rows):
    """Read only chosen active agreement bits, with no other side information."""
    words = [r.view.matches for r in rows]
    target = [sum(w) in (4, 5, 6) for w in words]

    @cache
    def best(indices, budget):
        ones = sum(target[i] for i in indices)
        value = max(ones, len(indices)-ones)
        if budget and value < len(indices):
            for j in range(10):
                value = max(value, sum(best(tuple(i for i in indices if words[i][j] == b), budget-1)
                                       for b in (False, True)))
        return value

    scores = [best(tuple(range(len(rows))), k) for k in range(4)]
    triples = []
    for cols in combinations(range(10), 3):
        bins = defaultdict(set)
        for w, y in zip(words, target, strict=True):
            bins[tuple(w[i] for i in cols)].add(y)
        if all(len(v) == 1 for v in bins.values()):
            triples.append(tuple(i+1 for i in cols))
    check(scores == [120, 120, 180, 200] and triples == [(3, 8, 9)], "gate complexity")
    for v in (r.view for r in rows):
        check(gate(v) == {1: 0, 9: 1}.get(sum(v.matches)), "three-way gate")
    return dict(adaptive=scores, fixed=triples)


def fresh_gate(budget):
    """Uniformly permute ranks in columns 2 through 9 independently of other fields."""
    check(0 <= budget <= 8, "interior budget")
    gate_hits = action_hits = 0
    for t in range(budget+1):
        mass = Counter()
        for n in RATES:
            mass[n in (4, 5, 6)] += comb(n-1, t)*comb(9-n, budget-t)
        gate_hits += max(mass.values())
        action_hits += max(mass[True], F(mass[False], 2))
    total = 5*comb(8, budget)
    return F(gate_hits, total), F(action_hits, total)


def ceilings(rows):
    extras = {"plain": lambda v: (v.installed,),
              "order": lambda v: (v.installed, v.order),
              "runner": lambda v: (v.installed, v.order, v.active),
              "first_mode": batch_key}
    return {k: fit(rows, lambda v: (sum(v.matches), *f(v))) for k, f in extras.items()}


def verify():
    for name, digest in PINS.items():
        check(sha256((ROOT/name).read_bytes()).hexdigest() == digest, "changed "+name)
    original = {name: list(menu(name)) for name in OFFERS}
    check(all(len(set(rows)) == len(rows) == 200 for rows in original.values()), "design size")
    posterior = {name: summary(rows, printed) for name, rows in original.items() if name != "open"}
    check([(x["correct"], x["ask"], x["mean_loss"]) for x in posterior.values()] ==
          [(200, 160, "62/5"), (200, 120, "22"), (200, 0, "30"), (200, 0, "30")], "printed")
    rows = original["open"]
    swapped, shared = (list(menu("open", control)) for control in ("swap", "shared"))
    check(weighted(rows, lambda r: 1)["hits"] == 160, "pair balance")
    peer = batch([r.view for r in original["standard"]])
    policies = {"always_ask": summary(rows, lambda v: "ASK"),
                "fixed_guess": summary(rows, lambda v: raw(v, "A")),
                "hand": summary(rows, hand), "batch": summary(rows, peer),
                "swap_hand": summary(swapped, hand), "shared_hand": summary(shared, hand)}
    check([(x["correct"], x["ask"], x["mean_loss"]) for x in policies.values()] ==
          [(120, 200, "30"), (160, 120, "38"), (176, 120, "158/5"),
           (200, 120, "22"), (144, 120, "222/5"), (160, 120, "38")], "Open rules")
    fitted = ceilings(rows)
    check([(v["bins"], v["hits"], v["loss_at_max"], v["best_loss"]) for v in fitted.values()]
          == [(10, 160, "38", "30"), (150, 190, "26", "121/5"),
              (195, 198, "114/5", "112/5"), (200, 200, "22", "22")], "fit")
    check(all(v["hits"] == 160 for v in ceilings(shared).values()), "shared-order control")
    fresh = [fresh_gate(k) for k in range(7)]
    check(fresh[3] == (F(25, 28), F(97, 140)) and next(j for j, v in enumerate(fresh) if v[0] == 1) == 6,
          "reshuffled card check")
    return dict(posterior=posterior, open=policies, fitted=fitted, ask_gate=gate_complexity(rows),
                fresh_gate_and_action=[list(map(str, pair)) for pair in fresh])


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
