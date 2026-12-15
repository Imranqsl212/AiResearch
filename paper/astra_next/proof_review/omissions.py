"""Bound the support needed for just one forced error at eight fixed coordinates."""

from functools import cache
from itertools import combinations


# Masks for low one-sets and high zero-sets. Position i has weight 2**i.
LOW = (75, 120, 139, 163, 184, 201, 202, 553, 568, 600, 616, 624, 720)
HIGH = (135, 263, 294, 340, 387, 389, 390, 561, 564, 788, 816, 836)


def surviving_profiles(a, b):
    # At each point, 9 omitted pairs contain it and 36 omit other points.
    choices = [(x, y) for x in range(a + 1) for y in range(b + 1)
               if (a - x) * (b - y) >= 9 and x * (b - y) + y * (a - x) >= 36]

    @cache
    def joint(p, q):
        # u, v count sets containing both points, by family. The four omission
        # categories each need at least as many candidate cross-pairs as labels.
        x, y = p
        z, w = q
        pairs = []
        for u in range(min(x, z) + 1):
            for v in range(min(y, w) + 1):
                l0, h0 = a - x - z + u, b - y - w + v
                if l0 < 1 or h0 < 1:
                    continue
                if (x - u) * h0 + (y - v) * l0 < 8:
                    continue
                if (z - u) * h0 + (w - v) * l0 < 8:
                    continue
                if u*h0 + v*l0 + (x-u)*(w-v) + (z-u)*(y-v) < 28:
                    continue
                pairs.append((u, v))
        return pairs

    def possible(profile):
        for side, size in enumerate((a, b)):
            # At most five distinct four-sets fit wholly inside the top five points.
            if sum(sorted(p[side] for p in profile)[:5]) < size - 5:
                return False
            for i, p in enumerate(profile):
                # Every set incident to i contributes three pair incidences at i.
                options = [[pair[side] for pair in joint(p, q)]
                           for j, q in enumerate(profile) if j != i]
                if not sum(map(min, options)) <= 3 * p[side] <= sum(map(max, options)):
                    return False
        return True

    def extend(profile, start, left, right):
        places = 10 - len(profile)
        if not places:
            if left == right == 0 and possible(profile):
                yield profile
            return
        for i in range(start, len(choices)):
            x, y = choices[i]
            if places * x > left:  # The remaining degree pairs come in sorted order.
                break
            if left - x > (places - 1) * a or not 0 <= right - y <= (places - 1) * b:
                continue
            if all(joint(p, (x, y)) for p in profile):
                yield from extend(profile + ((x, y),), i, left - x, right - y)

    return extend((), 0, 4 * a, 4 * b)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are active.")
    # A smaller witness could be padded with distinct rows to reach exactly 17.
    for a in range(1, 9):
        assert next(surviving_profiles(a, 17 - a), None) is None
    assert len(set(LOW)) == 13 and len(set(HIGH)) == 12
    assert all(b.bit_count() == 4 and 0 < b < 1024 for b in LOW + HIGH)
    omitted = {1023 ^ l ^ h for l in LOW for h in HIGH if not l & h}
    assert omitted == {(1 << i) | (1 << j) for i, j in combinations(range(10), 2)}
    print("One forced error at fixed k = 8: 18 <= minimum support <= 25.")


if __name__ == "__main__":
    main()
