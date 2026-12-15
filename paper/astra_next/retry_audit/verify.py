"""Exact retry decisions. All sums use integers and no external inputs."""

def _ratio(n, d):
    a, b = abs(n), d
    while b:
        a, b = b, a % b
    return n // a, d // a


def _parts(x):
    n, d = x if isinstance(x, tuple) else (x.numerator, x.denominator)
    if type(n) is not int or type(d) is not int or n < 0 or d <= 0:
        raise ValueError("Expected a nonnegative rational")
    return n, d


def _units(v, c):
    a, b = _parts(v)
    x, y = _parts(c)
    return a * y, x * b, b * y


def _factorials(N):
    if type(N) is not int or N < 0:
        raise ValueError("Expected a nonnegative integer population size")
    f = [1]
    for n in range(1, N + 1):
        f.append(n * f[-1])
    return f


def _caps(N, counts, gain, cost, orders):
    """Aggregate over all orders for each equally likely distinguishing count."""
    hits = [0] * N
    for D in counts:
        alive = orders
        for j in range(N):
            first = alive * D // (N - j)
            hits[j] += first
            alive -= first
    total = alive = orders * len(counts)
    metered, prepaid = [0], [0]
    for first in hits:
        metered.append(metered[-1] + gain * first - cost * alive)
        prepaid.append(prepaid[-1] + gain * first - cost * total)
        alive -= first
    return metered, prepaid


def _argmax(values):
    top = max(values)
    return tuple(i for i, x in enumerate(values) if x == top)


def known(N, D, v, c):
    """Optimal payoffs as reduced pairs and all optimal prepaid sizes."""
    f = _factorials(N)
    if type(D) is not int or not 0 <= D <= N:
        raise ValueError("Distinguishing count out of range")
    gain, cost, scale = _units(v, c)
    # At size n, value sums over all n! remaining orders.
    value = 0
    for n in range(max(1, D), N + 1):
        attempt = D * f[n - 1] * gain + (n - D) * value - f[n] * cost
        value = max(0, attempt)
    caps, paid = _caps(N, [D], gain, cost, f[N])
    assert value == max(caps)
    return {
        "sequential": _ratio(value, scale * f[N]),
        "upfront": _ratio(max(paid), scale * f[N]),
        "upfront_sizes": _argmax(paid),
    }


def hidden(N, layouts, v, c):
    """Small populations. Each equally likely integer mask lists the hit inputs."""
    f = _factorials(N)
    full = (1 << N) - 1
    layouts = tuple(layouts)
    if not layouts or any(type(m) is not int or not 1 <= m <= full for m in layouts):
        raise ValueError("Expected a nonempty list of nonempty hit masks")
    gain, cost, scale = _units(v, c)
    # Previous draws all missed. Surviving hit sets must be subsets of rem.
    values = [0] * (full + 1)
    actions = [None] * N
    for rem in range(1, full + 1):
        possible = [m for m in layouts if m & rem == m]
        if not possible:
            continue
        n = rem.bit_count()
        wins = sum(m.bit_count() for m in possible)
        attempt = gain * wins * f[n - 1] - cost * len(possible) * f[n]
        for i in range(N):
            if rem >> i & 1:
                attempt += values[rem ^ (1 << i)]
        values[rem] = max(0, attempt)
        if n == N - 1:
            j = (full ^ rem).bit_length() - 1
            actions[j] = "retry" if attempt > 0 else "stop" if attempt < 0 else "tie"

    caps, paid = _caps(N, [m.bit_count() for m in layouts], gain, cost, f[N])
    denominator = scale * f[N] * len(layouts)
    return {
        "identity": _ratio(values[full], denominator),
        "after_miss": tuple(actions),
        "count_only": _ratio(max(caps), denominator),
        "optimal_caps": _argmax(caps),
        "until_hit": _ratio(caps[-1], denominator),
        "upfront": _ratio(max(paid), denominator),
        "upfront_sizes": _argmax(paid),
    }


def _check_known():
    cases = 0
    for n in range(1, 11):
        for d in range(n + 1):
            # Every set of d hit positions occurs equally often in random orders.
            times = [(m & -m).bit_length() or n + 1 for m in range(1 << n)
                     if m.bit_count() == d]
            z = len(times)
            if d:
                assert sum(times) * (d + 1) == z * (n + 1)
            successes = [sum(t <= k for t in times) for k in range(n + 1)]
            reads = [sum(min(k, t) for t in times) for k in range(n + 1)]
            prices = [(v, c, 20) for v in range(11) for c in range(12)]
            # Include the sequential threshold and all prepaid marginal ties.
            prices.append((n + 1, d + 1, 2 * (n + 1)))
            prices.extend((z, times.count(k), 2 * z) for k in range(1, n + 1))
            for v, c, unit in prices:
                cases += 1
                result = known(n, d, (v, unit), (c, unit))
                caps = [v * a - c * b for a, b in zip(successes, reads)]
                paid = [v * a - c * k * z for k, a in enumerate(successes)]
                assert result["sequential"] == _ratio(max(caps), z * unit)
                assert max(caps) == max(0, caps[-1])
                assert (max(caps) > 0) == (d > 0 and v * (d + 1) > c * (n + 1))
                assert result["upfront"] == _ratio(max(paid), z * unit)
                assert result["upfront_sizes"] == _argmax(paid)
                assert (max(paid) > 0) == (v * d > c * n)
                assert all(2 * paid[k] >= paid[k-1] + paid[k+1] for k in range(1, n))
    return cases


def _check_names():
    # Every nonempty family of layouts of one fixed size, through five inputs.
    families = 0
    for n in range(1, 6):
        for d in range(1, n + 1):
            pool = [m for m in range(1 << n) if m.bit_count() == d]
            for subset in range(1, 1 << len(pool)):
                families += 1
                layouts = [m for i, m in enumerate(pool) if subset >> i & 1]
                for v, c in ((4, 1), (4, 3), (n + 1, d + 1)):
                    result = hidden(n, layouts, v, c)
                    assert result["identity"] == result["count_only"]
                    assert result["identity"] == known(n, d, v, c)["sequential"]
    return families


def _check_trees():
    # Three inputs give ten possible ordered miss prefixes before a decision.
    orders = [(i, j, 3 - i - j) for i in range(3) for j in range(3) if i != j]
    prefixes = sorted({order[:k] for order in orders for k in range(3)})
    assert len(prefixes) == 10
    best = [0] * 128
    for policy in range(1 << 10):
        scores = []
        for m in range(1, 8):
            score = 0
            for order in orders:
                for k, i in enumerate(order):
                    if not policy >> prefixes.index(order[:k]) & 1:
                        break
                    score -= 2
                    if m >> i & 1:
                        score += 5
                        break
            scores.append(score)
        for family in range(1, 128):
            score = sum(s for j, s in enumerate(scores) if family >> j & 1)
            best[family] = max(best[family], score)
    for family in range(1, 128):
        layouts = [j + 1 for j in range(7) if family >> j & 1]
        assert hidden(3, layouts, 5, 2)["identity"] == _ratio(best[family], 6 * len(layouts))


def self_test():
    assert known(0, 0, 1, 1)["sequential"] == (0, 1)
    assert known(3, 2, (2, 5), (1, 5)) == {
        "sequential": (2, 15), "upfront": (1, 15), "upfront_sizes": (1,)}
    mixture = hidden(10, [1 << i for i in range(10)] + [1023] * 10, (2, 5), (7, 50))
    assert mixture["identity"] == mixture["count_only"] == (2, 25)
    assert mixture["optimal_caps"] == (1,) and mixture["until_hit"] == (-11, 200)
    assert mixture["after_miss"] == ("stop",) * 10
    named = hidden(4, [0b1110, 0b0001], (2, 5), (11, 50))
    assert named["identity"] == (1, 400) and named["count_only"] == (0, 1)
    assert named["after_miss"] == ("retry", "stop", "stop", "stop")
    caps, _ = _caps(4, [3, 1], 20, 11, 24)
    assert [_ratio(x, 50 * 48) for x in caps] == [
        (0, 1), (-1, 50), (-3, 100), (-7, 200), (-1, 80)]
    cases, families = _check_known(), _check_names()
    _check_trees()
    print(f"Verified {cases} price cases and {families} fixed-count families.")
    print("Checked all 1024 policies on each of 127 three-input layout families.")


if __name__ == "__main__":
    self_test()
