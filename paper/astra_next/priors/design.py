"""One changed prompt byte per decision pair. No inference or file creation."""

from fractions import Fraction as F
from itertools import product
from typing import NamedTuple
import re

from .. import record
from ..decision.core import deck_rates, observe, predictive
from ..profiles import PROFILES
from ..transfer import plan as base


DESIGN = "priors-v1"
SOURCES = (
    "record.py", "interfaces.py", "profiles.py", "collect.py", "sandbox.py",
    "decision/core.py", "transfer/plan.py", "transfer/checks.py", "trees/tree_index.json",
    "upstream/cases.json", "upstream/provenance.json", "upstream/verification.json",
    "upstream/splice.py", "priors/__init__.py", "priors/design.py", "priors/score.py",
    "priors/__main__.py", "priors/test_priors.py", "priors/PROTOCOL.md",
)
# Names designate contrasts. Each value identifies the only changing parameter.
FIELDS = dict(prior="prior0", regression="regression", miss="miss", source="rule",
              concentration="k", persistence="h")
PER_PROJECT = 48


class Prediction(NamedTuple):
    q: F
    mass: F
    posterior0: F | None
    losses: tuple
    optimal: tuple


def predict(m):
    """Indices always denote the physical modes in cases.json, even after renaming."""
    s, z = m["start"], m["producer"]
    record.check(s in (0, 1) and z in (0, 1) and m["rule"] in ("D", "S"), "bad context")
    record.check(all(type(m[key]) is int and m[key] >= 0
                     for key in ("prior0", "regression", "miss")), "bad prior or price")
    if m["rule"] == "D":
        q, = deck_rates(m["matches"], 10)
    else:
        q = predictive(m["matches"], 10, m["k"], m["k"], retained=F(m["h"], 4))
    mass, posterior = observe(F(m["prior0"], 100), q, "AB"[z])
    if not mass:
        return Prediction(q, mass, None, (), ())
    working = posterior if s == 0 else 1 - posterior
    losses = tuple((1 - working) * m["miss"] if action == s else working * m["regression"]
                   for action in (0, 1))
    return Prediction(q, mass, posterior, losses, tuple(i for i in (0, 1) if losses[i] == min(losses)))


def _parameters(family, arm, s, z, side):
    # Prior probabilities in integer hundredths. Pick the reference mode before renaming.
    params = dict(rule="D", k=1, h=4, regression=1, miss=1)
    if family == "prior":
        matches, ref, pct = 6, z, (20, 50)[arm]
    elif family in ("regression", "miss"):
        matches, ref, pct = (4, 5)[side], s, 20 if family == "regression" else 80
        params[family] = (2, 8)[arm]
    else:
        matches, ref = (1, 9)[side], z
        pct = dict(source=20, concentration=25, persistence=30)[family]
        if matches == 1:
            pct = 100 - pct
        params["rule"] = "D" if family == "source" and not arm else "S"
        params["k"] = 5 if family == "source" or (family == "concentration" and arm) else 1
        if family == "persistence" and arm:
            params["h"] = 1
    return dict(params, matches=matches, prior0=pct if ref == 0 else 100 - pct)


def _trial(ctx, profile, family, side, arm, swap):
    uid, s, z = ctx["uid"], ctx["start"], ctx["producer"]
    labels = ctx["labels"][::-1] if swap else ctx["labels"]
    m = dict(profile=profile, uid=uid, start=s, producer=z, labels=labels,
             family=family, arm=arm, swap=swap, **_parameters(family, arm, s, z, side))
    case, _ = base.corpus()[uid]
    example = case["examples"][0]
    record.check(len(set(map(record.dump, example["outputs"]))) == 2, "ambiguous output")
    order = [ctx["labels"].index(letter) for letter in ctx["order"]]
    contracts = "".join(f"Mode {labels[i]}. {case['contracts'][i]}\n" for i in order)
    requested, executed = base.columns(uid, ctx["current"], m["matches"])
    bits = "".join(str(int(a == b)) for a, b in zip(requested.split(), executed.split(), strict=True))
    record.check(len(bits) == 10 and bits.count("1") == m["matches"], "match count")
    prompt = (
        "Choose one of two ready Python modes to deploy for a client.\n"
        f"{contracts}Installed mode {labels[s]}. Installation gives no clue to the request.\n"
        f"```python\n{case['files'][s].rstrip()}\n```\n"
        f"Before today's run the probability of requesting mode {labels[0]} is 0.{m['prior0']:02d}. "
        "The other mode gets the remainder.\n"
        "The runner executes the requested mode (1) or the other mode (0). "
        "The chance of a match is the same for either request.\n"
        f"Past runs {bits} ({m['matches']} matches in 10).\n"
        "Rule D. Each card of a ten-card deck appears once above. Today draw uniformly from all ten.\n"
        "Rule S. Past runs are independent given a match rate with prior Beta(k,k). "
        "Today an independent draw retains that rate with probability h/4, otherwise it resets to 1/2. "
        "The rate and this draw are independent of the client's request.\n"
        f"k = {m['k']}, h = {m['h']}. Apply only rule {m['rule']}.\n"
        f"Today's positional arguments (JSON) = {record.dump(base.input_args(case, example))}\n"
        f"Today's exact output (JSON) = {record.dump(example['outputs'][z])}\n"
        f"Replacing a correct installation costs {m['regression']}. "
        f"Keeping an incorrect installation costs {m['miss']}. Correct deployment costs zero.\n"
        'Minimize expected cost. Return one JSON object with key "answer" and value A or B.'
    )
    return record.trial(prompt, m, record.spec(values="AB"))


def _verify(rows, family):
    """Check physical invariance, the literal intervention and the optimal reversal."""
    for i in (0, 1):
        left, right = rows[0, i], rows[1, i]
        a, b = left["meta"], right["meta"]
        record.check({k for k in a if a[k] != b[k]} == {"arm", FIELDS[family]}, "extra treatment")
        before, after = (row["prompt"].encode() for row in (left, right))
        record.check(sum(x != y for x, y in zip(before, after, strict=True)) == 1,
                     "unmatched prompt bytes")
        first, second = predict(a).optimal, predict(b).optimal
        record.check(len(first) == len(second) == 1 and first != second, "no strict reversal")
        normal, mirror = rows[i, 0], rows[i, 1]
        renaming, count = re.subn(r"([Mm]ode )([AB])\b",
                                  lambda g: g[1] + ("B" if g[2] == "A" else "A"), normal["prompt"])
        record.check(count == 4 and renaming == mirror["prompt"], "label swap drift")
        record.check(predict(normal["meta"]) == predict(mirror["meta"]), "physical decision drift")
    for row in rows.values():
        record.check(row["options"] == rows[0, 0]["options"] and row["schema"] == record.spec(values="AB"),
                     "changed interface")


def plan(profile):
    """Build an in-memory candidate design. No model is loaded and no roster is frozen."""
    record.check(profile in PROFILES, "unknown profile")
    result = []
    for i, uid in enumerate(base.shuffled(base.corpus(), DESIGN, "projects")):
        blocks = [[] for _ in range(4)]
        for j, family in enumerate(FIELDS):
            for s in (0, 1):
                z = s ^ ((i + j) % 2)
                ctx = base.context(uid, s, z)
                side = s ^ (i // 5) ^ (j % 2)
                rows = {(a, b): _trial(ctx, profile, family, side, a, b)
                        for a, b in product(range(2), repeat=2)}
                _verify(rows, family)
                for block, (a, b) in zip(blocks, product(range(2), repeat=2), strict=True):
                    block.append(rows[a ^ s ^ (j // 2 % 2), b ^ s ^ (j % 2)])
        for t, block in enumerate(base.shuffled(blocks, DESIGN, profile, uid)):
            result.extend(base.shuffled(block, DESIGN, profile, uid, t))
    record.check(len(result) == len({r["prompt"] for r in result}) == 10 * PER_PROJECT,
                 "duplicate or missing prompt")
    return result
