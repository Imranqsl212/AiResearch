"""Small local exclusions for the uniform lower bound in uniform.md."""

from itertools import combinations

D = frozenset(range(7))
TRIPLES = tuple(map(frozenset, combinations(sorted(D), 3)))
COLORS = ("L", "H")


def possible(constraints, variable_count):
    """Search Boolean assignments with lower and upper bounds on subset sums."""
    def visit(free, present):
        while True:
            take = drop = 0
            shortest = variable_count + 1
            pivot = 0
            for mask, lower, upper in constraints:
                undecided = free & mask
                count = undecided.bit_count()
                known = (present & mask).bit_count()
                if known > upper or known + count < lower:
                    return False
                if not count:
                    continue
                if known == upper:
                    drop |= undecided
                elif known + count == lower:
                    take |= undecided
                elif count < shortest and (known < lower or known + count > upper):
                    shortest = count
                    pivot = undecided & -undecided
            if take & drop:
                return False
            if not (take | drop):
                break
            free ^= take | drop
            present |= take
        if not pivot:
            return True
        return visit(free ^ pivot, present | pivot) or visit(free ^ pivot, present)

    return visit((1 << variable_count) - 1, 0)


def local(profile, *, simple=False, isolated=False, minority=False):
    # For each i, record the orientations of T + i. X means both.
    orientations = {"L": {"L"}, "H": {"H"}, "X": set(COLORS), " ": set()}
    colors = [orientations[c] for c in profile.ljust(7)]
    d = sum(map(len, colors))
    # Variable (r, c) includes orientation c of D minus r.
    variables = [(r, c) for r in TRIPLES for c in COLORS
                 if any(colors[i] - {c} for i in r)]
    constraints = []

    def bound(test, lower, upper=None):
        mask = sum(1 << j for j, (r, c) in enumerate(variables) if test(r, c))
        constraints.append((mask, lower, len(variables) if upper is None else upper))

    for i, signs in enumerate(colors):
        degree = 2 * d + len(signs)
        bound(lambda r, c: i in r, degree, degree)
        for sign in sorted(signs):
            bound(lambda r, c: i in r and c != sign, 6)
            for t in TRIPLES:
                if i not in t:
                    bound(lambda r, c: i in r and c != sign and r - {i} <= t, 1)
            if len(signs) == 2 and d == 5:
                for j in D - {i}:
                    bound(lambda r, c: i in r and j in r and c != sign, 2, 2)

    if isolated:
        for a, b in combinations(TRIPLES, 2):
            if len(a & b) == 2:
                bound(lambda r, c: r == a or r == b, 0, 3)
    if simple:
        for t in TRIPLES:
            bound(lambda r, c: r == t, 0, 1)
    if minority:
        for u in TRIPLES:
            if set.union(*(colors[i] for i in D - u)) != set(COLORS):
                continue
            inside = [r for r in TRIPLES if not r & u]
            for sign in COLORS:
                bound(lambda r, c: c == sign and r in inside, 1)
                for a, b in combinations(inside, 2):
                    bound(lambda r, c: c == sign and r in (u, a, b), 0, 2)

    return possible(constraints, len(variables))


def verify():
    # A triple meeting the five parity positions in one point gives this
    # profile in parity210. Swapping colors and permuting indices is harmless.
    if not local("LLLLHHH", simple=True):
        raise ValueError("Control profile from parity210 must be possible")
    # The order matters. Each stage may use the exclusions in previous stages.
    stages = [
        (("LLL", "LLH", "LLLH", "LLHH"), dict(simple=True)),
        (("LXX",), {}),
        (("LLLX", "LLHX"), dict(isolated=True)),
        (("LLLHH",), dict(simple=True)),
        (("LLLLH",), dict(simple=True, minority=True)),
    ]
    for profiles, assumptions in stages:
        for profile in profiles:
            if local(profile, **assumptions):
                raise ValueError(f"Local constraints did not exclude {profile}")
        print("excluded", *profiles)


if __name__ == "__main__":
    verify()
