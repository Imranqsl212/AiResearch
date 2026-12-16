"""Strict comparison of named metrics. Durations have explicit rounding budgets."""
from collections import Counter
from fractions import Fraction
from math import isfinite


class Audit:
    def __init__(self, wave):
        self.wave = wave
        self.paths = set()
        self.counts = Counter()

    def compare(self, path, original, recount, tolerance=2e-12):
        location = f"{self.wave}.{path}"
        if isinstance(original, dict) and isinstance(recount, dict):
            if set(original) != set(recount):
                raise ValueError(f"{location} field difference {sorted(set(original) ^ set(recount))}")
            for k in sorted(original):
                self.compare(f"{path}.{k}", original[k], recount[k], tolerance)
            return
        if isinstance(original, list) and isinstance(recount, list):
            if len(original) != len(recount):
                raise ValueError(f"{location} length")
            for i, (a, b) in enumerate(zip(original, recount)):
                self.compare(f"{path}.{i}", a, b, tolerance)
            return
        if path in self.paths:
            raise ValueError(f"{location} duplicate comparison")
        self.paths.add(path)
        self.counts[path.split(".")[0]] += 1
        if type(original) in (float, int, Fraction) and type(recount) in (float, int, Fraction):
            if isfinite(original) and isfinite(recount):
                if original == recount:
                    return
                if float in (type(original), type(recount)) and abs(original - recount) <= tolerance:
                    return
        elif type(original) is type(recount) and original == recount and original in (None, True, False):
            return
        elif type(original) is str and original == recount:
            return
        raise ValueError(f"{location} differs ({original!r}, {recount!r})")

    def resources(self, path, original, recount, tolerance=5.01e-7):
        for k in ("input_tokens", "output_tokens", "seconds"):
            self.compare(f"{path}.{k}", original[k], recount[k], tolerance if k == "seconds" else 0)

    def report(self):
        return dict(scalar_checks=len(self.paths), sections=dict(self.counts), discrepancies=0)


def keys(record, expected, label):
    if set(record) != set(expected):
        raise ValueError(f"{label} field or group mismatch {sorted(set(record)^set(expected))}")


def take(data, *fields):
    return {k: data[k] for k in fields}


def combine(pairs):
    """Pool nonoverlapping matched binary tables using counts, never averages of fractions."""
    pairs = list(pairs)
    totals = {k: sum(x[k] for x in pairs) for k in ("n", "both", "left_only", "right_only", "neither")}
    totals["difference"] = Fraction(totals["left_only"] - totals["right_only"], totals["n"])
    return totals
