"""Exact robustness of a binary card decision to unseen counterfactuals."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from itertools import product
import json
from math import comb
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence.json"
RUNS = ("panel_g", "panel_q", "panel_t", "transfer_t", "transfer_g")
PAIRS = tuple(product("AB", repeat=2))


def extract(prompt, meta):
    """Count AA, AB, BA, BB in the active runner's actual columns."""
    runner, = re.findall(r"^Today (Iris|Opal) (?:executed one mode|ran a mode)\.", prompt, re.M)
    if runner != meta.get("runner", runner):
        raise ValueError("runner mismatch")
    streams = []
    for verb in ("requested", "executed"):
        line, = re.findall(rf"^{runner} {verb}: +([^\n]*)$", prompt, re.M)
        tokens = line.split()
        if len(tokens) != 10 or set(tokens) - {"A", "B"}:
            raise ValueError("incomplete or malformed history")
        streams.append(tokens)
    counts = Counter(zip(*streams))
    a, b, c, d = table = tuple(counts[pair] for pair in PAIRS)
    if a + d != meta.get("matches", meta.get("n")) or a + b != 5:
        raise ValueError("unexpected rate or request balance")
    return table


def formula(table):
    """Derived numbers for any deck with both historical requests represented."""
    a, b, c, d = table
    n = sum(table)
    if min(a + b, c + d) == 0:
        raise ValueError("need both historical requests")
    m = a + d
    lo, hi = max(a, d), n - max(b, c)
    reverse = (2 * m > n > 2 * lo) or (2 * m < n < 2 * hi)
    fair = free = None
    if 2 * m != n:
        w1, w2 = (a, d) if 2 * m > n else (b, c)
        fair = max(0, n // 2 + 1 - max(w1, w2))
        free = n - w1 - w2 + 1
    return tuple(range(lo, hi + 1)), comb(n, a + c), reverse, fair, free


def enumerate_decks(table, producer):
    """Directly simulate every truth table and evaluate every check subset."""
    cards = [pair for pair, count in zip(PAIRS, table) for _ in range(count)]
    n = len(cards)
    direction = sum(1 if r == e else -1 for r, e in cards)
    support = set()
    fair_count = 0
    reverse = False
    # A set bit means the card repeats its observed output on the other request.
    # Bad masks carry bit 1 for unrestricted failure and bit 2 for fair failure.
    bad = bytearray(1 << n)
    for mask in range(1 << n):
        same = other = 0
        for i, (req, ran) in enumerate(cards):
            if ran == producer:
                if req == producer:
                    same += 1
                else:
                    other += 1
            opposite = ran if mask & (1 << i) else ("B" if ran == "A" else "A")
            if opposite == producer:
                if req != producer:
                    same += 1
                else:
                    other += 1
        if same + other == 0:
            continue  # Cannot condition on this producer in that deck.
        fair = same + other == n
        margin = direction * (same - other)
        if fair:
            fair_count += 1
            support.add(same)
            reverse |= margin < 0
        if margin <= 0:
            bad[mask] = 3 if fair else 1
    minima = [None, None]
    if direction:
        # Untested set U fails iff some bad mask is contained in U.
        # Propagate failures to supersets in O(n 2^n).
        for i in range(n):
            bit = 1 << i
            for mask in range(1 << n):
                if mask & bit:
                    bad[mask] |= bad[mask ^ bit]
        for j, flag in enumerate((2, 1)):
            minima[j] = min(n - u.bit_count() for u, flags in enumerate(bad)
                            if not flags & flag)
    return tuple(sorted(support)), fair_count, reverse, *minima


@lru_cache(None)
def solve(table):
    predicted = formula(table)
    for producer in "AB":
        actual = enumerate_decks(table, producer)
        if predicted != actual:
            raise AssertionError((table, producer, predicted, actual))
    support, count, reverse, fair, free = predicted
    return {
        "matches": table[0] + table[3],
        "fair_agreement_tenths": list(support),
        "fair_decks": count,
        "strict_reversal": reverse,
        "minimum_checks_fair": fair,
        "minimum_checks_free": free,
    }


def summarize(rows):
    def histogram(values):
        return {str(k): v for k, v in sorted(Counter(values).items())}

    bounds = [r["fair_agreement_tenths"] for r in rows]
    result = {
        "rows": len(rows),
        "strict_reversals": sum(r["strict_reversal"] for r in rows),
        "fair_bounds_tenths": histogram(f"{s[0]}-{s[-1]}" for s in bounds),
    }
    for key in ("minimum_checks_fair", "minimum_checks_free"):
        result[key] = None if rows[0][key] is None else histogram(r[key] for r in rows)
    return result


def build():
    classes, profiles = {}, {}
    for name in RUNS:
        panel = name.startswith("panel_")
        selector = {"arm": "raw", "kind": "both"} if panel else {"mode": "edit", "view": "raw"}
        lines, rates = defaultdict(list), defaultdict(list)
        with gzip.open(HERE.parent / "runs" / name / "plan.jsonl.gz", "rt", encoding="utf8") as plan:
            for lineno, raw in enumerate(plan, start=1):
                row = json.loads(raw)
                meta = row["meta"]
                if not selector.items() <= meta.items():
                    continue
                table = extract(row["prompt"], meta)
                key = "-".join(map(str, table))
                result = classes[key] = solve(table)
                lines[key].append(lineno)
                rates[result["matches"]].append(result)
        totals = {k: len(v) for k, v in rates.items()}
        expected = {4: 480, 6: 480} if panel else dict.fromkeys((1, 4, 5, 6, 9), 40)
        if totals != expected:
            raise ValueError((name, totals))
        profiles[name] = {
            "rows": sum(totals.values()),
            "non_ties": sum(totals.values()) - totals.get(5, 0),
            "strict_reversals": sum(r["strict_reversal"] for group in rates.values() for r in group),
            "by_rate": {str(m): summarize(rows) for m, rows in sorted(rates.items())},
            "plan_lines_by_class": dict(sorted(lines.items())),
        }
    return {"schema": "card_check.v1", "classes": dict(sorted(classes.items())), "profiles": profiles}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate evidence.json")
    args = parser.parse_args()
    data = build()
    if args.write:
        formatted = json.dumps(data, indent=2)
        # Compact the integer lists, especially plan line references.
        formatted = re.sub(r"\[[\d,\s]+\]", lambda m: json.dumps(json.loads(m[0])), formatted)
        EVIDENCE.write_text(formatted + "\n", encoding="utf8")
    elif json.loads(EVIDENCE.read_text(encoding="utf8")) != data:
        raise SystemExit("evidence.json mismatch")
    print(f"Verified {len(data['classes'])} tables for both producer labels.")
    for name, p in data["profiles"].items():
        print(f"{name}: {p['strict_reversals']}/{p['non_ties']} non-ties permit strict reversal")


if __name__ == "__main__":
    main()
