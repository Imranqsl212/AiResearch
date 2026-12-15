"""Check the synthetic seven-read examples with integer masses only."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

ALL = (1 << 10) - 1
BITS = tuple(1 << i for i in range(10))


def masks(k):
    return tuple(map(sum, combinations(BITS, k)))


BLOCKS = masks(4)
TRIPLES = masks(3)
WORDS = tuple(word for b in BLOCKS for word in (b, ALL ^ b))


def require(value, message):
    if not value:
        raise ValueError(message)


def parity(mask, value):
    return Counter(x for x in WORDS if (x & mask).bit_count() % 2 == value)


def pair300():
    """Remove both orientations of the two-pentagon design in related_update."""
    def distance(mask):
        i, j = (i for i in range(5) if (mask >> i) & 1)
        return min(j - i, 5 - j + i)

    def remove(b):
        left, right = b & 31, b >> 5
        if not left or not right:
            return True
        return left.bit_count() == 2 and distance(left) == distance(right)

    included = [b for b in BLOCKS if not remove(b)]
    for t in TRIPLES:
        require(sum(b & t == t for b in included) == 5, "triple incidence")
    return Counter(x for b in included for x in (b, ALL ^ b))


def examples():
    bit = parity(1, 1)
    return {
        "bit210": bit,
        "mix308": bit + parity(2, 0),
        "full420": Counter(WORDS),
        "parity210": parity(31, 1),
        "pair300": pair300(),
    }


def fixed(rows):
    """Compare majority and the best lookup on every seven-position set."""
    for omitted in TRIPLES:
        read = ALL ^ omitted
        signed = Counter()
        errors = 0
        for word, mass in rows.items():
            low = word.bit_count() == 4
            pattern = word & read
            signed[pattern] += mass if low else -mass
            if low != (pattern.bit_count() <= 3):
                errors += mass
        optimum = (sum(rows.values()) - sum(map(abs, signed.values()))) // 2
        require(optimum == errors and errors * 6 == sum(rows.values()), "fixed loss")


def adaptive(rows, budget=7):
    """A bit in a state denotes a surviving copy of one oriented history."""
    words = list(rows.elements())
    root = (1 << len(words)) - 1
    lows = sum(1 << i for i, x in enumerate(words) if x.bit_count() == 4)
    columns = [sum(1 << i for i, x in enumerate(words) if x & b) for b in BITS]

    @lru_cache(None)
    def best(state, remaining):
        count = (state & lows).bit_count()
        cost = min(count, state.bit_count() - count)
        if remaining and cost:
            for column in columns:
                child = state & column
                if child and child != state:
                    split = best(child, remaining - 1) + best(state ^ child, remaining - 1)
                    cost = min(cost, split)
                    if not cost:
                        break
        return cost

    result = best(root, budget)
    best.cache_clear()
    return result


def compare_depths():
    """Mass on a low block is intercept + slope times its marked count."""
    for marked, intercept, slope, mass, losses in [
        (7, 15, -5, 18, (990, 627)),
        (3, 3, 5, 14, (765, 490)),
    ]:
        rows = Counter()
        for b in BLOCKS:
            low = intercept + slope * (b & marked).bit_count()
            require(0 <= low <= mass, "invalid block split")
            rows[b] = low
            rows[b ^ ALL] = mass - low
        rows = +rows  # drop zero entries
        require(sum(rows[b] for b in BLOCKS) == 105 * mass, "class balance")
        result = tuple(adaptive(rows, k) for k in (5, 7))
        require(result == losses, "five and seven comparison")
        require(characterization(rows) == (result[1] == 35 * mass), "triple test")
        print(f"Mass {210 * mass}, adaptive errors at five and seven are {result}")


def characterization(rows):
    """Reconstruct the additive coefficients, fixing the first one at zero."""
    mass = rows[BLOCKS[0]] + rows[ALL ^ BLOCKS[0]]
    if not mass or any(rows[b] + rows[ALL ^ b] != mass for b in BLOCKS):
        return False
    weights = {1: 0}
    for i in BITS[1:]:
        t = next(t for t in TRIPLES if not t & (1 | i))
        weights[i] = rows[t | i] - rows[t | 1]

    def value(mask):
        return sum(w for i, w in weights.items() if mask & i)

    a = rows[BLOCKS[0]] - value(BLOCKS[0])
    if any(rows[b] != a + value(b) for b in BLOCKS):
        return False
    return all(mass <= 4 * a + value(ALL) + 2 * value(t) <= 3 * mass for t in TRIPLES)


def verify():
    expected = {
        "bit210": (210, 84, 126, 35),
        "mix308": (308, 210, 210, 70),
        "full420": (420, 210, 210, 70),
        "parity210": (210, 100, 110, 15),
        "pair300": (300, 150, 150, 16),
    }
    print("schedule   support  low  high  fixed  adaptive")
    for name, rows in examples().items():
        low = sum(w for x, w in rows.items() if x.bit_count() == 4)
        high = sum(w for x, w in rows.items() if x.bit_count() == 6)
        fixed(rows)
        loss = adaptive(rows)
        require((len(rows), low, high, loss) == expected[name], name)
        require(characterization(rows) == (6 * loss == low + high), "additive test")
        fair = all(2 * sum(w for x, w in rows.items() if x & i) == low + high for i in BITS)
        require(fair == (name in ("full420", "pair300")), "position balance")
        print(f"{name:10s} {len(rows):7d} {low:4d} {high:5d} {(low+high)//6:6d} {loss:9d}")
    compare_depths()


if __name__ == "__main__":
    verify()
