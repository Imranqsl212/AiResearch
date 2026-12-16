"""Rebuild the mathematical certificates for the proposed interventions."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path

from .score import COLS, SHA256, profile, schedules


OUTPUT = Path(__file__).with_name("certificates.json")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def incidence(rows):
    """Verify canonical triples and count each exact two-coordinate low/high change."""
    supports = [frozenset(i for i, bit in enumerate(row["bits"]) if bit == "1") for row in rows]
    low = [s for s in supports if len(s) == 4]
    high = [s for s in supports if len(s) == 6]
    blocks = low + [frozenset(COLS) - s for s in high]
    triples = Counter(t for b in blocks for t in combinations(sorted(b), 3))
    changes = Counter(tuple(sorted(b - a)) for a in low for b in high if a < b)
    require(set(triples) == set(combinations(COLS, 3)), "Missing canonical triple")
    require(set(changes) == set(combinations(COLS, 2)), "Missing two-column change")
    require(set(triples.values()) == set(changes.values()) == {len(rows) // 30},
            "Unequal multiplicities")
    return dict(triples=len(triples), changes=len(changes), multiplicity=len(rows) // 30)


def majority_errors(k):
    """Errors on all 420 rows of a uniform k-column majority with fair tie breaking."""
    # Under a high row, 6 of the 10 entries are matches. Low rows are complements.
    mistakes_twice = sum(comb(6, m) * comb(4, k - m) * (2 if 2 * m < k else 1)
                         for m in range(k // 2 + 1))
    errors, remainder = divmod(210 * mistakes_twice, comb(10, k))
    require(remainder == 0, "Nonintegral full-schedule error")
    return errors


def tie_coefficients():
    """Binomial inversion coefficients for the four-column tie-balance proof."""
    def choose(n, k):
        return comb(n, k) if 0 <= k <= n else 0

    return [sum((-1) ** (t - r) * comb(t, r)
                * choose(4 - r, 2 - r) * choose(6 - t + r, 2 - t + r)
                for r in range(t + 1)) for t in range(5)]


def all_rows():
    return [dict(bits="".join("1" if j in cols else "0" for j in COLS), follow=k == 6)
            for k in (4, 6) for cols in combinations(COLS, k)]


def compute():
    decks = schedules()
    decks["full420"] = all_rows()
    result = {}
    optimal = [majority_errors(k) for k in range(11)]
    for name, rows in decks.items():
        p = profile(rows, with_tree=name == "quad60")
        fixed = [s["errors"] for s in p["fixed"]]
        adaptive = p["adaptive"]["errors"]
        require(all(a <= f and f * 420 <= len(rows) * m
                    for a, f, m in zip(adaptive, fixed, optimal, strict=True)),
                "Invalid ordering of error bounds")
        if name in ("half30", "quad60"):
            p["incidence"] = incidence(rows)
        if name == "full420":
            require(adaptive == fixed == optimal, "Full design does not attain minimax value")
        result[name] = p
    return dict(decks_sha256=SHA256, columns="zero-based", tie_coefficients=tie_coefficients(),
                majority_errors_per_420=optimal, schedules=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate certificates.json")
    data = compute()
    text = json.dumps(data, indent=2) + "\n"
    if parser.parse_args().write:
        OUTPUT.write_text(text, encoding="utf-8")
    if OUTPUT.read_bytes() != text.encode("utf-8"):
        raise ValueError("certificates.json differs from the generated certificates")
    for name, result in data["schedules"].items():
        print(name, "fixed", [c["errors"] for c in result["fixed"]],
              "adaptive", result["adaptive"]["errors"])
