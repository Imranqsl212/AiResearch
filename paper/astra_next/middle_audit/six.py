"""Six-query support bound. Standard library, no external files or data."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product


def require(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def witness():
    # Each side has five positions. Opposite pairs have offsets 0,1 and 2,3.
    rows = [31 ^ (1 << i) ^ extra for i in range(10)
            for extra in (0, 3 << (5 if i < 5 else 0), 12 << (5 if i < 5 else 0))]
    require(len(set(rows)) == 30 and Counter(w.bit_count() for w in rows) == {4: 15, 6: 15},
            "witness format")
    columns = [sum(1 << k for k, w in enumerate(rows) if w >> j & 1) for j in range(10)]
    low = sum(1 << k for k, w in enumerate(rows) if w.bit_count() == 4)

    @cache
    def errors(s, d):
        best = min((s & low).bit_count(), (s & ~low).bit_count())
        if d and best:
            for col in columns:
                a = s & col
                if a and a != s:
                    best = min(best, errors(a, d-1) + errors(s ^ a, d-1))
                    if not best:
                        break
        return best

    full = (1 << len(rows))-1
    loss = [errors(full, d) for d in range(8)]
    require(loss[6:] == [1, 0], "witness depth")
    # One deletion per orbit under exchanging sides, edges and endpoints.
    for k in (0, 1, 12, 13):
        require(errors(full ^ (1 << k), 6) == 0, "one-deletion orbit")
    errors.cache_clear()
    print("Witness mistakes at depths 0 to 7", loss)


def level(n, k):
    return tuple(w for w in range(1 << n) if w.bit_count() == k)


def hard_two(low, high, n=6):
    """For each first test, intersect opposite-label XORs in the two branches."""
    conflicts = [(a ^ b, a & b) for a in low for b in high]
    for j in range(n):
        bit = 1 << j
        zero = one = (1 << n)-1
        for xor, common in conflicts:
            if not xor & bit:
                if common & bit:
                    one &= xor
                else:
                    zero &= xor
        if zero and one:
            return False
    return True


def shapes(a):
    """Five hard rows on six positions. Anchor a low-high pair by its overlap."""
    pool = level(6, a) + level(6, a+2)
    first = (1 << a)-1
    seen = set()
    for overlap in range(a+1):
        other = (1 << overlap)-1 + (((1 << (a+2-overlap))-1) << a)
        rest = [w for w in pool if w != first and w != other]
        for add in combinations(rest, 3):
            rows = tuple(sorted((first, other, *add)))
            if rows in seen:
                continue
            low = [w for w in rows if w.bit_count() == a]
            if not hard_two(low, set(rows) - set(low)):
                continue
            yield rows
            for p in permutations(range(6)):
                seen.add(tuple(sorted(sum(1 << p[j] for j in range(6) if w >> j & 1)
                                      for w in rows)))


def seven_bits():
    trials = 0
    for a in (1, 2):
        shapes_a = list(shapes(a))
        require(len(shapes_a) == a, "six-bit shapes")
        child, opposite = ((64, 0) if a == 1 else (0, 64))
        for base in shapes_a:
            for extra in combinations(level(6, 3-a) + level(6, 5-a), 3):
                rows = [w | child for w in base] + [w | opposite for w in extra]
                trials += 1
                for bit in level(7, 1):
                    def branch(value):
                        part = [w for w in rows if w & bit == value]
                        return hard_two([w for w in part if w.bit_count() == 2],
                                        [w for w in part if w.bit_count() == 4], 7)
                    if not branch(0) and not branch(bit):
                        break
                else:
                    raise ArithmeticError(f"hard eight-row set {rows}")
    require(trials == 9260, "completion count")
    print("Seven-bit completions excluded", trials)

def obligations():
    """Minimal (other low, other high) counts at the distinguished bit."""
    one = [w for w in level(6, 3) if w & 1]
    zero = [w for w in level(6, 3) if not w & 1]
    choices = {(0, 4): [(1, 2), (3, 1)], (1, 4): [(0, 0)]}
    for fixed, h in product(range(2), range(4)):
        frontier = []
        limit = len(zero)+1
        for x in range(6):
            low = ([1] if fixed else []) + [2 << j for j in range(x)]
            if not low:
                continue
            for y in range(limit):
                if any(hard_two(low, s+t) for s in combinations(one, h)
                       for t in combinations(zero, y)):
                    frontier.append((x, y))
                    limit = y
                    break
        require(frontier and all(fixed+x > 2 or h+y >= 4 for x, y in frontier),
                "hard branch with two or fewer lows and fewer than four highs")
        choices[fixed, h] = frontier
    return choices


def five_positions():
    charges = ((0, 1), (1, 0), (1, 1), (2, 1), (1, 2))
    choices = obligations()

    @cache
    def costs(i, j):
        left = choices[j] if i[0]*i[1] < 2 else [(0, 0)]
        right = choices[i] if j[0]*j[1] < 2 else [(0, 0)]
        options = [(max(x, u), max(y, v)) for (x, y), (u, v) in product(left, right)]
        return [min(a*x + b*y for x, y in options) for a, b in charges]

    table = {}
    for x in range(6):
        for present in combinations_with_replacement(range(5), x):
            for absent in combinations_with_replacement(range(5), 5-x):
                states = [(1, j) for j in present] + [(0, j) for j in absent]
                totals = list(map(sum, zip(*(costs(*pair) for pair in combinations(states, 2)))))
                start = sum(present) + sum(absent)
                for u in range(start, 30-x):
                    for c in range(x+u+totals[0], 30):
                        budget = c-x-u
                        need = max((t-b*budget+a-1)//a for (a, b), t in zip(charges[1:], totals[1:]))
                        if need <= 29-c:
                            table[x, c, u] = min(need, table.get((x, c, u), 100))
    floors = [min((c for d, c, u in table if d == x), default=None) for x in range(6)]
    require(floors == [None, None, 19, 15, 12, 13], "five-position floors")
    for (_, c, u), v in table.items():
        for (_, d, t), w in table.items():
            require(c+d != 29 or v > t or w > u, "compatible complementary budgets")
    print("Five-position bounds", len(table), "floors", floors)
    return table

def profiles(table):
    for h in (0, 1):
        for l in range(6, 16):
            for r in range(4*(1-h), 30-h-l):
                H = 29-h-l-r
                for u in range(H+1):
                    A = H-u
                    if 4*A < 40-2*r:
                        continue
                    states = []
                    for d, a in product(range(2, 6), range(min(u, 4)+1)):
                        for n in range(min(A, 10-d-a)+1):
                            k = max(0, table.get((d, d+H-a, u-a+n), 100)-l+d)
                            if k <= r and d+a+n+k <= 10:
                                states.append((d, a, n, k))
                    if not states:
                        continue
                    for p, q, s in product((1, 2), (1, 2), (0, 1)):
                        lower = min(p*d - q*a + s*n for d, a, n, k in states)
                        if 6*lower > p*2*l - q*u + s*2*A:
                            break
                    else:
                        require(h == 1 and r <= 1, "unresolved profile")
                        yield l, r, u, A, states


def prices(table):
    """Minimum charge over possible local incidences for each graph vertex."""
    result = defaultdict(list)
    for l, r, u, A, states in profiles(table):
        costs = {}
        for degree, b, z in product(range(2, 6), range(3), range(2)):
            best = 1000
            for d, a, n, k in states:
                if d != degree or k > z:
                    continue
                e = max(n, b*(4-a))
                if 3*(e-n) <= 4*A-40+2*r and d+z+a+e <= 10:
                    best = min(best, 4*e + 3*a)
            costs[degree, b, z] = best
        result[l, r].append((8*A + 3*u, costs))
    require(sum(map(len, result.values())) == 37, "profile count")
    print("Profiles for (internal lows, outside lows)", {k: len(v) for k, v in sorted(result.items())})
    return result


def final_check(costs):
    vertices = range(6)
    edges = list(combinations(vertices, 2))
    triples = list(combinations(vertices, 3))
    screened = cases = tests = 0
    margin = 1000
    for mask in range(1 << 15):
        if mask.bit_count() > 9:
            continue
        missing = [e for j, e in enumerate(edges) if mask >> j & 1]
        l = 15-len(missing)
        degrees = [5-sum(i in e for e in missing) for i in vertices]
        if min(degrees) < 2:
            continue
        screened += 1
        holes = [t for t in triples if all(e in missing for e in combinations(t, 2))]
        # All labeled graphs, so we may fix the skipped triple by relabeling.
        for r, skip in enumerate(((), (0, 1, 2))):
            if (l, r) not in costs or any(t != skip for t in holes):
                continue
            cases += 1
            types = []
            for i in vertices:
                hits = [set(e) for e in missing if i not in e and {i, *e} != set(skip)]
                b = 2 if any(x.isdisjoint(y) for x, y in combinations(hits, 2)) else int(bool(hits))
                types.append((degrees[i], b, int(i in skip)))
            for cap, local in costs[l, r]:
                tests += 1
                delta = sum(local[t] for t in types) - cap
                require(delta > 0, f"matching charge inconclusive on {missing}, {skip}")
                margin = min(margin, delta)
    require((screened, cases, tests, margin) == (12068, 9089, 24594, 1), "final tally")
    print("Labeled graphs, cases, charges, minimum gap", screened, cases, tests, margin)


if __name__ == "__main__":
    witness()
    seven_bits()
    final_check(prices(five_positions()))
