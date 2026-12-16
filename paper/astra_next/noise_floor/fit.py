"""Finite four-query comparators on a single block of quad60 choices."""
from functools import lru_cache
from itertools import combinations

from ..identification.score import schedules
from ..record import check

DECK = schedules()["quad60"]
N = len(DECK)
FULL = (1 << N) - 1
REPEATED = (0, 1, 30, 31)
ANCHORS = sum(1 << i for i in REPEATED)
BITS = [r["bits"] for r in DECK]
COLUMNS = tuple(sum(1 << i for i, s in enumerate(BITS) if s[j] == "1") for j in range(10))


def positions(mask):
    """Indices in the canonical history ordering, zero based."""
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


@lru_cache(None)
def groups():
    result = []
    for keys in combinations(range(10), 4):
        cells = [FULL]
        for j in keys:
            cells = [mask & sign for mask in cells for sign in (COLUMNS[j], ~COLUMNS[j]) if mask & sign]
        result.append(tuple(cells))
    return tuple(result)


def fixed(labels, locked=0):
    """Weight a locked error above all free errors combined."""
    def value(rows):
        return rows.bit_count() + N*(rows & locked).bit_count()

    loss = min(sum(min(value(c & labels), value(c & ~labels)) for c in cells) for cells in groups())
    check(loss <= N, "fixed rule cannot honor locks")
    return loss


@lru_cache(None)
def split(rows):
    return tuple((rows & c, rows & ~c) for c in COLUMNS if rows & c and rows & ~c)


def fitter(labels):
    """Return an exact weighted-error oracle, breaking ties by fewer differing rows."""
    check(0 <= labels <= FULL, "label mask")

    @lru_cache(None)
    def preprocess(rows, depth):
        left, right = rows & labels, rows & ~labels
        leaves = () if not left or not right else (tuple(positions(left)), tuple(positions(right)))
        node = [leaves, left, right, ()]
        if leaves and depth:
            node[3] = tuple((preprocess(a, depth-1), preprocess(b, depth-1)) for a, b in split(rows))
        return node

    root = preprocess(FULL, 4)
    size = preprocess.cache_info().currsize

    def oracle(weights):
        check(len(weights) == N and all(type(w) is int and w >= 0 for w in weights), "row weights")
        costs = [w*(N+1)+1 for w in weights]
        memo = {}

        def solve(node):
            if id(node) in memo:
                return memo[id(node)]
            leaves, left, right, children = node
            if not leaves:
                return 0, 0
            a, b = leaves
            best = min((sum(costs[i] for i in a), left), (sum(costs[i] for i in b), right))
            for x, y in children:
                sx, ex = solve(x)
                if sx >= best[0]:
                    continue
                sy, ey = solve(y)
                if sx+sy < best[0]:
                    best = sx+sy, ex | ey
                    if not best[0]:
                        break
            memo[id(node)] = best
            return best

        total, errors = solve(root)
        check(total % (N+1) == errors.bit_count() and len(memo) <= size, "oracle scoring")
        memo.clear()
        return total // (N+1), errors

    preprocess.cache_clear()
    return oracle


def exact_fit(labels):
    """Can a depth-four tree classify this alternate assignment? No weighted optimizer."""
    @lru_cache(None)
    def has(rows, depth):
        if not (rows & labels and rows & ~labels):
            return True
        if not depth:
            return False
        return any(has(a, depth-1) and has(b, depth-1) for a, b in split(rows))

    answer = has(FULL, 4)
    has.cache_clear()
    return answer
