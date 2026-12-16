"""Exact binary testing horizons. No observations, simulation, or external inputs."""
import argparse
from fractions import Fraction as F
from functools import cache
import json
from math import comb
from typing import NamedTuple


NULLS = (F(3, 5), F(2, 3), F(31, 42), F(5, 6))
ALT = F(19, 20)
SIZE = F(1, 40)
POWER = F(4, 5)


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def atom(q, n, j):
    """Probability of one specified string with j errors."""
    return q ** (n - j) * (1 - q) ** j


class Cut(NamedTuple):
    n: int
    k: int
    cost_below: F
    power_below: F
    cost_each: F
    power_each: F
    capacity: F

    def risks(self, mass):
        """The boundary mass is measured in equivalent whole strings."""
        check(0 <= mass <= comb(self.n, self.k), "invalid boundary mass")
        return (self.cost_below + self.cost_each * mass,
                self.power_below + self.power_each * mass)

    @property
    def relaxed(self):
        return self.risks(self.capacity)[1]

    def discrete_bound(self, p, bits=0, symmetric=False):
        """An upper bound, possibly unattainable. Zero bits means deterministic."""
        check(isinstance(bits, int) and bits >= 0, "invalid bit budget")
        scale = 2 ** bits
        odds = p / (1 - p)

        def block(j):
            return F(comb(self.n, j) if symmetric else 1, scale)

        step = block(self.k)
        floor = int(self.capacity / step) * step
        keep = floor + (odds / 19) * (self.capacity - floor)
        # If any earlier layer is incomplete, charge one missing decision block.
        if self.k:
            loss = min(block(j) * (19 ** (self.k - j) - odds ** (self.k - j))
                       for j in range(self.k))
            keep = max(keep, self.capacity - loss)
        return self.risks(keep)[1]


def frontier(p, n, size=SIZE):
    """Fill the iid null budget in increasing order of errors."""
    check(0 < p < ALT and 0 <= size < 1 and n >= 0, "invalid testing problem")
    cost = benefit = F(0)
    for j in range(n + 1):
        unit = atom(p, n, j)
        gain = atom(ALT, n, j)
        m = comb(n, j)
        if cost + m * unit > size:
            return Cut(n, j, cost, benefit, unit, gain, (size - cost) / unit)
        cost += m * unit
        benefit += m * gain
    raise ArithmeticError("no boundary")


class Rule(NamedTuple):
    n: int
    k: int
    s: int = 0
    coin: F = F(1)

    def risk(self, q):
        below = sum((comb(self.n, j) * atom(q, self.n, j) for j in range(self.k)), F(0))
        return below + self.coin * comb(self.n - self.s, self.k) * atom(q, self.n, self.k)

    def terminal(self, errors, protected_miss):
        if errors == self.k and not protected_miss:
            return self.coin
        return F(errors < self.k)


def adaptive(p, rule):
    """Optimize over the two conditional laws separately, via backward recursion."""
    @cache
    def visit(i, errors, missed):
        if i == rule.n:
            r = rule.terminal(errors, missed)
            return r, r
        a1, b1 = visit(i + 1, errors, missed)
        a0, b0 = visit(i + 1, errors + 1, missed or i < rule.s)
        return (max(a0, p * a1 + (1 - p) * a0),
                min(b1, ALT * b1 + (1 - ALT) * b0))
    return visit(0, 0, False)


def prove_rule(p, rule):
    risks = (rule.risk(p), rule.risk(ALT))
    check(adaptive(p, rule) == risks, "conditional and iid extrema differ")
    check(risks[0] <= SIZE and risks[1] >= POWER, "witness fails")
    return dict(rule=rule._asdict(), size=risks[0], power=risks[1])


def protected(cut):
    """Search a small family for a witness, with no restriction on the lower bound."""
    if cut.power_below >= POWER:
        return Rule(cut.n, cut.k - 1)
    for s in range(cut.n - cut.k + 1):
        mass = comb(cut.n - s, cut.k)
        if mass <= cut.capacity and cut.risks(mass)[1] >= POWER:
            return Rule(cut.n, cut.k, s)
    raise ArithmeticError("bound inconclusive without a witness")


def finite_bits(p, cut, symmetric=False):
    """Minimum independent fair bits at this horizon, with or without order."""
    for bits in range(65):
        if cut.discrete_bound(p, bits, symmetric) < POWER:
            continue
        block = F(comb(cut.n, cut.k) if symmetric else 1, 2 ** bits)
        mass = int(cut.capacity / block) * block
        size, power = cut.risks(mass)
        check(size <= SIZE and power >= POWER, "finite-bit bound inconclusive")
        if symmetric:
            prove_rule(p, Rule(cut.n, cut.k, 0, mass / comb(cut.n, cut.k)))
        previous = cut.discrete_bound(p, bits - 1, symmetric) if bits else None
        return dict(bits=bits, boundary_strings=mass, size=size, power=power,
                    upper_with_one_fewer_bit=previous)
    raise ArithmeticError("bit search exhausted")


def solve(p):
    """Scan all shorter horizons, including zero. Require a witness at every minimum."""
    cuts = []
    for n in range(101):
        cuts.append(frontier(p, n))
        if cuts[-1].power_below >= POWER:
            break
    else:
        raise ArithmeticError("horizon search exhausted")
    rand = next(c for c in cuts if c.relaxed >= POWER)
    det = next(c for c in cuts if c.discrete_bound(p) >= POWER)
    count = cuts[-1]
    randomized = prove_rule(p, Rule(rand.n, rand.k, 0, rand.capacity / comb(rand.n, rand.k)))
    deterministic = prove_rule(p, protected(det))
    threshold = prove_rule(p, Rule(count.n, count.k - 1))
    randomized["earlier_max"] = max(c.relaxed for c in cuts[:rand.n])
    deterministic["earlier_upper"] = max(c.discrete_bound(p) for c in cuts[:det.n])
    threshold["earlier_max"] = max(c.power_below for c in cuts[:count.n])
    check(max(randomized["earlier_max"], deterministic["earlier_upper"],
              threshold["earlier_max"]) < POWER, "shorter horizon not ruled out")
    return dict(randomized=randomized, deterministic=deterministic, count=threshold,
                bits_at_randomized_minimum=finite_bits(p, rand),
                symmetric_bits_at_randomized_minimum=finite_bits(p, rand, True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact", action="store_true", help="print fractions as JSON strings")
    args = parser.parse_args()
    data = {str(p): solve(p) for p in NULLS}
    if args.exact:
        print(json.dumps(data, sort_keys=True, indent=2, default=str))
        return
    print("null     random-n   deterministic(n,k,s)      size         power      count-n   bits   symmetric")
    for p, result in data.items():
        r, d, c = (result[k] for k in ("randomized", "deterministic", "count"))
        params = tuple(d["rule"][k] for k in ("n", "k", "s"))
        bits = result["bits_at_randomized_minimum"]["bits"]
        sym = result["symmetric_bits_at_randomized_minimum"]["bits"]
        print(f"{p:<8} {r['rule']['n']:>5}       {str(params):>16}    "
              f"{float(d['size']):.9f}  {float(d['power']):.9f}    {c['rule']['n']:>5}    {bits:>3}      {sym:>4}")


if __name__ == "__main__":
    main()
