"""Independent exact check of a forced-retention question policy. No data inputs."""
from fractions import Fraction as Q
from itertools import combinations, product


OFFERS = {"open": (8, 20), "cheap": (8, 5), "standard": (8, 20),
          "expensive": (8, 45), "unavailable": (0, 20)}
FAULT = (1, 4, 5, 6, 9)


def require(ok):
    if not ok:
        raise ValueError("invalid game or certificate")


def game(b, a, c):
    """Exact regrets under a fixed ticket. Action order KEEP, SWITCH, ASK."""
    require(0 <= b <= 1 and 0 <= a <= 1 and c >= 0)
    rows = []
    # Goal 0 is served by retention, goal 1 by a successful change.
    for ticket in (1, 0, None):  # repairs, retains, fails both
        costs = [Q(0), Q(0), c, c]
        for (goal, prob), (timely, chance) in product(enumerate((1-b, b)), enumerate((1-a, a))):
            delivered = (0, ticket, ticket if timely and goal else 0, 0)
            for i, value in enumerate(delivered):
                costs[i] += prob * chance * (goal != value)
        require(costs[3] >= costs[0])  # repeating a log is dominated
        rows.append(tuple(loss - min(costs) for loss in costs[:3]))
    r, k, f = rows
    require(all(u <= v for u, v in zip(k, f)))
    return tuple(zip(r, f))


def certify(games, policies, weight):
    """Upper bound from a policy, lower bound from one distribution on tickets."""
    require(len(games) == len(policies) > 0 and 0 <= weight <= 1)
    fees = [Q(0), Q(0)]
    floor = Q(0)
    for row, policy in zip(games, policies):
        require(len(policy) == 3 and min(policy) >= 0 and sum(policy) == 1)
        floor += min(weight*r + (1-weight)*f for r, f in row)
        for j in (0, 1):
            fees[j] += sum(mass * col[j] for col, mass in zip(row, policy))
    require(max(fees) == floor)
    return floor / len(games)


def one(b, a, c):
    """Check the one-row candidate against an explicit adversary."""
    v = max(Q(0), 2*b-1, a*b-c)
    x = y = t = Q(0)
    if v > 0:
        if c >= a*(1-b):
            x, t = v/b, (1-b)/b
        elif v <= a*b:
            y, t = v/(a*b), c/(a*b)
        else:
            y = (1-v/b)/(1-a)
            x, t = 1-y, (1-b-c)/(b*(1-a))
    value = certify([game(b, a, c)], [(1-x-y, x, y)], t)
    require(b*(x+a*y) == v and value == (1-b)*x + c*y)
    return value


def shared(games):
    """Solve a common-ticket game via the lower envelope of affine functions."""
    weights = {Q(0), Q(1)}
    for row in games:
        for (r, f), (s, g) in combinations(row, 2):
            slope = (r-f) - (s-g)
            if slope and 0 <= (g-f)/slope <= 1:
                weights.add((g-f)/slope)

    def line(col, t):
        return col[1] + t*(col[0]-col[1])

    t = max(sorted(weights), key=lambda w: sum(min(line(c, w) for c in row) for row in games))
    extreme = []
    for row in games:
        low = min(line(c, t) for c in row)
        active = [(r-f, i) for i, (r, f) in enumerate(row) if line((r, f), t) == low]
        extreme.append((min(active), max(active)))
    left, right = (sum(pair[j][0] for pair in extreme) for j in (0, 1))
    # Mix the two optimal columns to equalize R and F unless a pure side suffices.
    p = Q(1) if left >= 0 else Q(0) if right <= 0 else right/(right-left)
    policies = [tuple(p*(i == lo[1]) + (1-p)*(i == hi[1]) for i in range(3))
                for lo, hi in extreme]
    return certify(games, policies, t), t, policies


def offer(name):
    a, c = OFFERS[name]
    return [(Q(n, 10), Q(a, 10), Q(c, 100)) for n in FAULT]


def nominal(games):
    """Worst expected regret of optimizing as if every change repaired."""
    columns = [min(row, key=lambda col: col[0]) for row in games]
    return max(map(sum, zip(*columns))) / len(games)


def run():
    """Print analytical bounds in 100-point units, with a certificate for each."""
    all_games = []
    for name in OFFERS:
        inputs = offer(name)
        games = [game(*pars) for pars in inputs]
        all_games.extend(games)
        single = [one(*pars) for pars in inputs]
        value, t, policies = shared(games)
        print(name, "nominal", 100*nominal(games), "mean separate", 100*sum(single)/len(single),
              "shared", 100*value, "R weight", t)
        print("   KEEP / SWITCH / ASK", *[" / ".join(map(str, p)) for p in policies], sep="   ")
    value, t, _ = shared(all_games)
    print("shared over all five", 100*value, "R weight", t)


if __name__ == "__main__":
    run()
