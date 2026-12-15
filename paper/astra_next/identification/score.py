"""Exact finite-schedule ceilings and scores. No model calls or significance tests."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SHA256 = "2fd6504c1a7b8195c4b43be1286912ada8d56e06bcee69473bfc2330c6d269e2"
COLS = tuple(range(10))


def schedules():
    data = (HERE / "decks.json").read_bytes()
    if sha256(data).hexdigest() != SHA256:
        raise ValueError("The registered deck file changed")
    decks = json.loads(data)["decks"]
    # Keep the original quad60 row IDs. This subset is a mathematical
    # construction, not an additional sample if both schedules are scored.
    decks["half30"] = [row for row in decks["quad60"] if in_half(row)]
    return decks


def in_half(row):
    """Include low rectangles and diagonal lines, and highs from the other blocks."""
    high = row["follow"]
    block = [i for i, bit in enumerate(row["bits"]) if (bit == "1") != high]
    points = set(block) - {9}
    m = len({i // 3 for i in points})
    n = len({i % 3 for i in points})
    low_family = (m == n == 3) if 9 in block else (m == n == 2)
    return low_family != high


def fixed(inputs, labels):
    """Minimum number of errors for each fixed budget and its full histogram."""
    rows = [(int(bits, 2), y) for bits, y in zip(inputs, labels, strict=True)]
    result = []
    for k in range(11):
        hist = Counter()
        best = len(rows) + 1
        for cols in combinations(COLS, k):
            mask = sum(1 << (9 - c) for c in cols)
            counts = {}
            for x, y in rows:
                counts.setdefault(x & mask, [0, 0])[int(y)] += 1
            loss = sum(min(cell) for cell in counts.values())
            hist[loss] += 1
            if loss < best:
                best, witness = loss, cols
        result.append(dict(k=k, errors=best, columns=list(witness),
                           histogram={str(n): hist[n] for n in sorted(hist)}))
    return result


def adaptive(inputs, labels, with_tree=False):
    """Exact decision tree optimization by caching the set of remaining rows."""
    if len(inputs) != len(labels):
        raise ValueError("Mismatched inputs and labels")
    all_rows = (1 << len(inputs)) - 1
    positives = sum(1 << i for i, y in enumerate(labels) if y)
    columns = [sum(1 << i for i, x in enumerate(inputs) if x[j] == "1") for j in COLS]

    @lru_cache(maxsize=None)
    def solve(rows, k):
        yes = (rows & positives).bit_count()
        no = rows.bit_count() - yes
        best = min(yes, no)
        split = None
        if k and best:
            for j, mask in enumerate(columns):
                right = rows & mask
                if not right or right == rows:
                    continue
                err = solve(rows ^ right, k - 1)[0] + solve(right, k - 1)[0]
                if err < best:
                    best, split = err, j
                    if not best:
                        break
        return best, split

    def tree(rows, k):
        _, split = solve(rows, k)
        if split is None:
            return 2 * (rows & positives).bit_count() > rows.bit_count()
        right = rows & columns[split]
        return {"column": split, "0": tree(rows ^ right, k - 1), "1": tree(right, k - 1)}

    errors = [solve(all_rows, k)[0] for k in range(11)]
    result = dict(errors=errors)
    if with_tree and 0 in errors:
        result["perfect_tree"] = tree(all_rows, errors.index(0))
    solve.cache_clear()
    return result


def profile(rows, with_tree=False):
    bits = [r["bits"] for r in rows]
    expected = [r["follow"] for r in rows]
    return dict(n=len(rows), low=expected.count(False), high=expected.count(True),
                fixed=fixed(bits, expected), adaptive=adaptive(bits, expected, with_tree))


def score(name, records):
    """Score one complete target schedule. Input records are keyed by public row ID."""
    rows = schedules()[name]
    ids = {r["id"] for r in rows}
    choices = {}
    for record in records:
        if not isinstance(record, dict) or set(record) != {"id", "follow"}:
            raise ValueError("Supply exactly id and follow")
        key, value = record["id"], record["follow"]
        if not isinstance(key, str) or key not in ids or key in choices:
            raise ValueError("Unknown or duplicate row")
        if value is not None and type(value) is not bool:
            raise ValueError("follow must be true, false or null")
        choices[key] = value

    cells = {}
    valid_x, valid_y = [], []
    for r in rows:
        y = choices.get(r["id"])
        cell = cells.setdefault(str(r["agreements"]), Counter(
            scheduled=0, absent=0, invalid=0, followed=0, inverted=0, matched=0))
        cell["scheduled"] += 1
        if y is None:
            cell["invalid" if r["id"] in choices else "absent"] += 1
        else:
            valid_x.append(r["bits"])
            valid_y.append(y)
            cell["followed" if y else "inverted"] += 1
            cell["matched"] += int(y == r["follow"])

    matches = sum(cell["matched"] for cell in cells.values())
    planned = profile(rows)
    n = len(rows)

    def compare(target_errors, observed_errors):
        return dict(ceiling=[n - e for e in target_errors],
                    excess_matches=[matches - (n - e) for e in target_errors],
                    min_valid_disagreements=observed_errors)

    return dict(
        deck=name, assigned=n, valid=len(valid_y), matched=matches,
        errors_including_unscored=n - matches, cells=cells, k=list(range(11)),
        fixed=compare([r["errors"] for r in planned["fixed"]],
                      [r["errors"] for r in fixed(valid_x, valid_y)]),
        adaptive=compare(planned["adaptive"]["errors"], adaptive(valid_x, valid_y)["errors"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", choices=schedules().keys())
    parser.add_argument("--rows", action="store_true", help="Print schedule JSONL instead of scoring")
    args = parser.parse_args()
    if args.rows:
        for item in schedules()[args.deck]:
            print(json.dumps(item))
    else:
        print(json.dumps(score(args.deck, (json.loads(line) for line in sys.stdin)), indent=2))
