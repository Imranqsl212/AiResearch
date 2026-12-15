"""Independent finite completion check for the four posterior offers."""
from itertools import product
import json
from pathlib import Path


ARMS = ("cheap", "standard", "expensive", "unavailable")
PATTERNS = tuple(map("".join, product("KSAL?", repeat=4)))
TENTHS = ("1", "4", "5", "6", "9")


def _with_prefix(count):
    """ASK in the first count offers, independently K or S elsewhere."""
    return tuple("A" * count + "".join(tail) for tail in product("KS", repeat=4 - count))


# The proof in README.md exhausts complete optimal response strings. No
# intersection solver, sampled latent parameter or observed response is used.
_TWO = _with_prefix(2)
_ONE_OR_NONE = _with_prefix(0) + _with_prefix(1)
_BELIEF = ("KKKK", "SSSS", "AKKK", "ASSS") + _TWO
_FLEXIBLE = _ONE_OR_NONE + _TWO
COMPLETIONS = {
    "fixed": {"1": ("AKKK",), "4": ("AAKK",), "5": _TWO,
              "6": ("AASS",), "9": ("SSSS",)},
    "belief": {b: _BELIEF for b in TENTHS},
    "quality": {b: _ONE_OR_NONE if b in ("1", "9") else _FLEXIBLE for b in TENTHS},
    "flexible": {b: _FLEXIBLE for b in TENTHS},
}


def subsets(pattern, model, b):
    """All feasible observation masks. Bit 0 is cheap and bit 3 unavailable."""
    if len(pattern) != 4 or any(action not in "KSAL?" for action in pattern):
        raise ValueError("Expected four symbols from KSAL?")
    agreements = {
        sum(1 << index for index in range(4) if pattern[index] == candidate[index])
        for candidate in COMPLETIONS[model][b]
    }
    return frozenset(mask for mask in range(16)
                     if any(mask & agreement == mask for agreement in agreements))


def maximum(pattern, model, b):
    return max(mask.bit_count() for mask in subsets(pattern, model, b))


def check_lookup(lookup):
    """Verify all keys, value types and maximum counts. Return the cell count."""
    def check_keys(value, expected, location):
        if type(value) is not dict or value.keys() != set(expected):
            raise ValueError(f"Wrong lookup keys at {location}")

    check_keys(lookup, COMPLETIONS, "root")
    checked = 0
    for model, rows in lookup.items():
        check_keys(rows, TENTHS, model)
        for b, row in rows.items():
            check_keys(row, PATTERNS, (model, b))
            for pattern, value in row.items():
                expected = maximum(pattern, model, b)
                if type(value) is not int or value != expected:
                    raise ValueError(f"{model} b={b}/10 {pattern} expected {expected}, got {value!r}")
                checked += 1
    return checked


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate lookup key")
    return result


if __name__ == "__main__":
    source = Path(__file__).resolve().parents[1] / "coherence" / "lookup.json"
    count = check_lookup(json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=_unique))
    print(f"Verified {count} synthetic lookup entries.")
