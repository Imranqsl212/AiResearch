"""Independent checks from the design descriptions. Imports no other study code."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product, permutations
import json
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent


def check(test, message):
    if not test:
        raise ValueError(message)


def designs():
    """Build the 3 by 3 grid, cyclic pairings and both full comparison blocks independently."""
    points = range(9)
    lines = [{i for i in points if (x * (i // 3) + y * (i % 3)) % 3 == t} | {9}
             for x, y in ((0, 1), (1, 0), (1, 1), (1, 2)) for t in range(3)]
    rectangles = [{3*i+j for i in I for j in J}
                  for I in combinations(range(3), 2) for J in combinations(range(3), 2)]
    crosses = [{j for j in points if (j // 3 == i // 3) != (j % 3 == i % 3)} for i in points]
    small = {tuple(int(i in b) for i in range(10)) for b in lines + rectangles + crosses}
    quad = small | {tuple(1-x for x in w) for w in small}

    left, right = (0, 2, 3, 5, 8), (1, 4, 6, 7, 9)
    full = {w for w in product(range(2), repeat=10) if sum(w) in (4, 6)}
    balanced = {w for w in full if sum(w[j] for j in right) * 2 == sum(w)}
    cycle = {w for w in balanced if any(all(w[left[i]] == w[right[(i+s) % 5]]
                                            for i in range(5)) for s in (0, 3))}
    check([len(group) for group in (quad, cycle, full, balanced)] == [60, 40, 420, 200], "sizes")

    # Compare the independently constructed rows with both checked-in schedules.
    src = HERE.parent
    stock = json.loads((src / "identification" / "decks.json").read_bytes())["decks"]["quad60"]
    check(Counter(tuple(map(int, o["bits"])) for o in stock) == Counter(quad), "grid mismatch")
    check(all(o["agreements"] == o["bits"].count("1") and o["follow"] is (o["agreements"] == 6)
              for o in stock), "stored labels")
    balanced_source = json.loads((src / "balanced_history" / "schedules.json").read_bytes())
    req, draws = balanced_source["requested"], balanced_source["blocks"]["cycle40"]
    check(req == "ABAABABBAB" and all(len(w) == 10 and set(w) == {"A", "B"} for w in draws), "format")
    check(Counter(tuple(int(x == y) for x, y in zip(req, w)) for w in draws) == Counter(cycle),
          "cyclic mismatch")
    return {"quad60": quad, "cycle40": cycle, "full420": full, "balanced200": balanced}


def orbit(quad):
    """Four generators suffice to make the query cost and accuracy equal across input rows."""
    steps = (
        (1, 2, 0, 4, 5, 3, 7, 8, 6, 9),
        (3, 4, 5, 6, 7, 8, 0, 1, 2, 9),
        (0, 7, 5, 4, 2, 6, 8, 3, 1, 9),
        (9, 2, 1, 3, 7, 8, 6, 4, 5, 0),
    )
    group = {tuple(range(10))}
    stack = list(group)
    while stack:
        a = stack.pop()
        for b in steps:
            p = tuple(a[i] for i in b)
            if p not in group:
                group.add(p)
                stack.append(p)
    check(len(group) == 720, "permutation group")
    for word in quad:
        dist = Counter(tuple(word[j] ^ flip for j in perm)
                       for flip in (0, 1) for perm in group)
        check(dist == Counter({w: 24 for w in quad}), "unequal mass after relabeling")


def compressed_grid(words):
    """Recover the hand-checkable table by projection, with complete state deduplication."""
    states = set()
    for mask in range(1024):
        selected = [j for j in range(10) if mask & (1 << j)]
        groups = {}
        for w in words:
            key = tuple(w[j] for j in selected)
            groups.setdefault(key, set()).add(w)
        states.update(map(frozenset, groups.values()))

    signature = {}
    for group in sorted(states, key=len):
        count = sum(sum(w) == 6 for w in group)
        minority = min(count, len(group)-count)
        if minority == 0:
            signature[group] = ()
            continue
        branches = set()
        for j in range(10):
            yes = frozenset(w for w in group if w[j])
            no = group - yes
            if yes and no:
                branches.add(tuple(sorted((signature[yes], signature[no]))))
        signature[group] = (len(group), minority, tuple(sorted(branches)))

    classes = Counter(signature.values())
    del classes[()]
    check(len(classes) == 14, "mixed state types")
    costs = ((10, 1), (43, 4), (34, 3), (12, 1))
    values = {(): [0] * len(costs)}
    labels = {(): "0"}
    table = []
    for i, key in enumerate(sorted(classes)):
        n, m, options = key
        labels[key] = chr(65+i)
        children = " ".join(labels[x] + labels[y] for x, y in options)
        values[key] = [min(a*m, b*n + min(values[x][t] + values[y][t] for x, y in options))
                       for t, (a, b) in enumerate(costs)]
        table.append([labels[key], classes[key], n, m, children, *values[key]])
    check(values[signature[frozenset(words)]] == [300, 1272, 968, 324], "root supporting bounds")
    return table


def grid_table(quad):
    actual = compressed_grid(quad)
    prose = (HERE / "README.md").read_text(encoding="utf-8")
    rows = [line.strip("|").split("|") for line in prose.splitlines()
            if len(line) >= 5 and line.startswith("| ") and line[2] in "ABCDEFGHIJKLMN"
            and line[3:5] == " |"]
    check([[cell.strip() for cell in row] for row in rows] ==
          [list(map(str, cells)) for cells in actual], "grid proof table changed")
    return len(actual)


def five_bit_bound():
    """Expected additional reads to reach three matching responses from each unresolved state."""
    # A simple exchangeable five-bit test. A sampled prefix extends to a row
    # of weight two or three, giving the posterior and stopping loss by counting.
    states = {}
    for a in (2, 1, 0):
        for b in (2, 1, 0):
            left = 5-a-b
            p = Fraction(comb(left, 3-a), comb(left, 2-a) + comb(left, 3-a))
            check(p == Fraction(3-b, 6-a-b), "posterior")
            nxt = (2-a+p)/left
            r = 1 + nxt*states.get((a+1, b), 0) + (1-nxt)*states.get((a, b+1), 0)
            check(9 * min(p, 1-p) >= r, "five-bit leaf loss")
            states[a, b] = r
    check(states[0, 0] == Fraction(9, 2), "five-bit time")
    return states


def tradeoff(words, max_depth):
    """Minimum reads for each integer error tolerance after deleting inspected columns.

    Each suffix ends with an extra byte giving its class. Suffixes with the same
    residual classification problem share one cache entry, even if the prefixes
    came from different coordinates. A tolerance above the leaf error needs no work.
    """
    @cache
    def costs(suffixes):
        n = len(suffixes)
        width = len(suffixes[0])-1
        positives = sum(w[-1] for w in suffixes)
        leaves = min(positives, n-positives)
        if leaves == 0:
            return (0,)
        unreachable = 10*n+1
        best = [unreachable] * leaves + [0]
        if width > 10-max_depth:
            for j in range(width):
                zero, one = [], []
                for w in suffixes:
                    (zero, one)[w[j]].append(w[:j] + w[j+1:])
                if not (zero and one):
                    continue
                first = costs(tuple(zero))
                second = costs(tuple(one))
                for e, a in enumerate(first):
                    if a > 10*len(zero):
                        continue
                    for f, b in enumerate(second):
                        if e+f >= leaves:
                            break
                        if b <= 10*len(one) and n+a+b < best[e+f]:
                            best[e+f] = n+a+b
        for e in range(1, leaves):
            if best[e] > best[e-1]:
                best[e] = best[e-1]
        return tuple(best)

    try:
        data = tuple(sorted(bytes(w + (int(sum(w) == 6),)) for w in words))
        values = costs(data)
        n = len(words)
        return [(values[e], n-e) for e in reversed(range(len(values)))
                if values[e] <= 10*n and (not e or values[e] < values[e-1])]
    finally:
        costs.cache_clear()


def execute(tree, words):
    """Run a prefix-coded tree, checking every branch is reachable and every read is fresh."""
    check(type(tree) is str, "tree is not text")

    def visit(i, pool, used):
        check(pool and i < len(tree), "unreachable or missing branch")
        token = tree[i]
        i += 1
        if token in ("+", "-"):
            count = sum((sum(w) == 6) == (token == "+") for w in pool)
            return i, len(pool)*len(used), count, len(used)
        check(token in "0123456789" and int(token) not in used, "invalid coordinate")
        k = int(token)
        zeros = [w for w in pool if not w[k]]
        ones = [w for w in pool if w[k]]
        j, a, b, c = visit(i, zeros, used | {k})
        end, x, y, z = visit(j, ones, used | {k})
        return end, x+a, y+b, max(z, c)

    end, reads, matches, depth = visit(0, words, set())
    check(end == len(tree), "trailing tree")
    return reads, matches, depth


def prefix_audit(row, words):
    """Check the exact workload histogram by joining two independent five-position orders."""
    check(set(row) == {"best", "worst", "displayed", "random_mean", "totals"}, "prefix keys")
    # A pair of opposite classes is indistinguishable if every difference is still hidden.
    masks = [sum(b << i for i, b in enumerate(w)) for w in sorted(words)]
    unresolved = [0] * 1024
    for i, a in enumerate(masks):
        if a.bit_count() == 4:
            for j, b in enumerate(masks):
                if b.bit_count() == 6:
                    unresolved[a ^ b] |= (1 << i) | (1 << j)
    bits = tuple(1 << j for j in range(10))
    for bit in bits:
        for mask in range(1024):
            if mask & bit:
                unresolved[mask] |= unresolved[mask ^ bit]
    burden = [x.bit_count() for x in unresolved]

    def cost(hidden, order):
        total = 0
        for bit in order:
            total += burden[hidden]
            hidden ^= bit
        return total

    totals = Counter()
    for first in combinations(bits, 5):
        last = tuple(i for i in bits if i not in first)
        start = sum(last)
        a = Counter(cost(1023, p) for p in permutations(first))
        b = Counter(cost(start, p) for p in permutations(last))
        for x in a:
            for y in b:
                totals[x+y] += a[x]*b[y]
    check(sum(totals.values()) == 3628800, "order count")
    for label, extreme in [("best", min(totals)), ("worst", max(totals))]:
        p = row[label]
        check(type(p) is str and sorted(p) == list("0123456789"), "permutation")
        check(cost(1023, [bits[int(d)] for d in p]) == extreme, "prefix witness")
    check(row["totals"] == [[k, totals[k]] for k in sorted(totals)], "prefix histogram")
    check(row["displayed"] == cost(1023, bits), "saved display order")
    avg = Fraction(sum(x * totals[x] for x in totals), len(words)*3628800)
    check(row["random_mean"] == str(avg), "uniform ordering")


def audit(row, words):
    n = len(words)
    check(set(row) == {"rows", "deterministic", "vertices", "hard4", "mean4", "prefix",
                       "price_ties", "mean4_lottery"} and type(row["rows"]) is int and row["rows"] == n,
          "report schema")
    prefix_audit(row["prefix"], words)
    points = tradeoff(words, 10)
    hard = tradeoff(words, 4)[-1]

    def witness(report, expected, cap):
        check(type(report) is dict and set(report) == {"reads", "hits", "depth", "tree"}, "policy keys")
        actual = execute(report["tree"], words)
        check(all(type(report[k]) is int and report[k] == v
                  for k, v in zip(("reads", "hits", "depth"), actual, strict=True)), "execution mismatch")
        check(actual[:2] == expected and actual[2] <= cap, "not efficient or exceeds cap")

    check(len(points) == len(row["deterministic"]), "point count")
    for p, expected in zip(row["deterministic"], points, strict=True):
        witness(p, expected, 10)
    witness(row["hard4"], hard, 4)
    best = sum(r <= 4*n for r, _ in points)-1
    check(type(row["mean4"]) is int and row["mean4"] == best, "mean-four optimum")

    # Verify supporting lines against every efficient deterministic policy.
    indices, slopes = row["vertices"], row["price_ties"]
    check(all(type(i) is int for i in indices) and sorted(set(indices)) == indices
          and indices[0] == 0 and indices[-1] == len(points)-1
          and len(slopes) == len(indices)-1, "endpoints")
    prior = 1
    for i, j, raw in zip(indices[:-1], indices[1:], slopes, strict=True):
        a, b = points[i]
        x, y = points[j]
        check(type(raw) is str, "price format")
        rate = Fraction(raw)
        check(0 < rate < prior and y-b == 5 * rate * (x-a), "tie price")
        check(all(h-b <= 5 * rate * (q-a) for q, h in points), "supporting line")
        prior = rate

    # Independently enumerate all mixtures of at most two policies at the mean cap.
    value = Fraction(points[best][1])
    for a, b in points[:best+1]:
        for x, y in points[best+1:]:
            value = max(value, b + Fraction((4*n-a)*(y-b), x-a))
    lottery = row["mean4_lottery"]
    check(set(lottery) == {"agreement", "success", "weights"}, "lottery keys")
    weights = lottery["weights"]
    check(1 <= len(weights) <= 2 and all(type(i) is int and i in indices and type(v) is str
          and Fraction(v) > 0 for i, v in weights), "lottery format")
    check(sum(Fraction(v) for i, v in weights) == 1, "lottery mass")
    check(sum(points[i][0]*Fraction(v) for i, v in weights) <= 4*n, "infeasible lottery")
    check(sum(points[i][1]*Fraction(v) for i, v in weights) == value, "suboptimal lottery")
    check(lottery["agreement"] == str(value/n) and lottery["success"] == str((2*n+value)/(5*n)),
          "lottery rates")
    return len(points)


def main():
    groups = designs()
    orbit(groups["quad60"])
    five_bit_bound()
    saved = json.loads((HERE / "frontiers.json").read_bytes())
    check(saved.keys() == groups.keys(), "schedule list")
    totals = {k: audit(saved[k], words) for k, words in groups.items()}
    print(dict(verified_integer_points=totals, verified_trees=sum(totals.values()) + len(totals),
               transformations_per_grid_row=1440, five_bit_states=9, orders_per_design=3628800,
               grid_classes=grid_table(groups["quad60"])))


if __name__ == "__main__":
    main()
