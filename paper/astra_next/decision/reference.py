"""Generate or check the synthetic examples and the finite decision frontiers."""

import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from .core import Editor, crossed, deck_rates, observe, predictive, replies, score
from .geometry import enumerate_frontiers, hull


OUTPUT = Path(__file__).with_suffix(".json")
LEVELS = tuple(F(i, 10) for i in (1, 4, 5, 6, 9))
AVAILABILITY = F(4, 5)
PRICE = F(1, 5)
EDIT = dict(other=F(1, 2), rejected=F(3, 10))
EDITORS = {"menu": Editor(), "strict": Editor(**EDIT),
           "fallback": Editor(**EDIT, fallback=True),
           "fallback_fee": Editor(**EDIT, fallback=True, overhead=F(1, 10))}


def budget(editor):
    rows = [editor.solve(w, PRICE, replies(AVAILABILITY)) for w in LEVELS]
    chosen = [w for w, row in zip(LEVELS, rows, strict=True) if row.optimal == "ASK"]
    never = sum(min(row.keep, row.edit) for row in rows) / len(rows)
    always = sum(row.ask for row in rows) / len(rows)
    best = sum(min(row.keep, row.edit, row.ask) for row in rows) / len(rows)
    matched = never + F(len(chosen), len(rows)) * (always - never)
    return dict(edit_below=editor.threshold, ask_between=editor.ask_band(PRICE, AVAILABILITY),
                ask_at=chosen, never=never, always=always, optimal=best, matched=matched)


def example(prior, q, start, producer, *, binding=None, **costs):
    mass, posterior = observe(prior, q, producer)
    if binding is not None and (binding not in ("A", "B") or not mass):
        raise ValueError("binding requires a possible original display and a known owner")
    target_a = posterior if binding is None else F(binding == "A")
    label = None
    if target_a is not None:
        w = target_a if start == "A" else 1 - target_a
        opposite = "B" if start == "A" else "A"
        label = opposite if w < Editor(**costs).threshold else start
    return dict(prior=prior, q=q, start=start, producer=producer, **costs, mass=mass,
                posterior_a=posterior, binding=binding, effective_a=target_a, choose=label)


def contrasts():
    cases = {}
    for z, other in (("A", "B"), ("B", "A")):
        p = F(1, 5) if z == "A" else F(4, 5)
        cases["majority_" + z] = example(p, F(3, 5), z, z)
        cases["high_regression_" + z] = example(p, F(3, 5), z, z, regression=3)
        prior = F(1, 4) if z == "A" else F(3, 4)
        cases["known_" + z] = example(prior, F(9, 10), z, z)
        cases["unknown_" + z] = example(prior, predictive(9, 10), z, z)
        cases["skeptical_" + z] = example(prior, predictive(9, 10, 5, 5), z, z)
        cases["stale_" + z] = example(prior, predictive(9, 10, retained=F(1, 4)), z, z)
        cases["observational_" + z] = example(F(1, 2), F(9, 10), other, z)
        for owner in "AB":
            cases[f"producer_{z}_owner_{owner}"] = example(
                F(1, 2), F(9, 10), other, z, binding=owner)
    cases["impossible"] = example(0, 1, "B", "A")
    return cases


def make():
    w, price, channel = F(2, 5), F(23, 100), replies(AVAILABILITY)
    plans = {name: model.solve(w, price, channel)._asdict() for name, model in EDITORS.items()}
    geometry = enumerate_frontiers()
    for mode in ("full", "fixed", "adaptive"):
        points = geometry[mode]
        geometry[mode] = dict(vertices=hull(points), efficient=points)
    return {
        "status": "Analytic examples and schedule enumeration only. No model responses.",
        "contrasts": contrasts(),
        "possible_rates_4_of_6_shown": deck_rates(4, 6),
        "editors": {name: vars(editor) for name, editor in EDITORS.items()},
        "single_decision": dict(working=w, price=price, availability=AVAILABILITY, plans=plans),
        "question_budget": dict(working=LEVELS, price=PRICE, availability=AVAILABILITY,
                                policies={k: budget(v) for k, v in EDITORS.items()}),
        "two_scores": {result: score(w, "B", result)._asdict()
                       for result in ("A", "B", "neither", "rejected")},
        "copy_producer": crossed(F(1, 5), F(3, 5), "A", {"A": "A", "B": "B"})._asdict(),
        "quad60": geometry,
    }


def render():
    return (json.dumps(make(), default=str, indent=2, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    payload = render()
    if parser.parse_args().write:
        OUTPUT.write_bytes(payload)
    if OUTPUT.read_bytes() != payload:
        raise SystemExit("The decision reference differs from the generated examples.")
    print("Verified", OUTPUT.name, len(payload), "bytes")
