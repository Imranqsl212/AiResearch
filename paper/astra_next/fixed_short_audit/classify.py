"""Classify complete minimum tests from the low families printed by verify --all."""

from collections import Counter, defaultdict
from itertools import permutations, product
from math import factorial
import sys

HIGH = [x for x in range(1024) if x.bit_count() == 6]


def completions(low, d, b):
    """Enumerate every set of b high words, branching on a missed projection."""
    clauses = []
    for p in range(1024):
        if p.bit_count() == d:
            views = {x & p for x in low}
            clauses.append(sum(1 << j for j, h in enumerate(HIGH) if h & p in views))
    clauses.sort(key=int.bit_count)
    hits = [sum(1 << i for i, c in enumerate(clauses) if c >> j & 1)
            for j in range(len(HIGH))]

    def choose(todo, allowed, picked):
        if not todo:
            assert len(picked) == b
            yield tuple(sorted(picked))
            return
        choices = allowed & clauses[(todo & -todo).bit_length() - 1]
        while choices:
            bit = choices & -choices
            choices -= bit
            allowed -= bit  # Later siblings exclude this choice.
            j = bit.bit_length() - 1
            remain = todo & ~hits[j]
            if len(picked) + 1 < b or not remain:
                yield from choose(remain, allowed, picked + (HIGH[j],))

    return set(choose((1 << len(clauses)) - 1, (1 << len(HIGH)) - 1, ()))


def bits(rows):
    return [tuple(w >> j & 1 for j in range(10)) for w in rows]


def key(rows):
    return min(tuple(sorted(zip(*order))) for order in permutations(bits(rows)))


def maps(source, target):
    """All permutations of positions sending one unordered family to another."""
    def cells(order):
        groups = defaultdict(list)
        for i, vector in enumerate(zip(*order)):
            groups[vector].append(i)
        return groups

    left = cells(bits(source))
    for order in permutations(bits(target)):
        right = cells(order)
        if left.keys() != right.keys() or any(len(left[k]) != len(right[k]) for k in left):
            continue
        for images in product(*(permutations(right[k]) for k in left)):
            m = [None] * 10
            for src, dst in zip(left.values(), images):
                for i, j in zip(src, dst):
                    m[i] = j
            yield tuple(m)


def apply(rows, m):
    return tuple(sorted(sum(1 << m[j] for j in range(10) if w >> j & 1) for w in rows))


def complement(rows):
    return tuple(sorted(w ^ 1023 for w in rows))


def check_seven(low, solutions):
    assert max(low) < 256 and len(solutions) == 2
    h, k = solutions
    assert apply(h, (0, 1, 2, 3, 4, 5, 6, 7, 9, 8)) == k
    for high in solutions:
        edges = sorted(x ^ y for x in low for y in high if (x ^ y).bit_count() == 2)
        group = 1
        for edge in edges:
            if edge & 1:
                group |= edge
        assert group.bit_count() == 5
        assert edges == [e for e in range(1024) if e.bit_count() == 2 and e & group in (0, e)]
        mistakes = Counter()
        for p in range(1024):
            if p.bit_count() == 7:
                counts = Counter(x & p for x in low) & Counter(y & p for y in high)
                mistakes[sum(counts.values())] += 1
        assert mistakes == {1: 102, 2: 14, 3: 4}


def classify(d, a, b, examples):
    representatives = {key(low): low for low in examples}
    assert len(representatives) == len(examples)
    labeled, pairs, index = 0, [], {}
    for low, sample in examples.items():
        group = list(maps(low, low))
        assert all(apply(low, m) == low for m in group)
        solutions = completions(low, d, b)
        assert sample in solutions
        if d == 7:
            check_seven(low, solutions)
        labeled += factorial(10) // len(group) * len(solutions)
        while solutions:
            high = next(iter(solutions))
            orbit = {apply(high, m) for m in group}
            assert orbit <= solutions
            for h in orbit:
                index[low, h] = len(pairs)
            pairs.append((low, high))
            solutions -= orbit

    if a != b:
        return labeled, len(pairs), 0, len(pairs)
    dual = []
    for low, high in pairs:
        other = complement(high)
        target = representatives[key(other)]
        m = next(maps(other, target))
        dual.append(index[target, apply(complement(low), m)])
    assert all(dual[j] == i for i, j in enumerate(dual))
    fixed = sum(i == j for i, j in enumerate(dual))
    return labeled, len(pairs), fixed, (len(pairs) + fixed) // 2


def main():
    expected = {
        (5, 3, 6): (3, 8_505_000, 30, 0, 30),
        (5, 5, 5): (471, 6_277_143_600, 4812, 96, 2454),
        (6, 5, 7): (3, 3_024_000, 7, 0, 7),
        (6, 6, 6): (56, 1_818_936_000, 858, 34, 446),
        (7, 8, 8): (4, 7_257_600, 4, 0, 2),
    }
    data = defaultdict(dict)
    for line in sys.stdin:
        if line.startswith("reads "):
            w = line.split()
            cut = w.index("high")
            low = tuple(map(int, w[3:cut]))
            high = tuple(sorted(map(int, w[cut + 1:])))
            assert tuple(sorted(set(low))) == low and all(x.bit_count() == 4 for x in low)
            group = data[int(w[1]), len(low), len(high)]
            assert low not in group
            group[low] = high
    assert data.keys() == expected.keys(), "Supply the output of verify --all"
    print("reads low high   low-orbits labeled orbits fixed combined")
    for split, target in expected.items():
        examples = data[split]
        assert len(examples) == target[0], "Supply the output of verify --all"
        result = len(examples), *classify(*split, examples)
        print(*split, " ", *result)
        assert result == target


if __name__ == "__main__":
    main()
