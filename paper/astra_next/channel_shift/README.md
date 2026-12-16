# How much does the assumed link between display and goal matter?

Prospective secondary calculation, 15 December 2026. This analysis was specified
before transfer collection. It asks how the **same fixed deliveries** would score
under different conditional weights on the two hidden goals. The [original
protocol](../transfer/README.md) specifies the nominal mechanism completely.
Other weights deliberately depart from that protocol. They give no evidence
that the nominal probabilities were wrong, or how either model would behave if
shown new instructions. The [project mix analysis](../sensitivity/README.md)
changes a different quantity. Here all ten projects retain equal weight.

## Fixed data and estimand

Use guarded, jointly graded Edit, Raw minus Masked, separately for Qwen3 4B
Instruct 2507 (primary) and Granite 4.0 Micro. Retain invalid deliveries as
unchanged installations. A valid implementation satisfying neither contract
earns neither success. No unseen answer is imputed. This analysis requires
both complete profiles.

Let qₙ be the conditional probability of requiring the behavior that produced
the display when the active runner matches n times. Keep the same displays,
starts and five equally weighted match counts. Use one common symmetric
monotone channel for every case,

    (q₁, q₄, q₅, q₆, q₉) = (1−y, 1−x, ½, x, y),    ½ ≤ x ≤ y ≤ 1.

The original point is (3/5, 9/10). The Masked probability is always ½ because
the five weights average to ½. Each of the 40 Masked deliveries enters once.
The 200 Raw deliveries include 20 with the producer equal to the installation
and 20 different per count. Thus both start classes have probability mass 100
in Raw and 20 in Masked throughout the triangle.

For count n, let K₌ and R₌ count deliveries satisfying the installed and
opposite behaviors where the producer equals the installation. Define K≠ and
R≠ analogously. They come from the original following, inversion and neither
counts. Add these contributions over n before dividing by 100.

    Preserved mass = qₙ K₌ + (1−qₙ) K≠
    Repaired mass  = (1−qₙ) R₌ + qₙ R≠

Subtract the two Masked rates. This gives two affine functions P(x,y) and
R(x,y) for the changes in preservation and repair. It is a special case of the
[weighted grading identity](../decision/README.md). The exported corner values
give sharp marginal ranges. The two best corners need not agree.

## One channel must pass both requirements

For each repair margin m in {1/20, 1/40}, intersect the triangle with P ≥ 1/20
and R > −m. The JSON gives both coefficient triples and the **unordered**
vertices of the passing region's closure. Remove any points with R = −m.
An empty region is recorded as empty even when relaxing the strict inequality
would admit a point.

Distance is the largest absolute change among the five probabilities, equal to
max(|x−3/5|, |y−9/10|). The smallest distance to reversing the nominal pass/fail
status uses the same (x,y) for both endpoints. To fail, take the union of
P < 1/20 and R ≤ −m. For each intersection, cut at the two diagonals through
the nominal point. Distance is affine on every resulting piece, so checking all
vertices suffices, including segments and points. Each piece has at most one
strict inequality. If it is feasible, mixing any point of its closure toward
a strict witness approaches that point from inside. A minimum is attained
exactly when some minimizing vertex meets the strict condition, since a linear
slack on a minimizing face achieves its maximum at a vertex.

A null change means no admissible shift can reverse the status. If `attained`
is false, `boundary` marks the infimum. Moving any positive fraction of the way
from `boundary` to `toward` reverses the status. The separate chance path mixes a
share ρ of an uninformative display into the nominal channel,

    x = .6 − .1ρ,    y = .9 − .4ρ,    0 ≤ ρ ≤ 1.

Substituting in the two affine inequalities gives an exact passing interval,
which may be empty, open at one end or a singleton. The distance along this
path is .4ρ. None of these regions is a sampling interval.

## Offline use

Synthetic tests require only Python 3.11 or newer and the standard library.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.channel_shift.test_shift
~~~

Only after the two waves close, verify the original archived scores, then
print a summary or exact JSON with rational strings.

~~~sh
python3 -B -S -m paper.astra_next.transfer.score
python3 -B -S -m paper.astra_next.channel_shift
python3 -B -S -m paper.astra_next.channel_shift --json
~~~

The channel reader checks the two seals against the freeze headers, validates
the nominal project summaries and reconstructs the integer masses in each
count stratum. It reads no response logs or candidate code. Its input hashes
bind the report to the archived files. The original score replay remains
necessary to connect those files to the underlying records.
