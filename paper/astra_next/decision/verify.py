"""Check closed forms against finite populations, actions and tree frontiers."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import factorial

from .core import Editor, crossed, frontier, observe, predictive
from .geometry import enumerate_frontiers, hull


def check(ok, context):
    if not ok:
        raise ValueError(context)


def verify_grades():
    """Count target/producer paths and every binary completion of unclassified files."""
    counts = Counter()
    grades = ("A", "B", "rejected", "neither")
    for a, matches in product(range(11), repeat=2):
        population = Counter()
        for target, card in product("A" * a + "B" * (10 - a), range(10)):
            other = "B" if target == "A" else "A"
            population[target, target if card < matches else other] += 1
        choices = []
        p, q = F(a, 10), F(matches, 10)
        for z in "AB":
            n = sum(population[t, z] for t in "AB")
            expected = (F(n, 100), F(population["A", z], n) if n else None)
            check(observe(p, q, z) == expected, (p, q, z))
            choices.append(grades if n else (None,))
            counts["producer_events"] += 1
            counts["impossible_events"] += not n
        for start, fallback, out_a, out_b in product("AB", (False, True), *choices):
            pair = {"A": out_a, "B": out_b}
            got = crossed(p, q, start, pair, regression=3, miss=2, fallback=fallback)
            results = {z: (start if fallback and y == "rejected" else y)
                       for z, y in pair.items()}
            loss = preserved = repaired = 0
            for (target, z), n in population.items():
                if results[z] != target:
                    loss += n * (3 if target == start else 2)
                elif target == start:
                    preserved += n
                else:
                    repaired += n
            # Evaluate complete mappings producer -> program, using only raw counts.
            risks = {}
            for x, y in product("AB", repeat=2):
                actions = {"A": x, "B": y}
                risks[x, y] = sum(n * (3 if t == start else 2)
                                  for (t, z), n in population.items() if actions[z] != t)
            possible = [r for (x, y), r in risks.items()
                        if results["A"] in (x, None, "neither", "rejected")
                        and results["B"] in (y, None, "neither", "rejected")]
            oracle = min(risks.values())
            expected = (preserved, repaired, loss, oracle, min(possible) - oracle,
                        max(possible) - oracle, loss - max(possible), loss - min(possible))
            measured = (got.preserved, got.repaired, got.loss, got.oracle, got.selection_low,
                        got.selection_high, *got.execution_bounds)
            check(tuple(100 * x for x in measured) == expected, (p, q, start, pair, fallback))
            counts["crossed_scores"] += 1
    return counts


def verify_editor():
    """Each entry is four possible reply cards per state and a price in twentieths."""
    # S means same, D different, - no reply. Include informative silence and inversion.
    channels = (("SSSS", "DDDD", 0), ("SSS-", "DDD-", 3), ("SSSS", "DDDD", 10),
                ("SSD-", "DDS-", 2), ("SD--", "SD--", 0), ("SS--", "S---", 1),
                ("DDD-", "SSS-", 3))
    # Regression cost, miss cost and edit fee (only the fee is in twentieths).
    costs = ((0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 0), (3, 1, 0), (1, 3, 0),
             (1, 1, 3), (2, 3, 20))
    counts = Counter()
    actions = ("KEEP", "EDIT")
    for files, fallback, (g, m, fee) in product(
            combinations_with_replacement("SDNR", 3), (False, True), costs):
        editor = Editor(*[F(files.count(code), 3) for code in "SDR"],
                        fallback=fallback, regression=g, miss=m, overhead=F(fee, 20))
        for same, other, price in channels:
            channel = tuple((F(same.count(r), 4), F(other.count(r), 4)) for r in "SD-")
            for i in range(11):
                w, c = F(i, 10), F(price, 20)
                answer = editor.solve(w, c, channel)
                paths = {r: [0, 0, 0] for r in "SD-"}
                for target, n, available in (("S", i, same), ("D", 10 - i, other)):
                    penalty = 20 * (g if target == "S" else m)
                    for reply, file in product(available, files):
                        installed = "S" if fallback and file == "R" else file
                        paths[reply][0] += n * penalty * (target != "S")
                        paths[reply][1] += n * (fee + penalty * (target != installed))
                        paths[reply][2] += n
                # Enumerate 2 immediate policies and all 2^3 continuations.
                units = 10 * 4 * 3 * 20
                keep, edit = (sum(v[j] for v in paths.values()) for j in range(2))
                with_reply = min(sum(v[j] for v, j in zip(paths.values(), plan, strict=True))
                                 for plan in product(range(2), repeat=3))
                ask = with_reply + price * 10 * 4 * 3
                continuation = tuple(actions[y < x] if n else None for x, y, n in paths.values())
                expected = (F(keep, units), F(edit, units), F(ask, units),
                            F(min(keep, edit) - with_reply, units), actions[edit < keep],
                            "ASK" if ask < min(keep, edit) else actions[edit < keep], continuation)
                check(answer == expected and (w < editor.threshold) == (edit < keep),
                      (files, fallback, editor, channel, w, answer, expected))
                counts["decision_problems"] += 1
                if "D" not in same and "S" not in other and same.count("-") == other.count("-"):
                    band = editor.ask_band(c, F(same.count("S"), 4))
                    inside = bool(band and band[0] < w < band[1])
                    check(inside == (ask < min(keep, edit)), ("band", editor, w, c))
                    counts["ask_band_checks"] += 1
    return counts


def verify_predictive():
    """Integrate theta^a (1-theta)^b on [0,1] for integer exponents."""
    def integral(a, b):
        return F(factorial(a) * factorial(b), factorial(a + b + 1))

    n = 0
    for alpha, beta, sample in product((1, 2, 5), (1, 3, 5), range(11)):
        for hits in range(sample + 1):
            a, b = alpha - 1 + hits, beta - 1 + sample - hits
            ratio = integral(a + 1, b) / integral(a, b)
            for retained in (0, F(1, 4), 1):
                calc = predictive(hits, sample, alpha, beta, retained)
                check(calc == retained * ratio + (1 - retained) * F(1, 2), "prediction")
                n += 1
    return {"predictive_checks": n}


def verify_frontiers():
    data = enumerate_frontiers()
    n = 0
    for kind in ("full", "fixed", "adaptive"):
        for a, b in product(range(16), repeat=2):
            maximum = max(a * x + b * y for x, y in data[kind])
            check(maximum == 150 * frontier(a, b, four=kind != "full"), (a, b, kind))
            n += 1
    check(hull(data["adaptive"]) == hull(data["fixed"]), "different convex frontiers")
    check((120, 40) in data["adaptive"] and (120, 40) not in data["fixed"], "adaptivity")
    return dict(weighted_frontier_checks=n, fixed_projections=data["projections"],
                optimal_projections=data["attaining_all"])


def verify():
    checks = {}
    for f in (verify_grades, verify_editor, verify_predictive, verify_frontiers):
        checks.update(f())
    return checks


if __name__ == "__main__":
    print(verify())
