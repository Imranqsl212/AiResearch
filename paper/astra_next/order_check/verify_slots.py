"""Check primary_orders on synthetic rosters. Run with python3.11 -B verify_slots.py.

For n = 6q + r blocks let A and B be the six Raw-minus-Masked column
totals, in tenths, for working and broken starts. Each vector sums to
zero. A slot rule can select any subset for either endpoint and leave
the rest unscored. Its worst absolute drift across endpoints is therefore
max(||A||_1, ||B||_1)/(50n). With m_j masks in slot j, A_j+B_j = 10(n-6m_j).
The triangle inequality gives a lower bound of sum_j |n-6m_j|/(10n).
Moving a mask from a larger count to a smaller one at least two below it
cannot increase this sum by convexity. Balancing the counts at q or q+1
gives r(6-r)/(5n).

After correcting for producer mismatch the two wheels are (-25,1,4,5,6,9)
and its reflection. Six rotations cancel under any common column permutation.
For r distinct remaining rotations, each of the r masked columns is negative
for both endpoints since at most four distinct Raw weights sum to at most 24.
Every pair of rotations contributes two opposite offsets summing to 10 in
those columns. Thus the negative mass for each is 25r-10*choose(r,2),
giving equality. This construction works for every n > 0.

In primary_orders let L be the roster size per swap, u = L mod 6, and
f = 1 if u is 2 or 4, else 0. Write s,z,b for start, producer, swap and
d = s xor z. For fixed d,s,b the shift interval starts at tL and has length
L, where t = 4d + 2s + (b xor (s*f)). Each layout takes a contiguous part.
Whole sextets within a layout cancel, so all columns can be treated as
shared. Pooling over b, then s, then d preserves contiguity.

Fixed letters a = s xor b and c = z xor b fix d = a xor c. The two t values
are 4d+a and 4d+2+(1 xor a xor f). Gap 1 gives consecutive intervals.
For gap 3 the starts are separated by 3 modulo 6 for odd u, and u=0
has no remainder. Gap 2 separates starts by +/-2 for u=2,4. Hence the
two residual windows are disjoint for u<=3, or their complements are
disjoint for u>3. Removing whole cycles leaves distinct rotations again.

Other partitions need separate checks. With two pools, swap 0 alone has
shifts 0,2,4,0 and working totals (-40,16,-11,20,-9,24) up to permutation.
Its worst drift is 3/5, above the four-block optimum of 2/5. If the slot
rule can change by stratum, a pooled endpoint can reach the size-weighted
average of the stratum bounds by selecting the positive columns in each.
"""

from collections import defaultdict
from itertools import product
from pathlib import Path
from random import Random
from runpy import run_path


DRAW = run_path(str(Path(__file__).resolve().parents[1] / "registration" / "draw.py"))
RAW = {f"raw{k}": k for k in (1, 4, 5, 6, 9)}


def endpoint_weights(arm, same):
    if arm == "masked":
        return -25, -25
    working = RAW[arm] if same else 10 - RAW[arm]
    return working, 10 - working


def audit(layouts, tape):
    roster = [(i, None, None, None, bits) for i, bits in enumerate(layouts)]
    orders = DRAW["primary_orders"](roster, tape)
    groups = defaultdict(list)
    for i, bits in enumerate(layouts):
        b = int(bits[0])
        for s, z in product(range(2), repeat=2):
            order = orders[i, s, z]
            if len(order) != 6 or set(order) != RAW.keys() | {"masked"}:
                raise AssertionError(order)
            # Reconstruct both column weights from arm names, independently of shifts.
            weights = tuple(endpoint_weights(arm, s == z) for arm in order)
            for key in (("all",), ("same", s == z), ("indices", s, z),
                        ("letters", s ^ b, z ^ b), ("swap+indices", b, s, z),
                        ("layout+indices", bits, s, z)):
                groups[key].append(weights)
    for key, blocks in groups.items():
        r = len(blocks) % 6
        for endpoint in (0, 1):
            totals = [sum(slot[endpoint] for slot in column) for column in zip(*blocks)]
            if sum(totals) or sum(map(abs, totals)) != 10 * r * (6 - r):
                raise AssertionError((key, len(blocks), endpoint, totals))
    return len(groups)


if __name__ == "__main__":
    rng = Random(412)
    checked = 0
    for size in range(1, 97):
        tape = DRAW["Tape"](rng.randbytes(32768))
        checked += audit(DRAW["layouts"](2 * size, tape), tape)
        checked += audit(["0000"] * size + ["1111"] * size, tape)
        uneven = [f"{8 * b + rng.randrange(8):04b}" for b in range(2) for _ in range(size)]
        checked += audit(uneven, tape)
    print(f"Both endpoints attained the bound in {checked} synthetic strata.")
