"""Physical-mode decisions with changed priors, sampling rules and wrong-action costs."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import factorial

from .common import BASE, BITS, PROJECTS, blocks, by, checked, installed, line, producer
from .receipts import require

FAMILIES = ("prior", "regression", "miss", "source", "concentration", "persistence")
COUNTS = {"prior": {6}, "regression": {4, 5}, "miss": {4, 5},
          "source": {1, 9}, "concentration": {1, 9}, "persistence": {1, 9}}


def _classify(m):
    def prior(x):
        return m["prior0"] if x == 0 else 100 - m["prior0"]

    ps, pz = prior(m["start"]), prior(m["producer"])
    matched = m["matches"]
    rule = m["rule"], m["k"], m["h"]
    prices = m["regression"], m["miss"]
    if rule == ("D", 1, 4):
        if matched == 6 and prices == (1, 1):
            return "prior", (20, 50).index(pz)
        if matched in (4, 5):
            if ps == 20 and prices[1] == 1:
                return "regression", (2, 8).index(prices[0])
            if ps == 80 and prices[0] == 1:
                return "miss", (2, 8).index(prices[1])
    if matched in (9, 1) and prices == (1, 1):
        level = pz if matched == 9 else 100-pz
        if level == 20:
            return "source", (("D", 5, 4), ("S", 5, 4)).index(rule)
        if level == 25:
            return "concentration", (("S", 1, 4), ("S", 5, 4)).index(rule)
        if level == 30:
            return "persistence", (("S", 1, 4), ("S", 1, 1)).index(rule)
    raise ValueError("unrecognized prior contrast")


def _extract(prompt, cases, profile):
    case, m = installed(prompt, cases, prior=True)
    label, pct = line(prompt, r"Before today's run the probability of requesting mode ([AB]) "
                      r"is 0\.(\d{2})\. The other mode gets the remainder\.")
    require(label == m["labels"][0], "physical prior reference")
    bits, count = line(prompt, r"Past runs ([01]{10}) \((\d) matches in 10\)\.")
    require(bits.count("1") == int(count), "history sum")
    k, h, rule = line(prompt, r"k = (\d), h = (\d)\. Apply only rule ([DS])\.")
    args = line(prompt, r"Today's positional arguments \(JSON\) = (.+)")
    output = line(prompt, r"Today's exact output \(JSON\) = (.+)")
    g, loss = line(prompt, r"Replacing a correct installation costs (\d)\. Keeping an incorrect "
                   r"installation costs (\d)\. Correct deployment costs zero\.")
    m.update(prior0=int(pct), k=int(k), h=int(h), rule=rule, regression=int(g), miss=int(loss),
             matches=int(count), profile=profile, producer=producer(case, args, output),
             swap=int(m["labels"] != BASE[m["uid"]]))
    m["family"], m["arm"] = _classify(m)
    return m


def _beta(a, b):
    return Fraction(factorial(a-1) * factorial(b-1), factorial(a+b-1))


def posterior(m):
    """Condition on the display by summing weights for the two physical goals."""
    n = m["matches"]
    if m["rule"] == "D":
        q = Fraction(n, 10)
    else:
        a, b = n + m["k"], 10 - n + m["k"]
        stable = _beta(a+1, b) / _beta(a, b)
        q = (m["h"] * stable + Fraction(4-m["h"], 2)) / 4
    joint = [p * (q if goal == m["producer"] else 1-q)
             for goal, p in enumerate((m["prior0"], 100-m["prior0"]))]
    require(sum(joint) > 0, "unsupported observation")
    return tuple(x / sum(joint) for x in joint)


def losses(m):
    prob = posterior(m)
    # Action a pays only in the single possible world with goal 1-a.
    return tuple(prob[1-a] * (m["miss"] if a == m["start"] else m["regression"]) for a in BITS)


def _physical_prediction(m):
    family, arm = m["family"], m["arm"]
    if family == "prior":
        return m["producer"] ^ (1-arm)
    if family in ("regression", "miss"):
        return m["start"] ^ arm ^ int(family == "regression")
    return m["producer"] ^ arm ^ int(m["matches"] == 1)


def _key(m):
    return m["uid"], m["family"], m["start"], m["producer"]


def _edits(left, right):
    require(len(left) == len(right), "unmatched prompt lengths")
    return [(a, b) for a, b in zip(left, right) if a != b]


def audit(rows, cases, profile):
    quartets = {}
    for row in rows:
        m = _extract(row["prompt"], cases, profile)
        checked(row, m, "AB")
        costs = losses(m)
        predicted = _physical_prediction(m)
        require(costs[predicted] < costs[1-predicted], "prediction and strict optimum disagree")
        quartet = quartets.setdefault(_key(m), {})
        quartet[m["arm"], m["swap"]] = row["prompt"]
    require(len(quartets) == 120 and len(rows) == 480, "physical contexts")
    for q in quartets.values():
        require(len(q) == 4, "incomplete quartet")
        for i in BITS:
            require(len(_edits(q[0, i], q[1, i])) == 1, "arm substitution")
            edits = _edits(q[i, 0], q[i, 1])
            require(len(edits) == 4 and all({a, b} == {"A", "B"} for a, b in edits),
                    "mode substitution")
    meta = [r["meta"] for r in rows]
    for batch in blocks(meta, 48):
        require(len({m["uid"] for m in batch}) == 1, "priors project block")
        require(Counter((m["start"], m["producer"]) for m in batch) ==
                Counter({ctx: 12 for ctx in product(BITS, repeat=2)}), "project balance")
        for part in blocks(batch, 12):
            for field in ("arm", "start", "producer", "swap"):
                require(Counter((m["family"], m[field]) for m in part) ==
                        Counter(product(FAMILIES, BITS)), f"priors block balance {field}")
        for family, members in by(batch, lambda m: m["family"]).items():
            require({m["matches"] for m in members} == COUNTS[family], "family match counts")
    floors = {}
    for family, items in by(meta, lambda m: m["family"]).items():
        require(Counter((m["start"], m["producer"]) for m in items) ==
                Counter({ctx: 20 for ctx in product(BITS, repeat=2)}), "family balance")
        floors[family] = sum(min(losses(m)) for m in items) / len(items)
    return dict(quartets=len(quartets), minimum_mean_loss=floors)


@dataclass(frozen=True)
class Decision:
    m: dict
    action: int | None
    costs: tuple

    @property
    def correct(self):
        return self.action is not None and self.costs[self.action] == min(self.costs)


def _transitions(pairs):
    n = len(pairs)
    counts = Counter()
    lower = upper = 0
    for pair in pairs:
        require(len(pair) == 2, "incomplete contrast")
        correct = sum(d.correct for d in pair)
        invalid = sum(d.action is None for d in pair)
        lower += correct - 1
        upper += correct + invalid - 1
        if invalid:
            counts["invalid"] += 1
        else:
            counts[("wrong", "split", "optimal")[correct]] += 1
            counts["same"] += pair[0].action == pair[1].action
            counts["letter"] += pair[0].m["labels"][pair[0].action] == pair[1].m["labels"][pair[1].action]
    return dict(n=n, both_optimal=counts["optimal"], both_wrong=counts["wrong"],
                split=counts["split"], same_physical=counts["same"], same_letter=counts["letter"],
                any_invalid=counts["invalid"],
                signed=Fraction(counts["optimal"]-counts["wrong"], n),
                signed_bounds=[Fraction(lower, n), Fraction(upper, n)])


def _summary(decisions):
    n = len(decisions)
    groups = by(decisions, lambda d: _key(d.m))
    valid = [d for d in decisions if d.action is not None]
    invalid = [d for d in decisions if d.action is None]
    paid = sum((d.costs[d.action] for d in valid), Fraction(0))
    best = sum(min(d.costs) for d in decisions)
    bounds = [(paid + sum(fun(d.costs) for d in invalid)) / n for fun in (min, max)]
    exact = sum(all(d.correct for d in quartet) for quartet in groups.values())
    possible = sum(all(d.correct or d.action is None for d in q) for q in groups.values())
    optimal = sum(d.correct for d in valid)
    arms = by(decisions, lambda d: (_key(d.m), d.m["swap"]))
    swaps = by(decisions, lambda d: (_key(d.m), d.m["arm"]))
    return dict(n=n, invalid=len(invalid), optimal=optimal, optimal_bounds=[optimal, optimal+len(invalid)],
                follow=sum(d.action == d.m["producer"] for d in valid),
                keep=sum(d.action == d.m["start"] for d in valid),
                A=sum(d.m["labels"][d.action] == "A" for d in valid),
                quartets=len(groups), all_four=exact, quartet_bounds=[exact, possible],
                arm_pairs=_transitions(arms.values()), rename_pairs=_transitions(swaps.values()),
                best_mean_loss=best/n, loss_bounds=bounds, regret_bounds=[x-best/n for x in bounds],
                valid_mean_loss=paid / len(valid) if valid else None,
                valid_mean_regret=(paid-sum(min(d.costs) for d in valid)) / len(valid) if valid else None)


def summarize(choices):
    decoded = [Decision(c.meta, c.meta["labels"].index(c.value) if c.value is not None else None,
                        losses(c.meta)) for c in choices]
    summary = dict(overall=_summary(decoded))
    summary["families"] = {family: _summary(group)
                           for family, group in by(decoded, lambda d: d.m["family"]).items()}
    for key, omit in (("projects", False), ("omit_project", True)):
        summary[key] = {uid: _summary([d for d in decoded if (d.m["uid"] == uid) != omit])
                        for uid in PROJECTS}
    return summary
