"""Agree on all truth-table cells and all neutral-to-scope transitions."""
from collections import Counter
from itertools import product
import json

from ..role_audit.verify import sealed
from ..record import check
from .study import HERE, STATES, distance, rules


def verify():
    data = json.loads((HERE/"results.json").read_bytes())
    independent = sealed()
    check(set(data) == set(independent) == {"t", "g"}, "profiles")
    for p in data:
        first, second = data[p]["code"], independent[p]["code"]
        check(len(first["layouts"]) == second["layouts"] == 40, "number of layouts")
        check(first["counts"] == {s: n for s, n in second["patterns"].items() if n}, "responses")
        check(first["unchanged"] == second["unchanged"] and first["correct"] == second["all_correct"]
              and first["reversed"] == second["all_reversed"], "complete matches")
        for x, y in (("constant", "constant"), ("name", "named_only"), ("role", "role_only")):
            check(first["fits"][x]["changes"] == second["changes"][y], "distance " + x)
        single = rules()["name"] + rules()["role"]
        misses = Counter(distance(r, single) for r in first["layouts"].values())
        check(second["interaction_required"] == 40-misses[0] and
              second["changes"]["best_single_factor"] == sum(i * n for i,n in misses.items()), "single")
        for part in ("feasible", "blocked"):
            for x, y in product(STATES, repeat=2):
                check(data[p]["tiles"][part][x][y] == independent[p]["tiles"][part][x][y], "tile pair")
    print("Matched 32 possible role patterns and 100 paired transition cells.")


if __name__ == "__main__":
    verify()
