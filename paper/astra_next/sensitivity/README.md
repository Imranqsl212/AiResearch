# How much would the project mix have to change?

Prospective supplement, 15 December 2026. The calculations and tests were written
without access to transfer outcomes. This analysis describes the same ten selected
projects under different weights. It supplies no population inference, uncertainty
intervals or evidence of noninferiority.

Use [guarded, jointly graded free Edit](../transfer/README.md) for each profile
separately. Qwen3 4B Instruct 2507 remains primary. For each project take the
Raw minus Masked vector (P, R) of preservation and repair. Divide each arm's
integer success masses by 100 and 20 respectively. Each project contributes one
pair, keeping its starts, producers and five-rate mixture intact. The four Masked
answers enter once. The point criterion is **P ≥ .05 and R > −.05**. Also use
R > −.025. Check both absolute repair levels even when the criterion holds.

A later [paired resampling diagnostic](RESAMPLING.md) enumerates changes under whole-owner draws from the empirical distribution. It uses the same fixed grades and makes no population claim.

## Reproduce

Run synthetic checks from the repository root with Python 3.11 or newer.

```sh
python3 -B -S -m unittest paper.astra_next.sensitivity.test_tv
```

Only after both waves close and the [frozen scorer](../transfer/score.py) verifies
`transfer/results.json`, run these commands for Markdown or exact JSON on stdout.

```sh
python3 -B -S -m paper.astra_next.sensitivity paper/astra_next/transfer/results.json
python3 -B -S -m paper.astra_next.sensitivity paper/astra_next/transfer/results.json --json
```

The reader applies [the existing summary checks](../planning/pilot.py) to both
profiles and records a SHA-256 digest. These checks reject incomplete rosters and
inconsistent masses. They cannot authenticate the input. Omit this analysis on a
truncated pilot. The CLI reads no response logs and performs no grading.

## Read the sensitivity table

For weights w on the ten projects, total variation (TV) is half the sum of
|wᵢ − 1/10|. A budget of .10 allows moving one project's original share.
Weighting the nine owners equally splits the Pallets share between U02 and U06,
at TV 4/45. Dropping two projects and weighting the other eight equally costs
.20. Enumerate all 45 omissions, count joint passes and show the worst pair
for each endpoint, breaking ties by project ID. This removes the two largest
gains on that endpoint. The two omissions can differ.

For a scalar score, move weight from the lowest scores in order to a highest
score. Exchanging donors or recipients cannot improve on these choices. This
gives sharp upper values, linear between k/10 knots for k = 0,…,9. Negation
gives the lower values. Invert each segment to locate transitions at zero and
the practical thresholds. A budget marked **>** must strictly exceed the given
infimum. **≥** includes the boundary. **Never** means that no mixture can
realize the event.

## One mixture for both endpoints

The two endpoint maxima can require different weights. For example, with only
(0, 0) and (.10, −.10) present, each target is reachable separately. Every
mixture has R = −P, so even P = .05 loses exactly the disallowed five points.

At a fixed TV budget,
let h(a) maximize aP + (1−a)R over weights for 0 ≤ a ≤ 1. For targets p and r,
P ≥ p and R ≥ r are jointly feasible exactly when h(a) ≥ ap + (1−a)r for
every a. Indeed, if the convex compact set of attainable pairs misses the upper
quadrant, a separating line has a nonnegative normal, which can be normalized
to (a, 1−a).

It suffices to check the axes and the values of a where two project scores
cross. Between them the order stays fixed, so h is linear. For **R > r** require
strict slack at each of these finitely many values with a < 1. This is sufficient
because r can then increase by a common positive amount. Take the largest of
the required budgets, excluding equality if any binding condition is strict.
To miss either target take the smaller budget for P < p or R ≤ r, allowing a tie
if either event is reachable there.

JSON uses exact fraction strings and project weights in `weight_order`. A joint
event has a `boundary` mixture, or the event is `null` if impossible. The upper
frontier uses adjacent maximizing mixtures interpolated at P = p if necessary.
When `attained` is false, mixing any positive share of `toward` into `boundary`
realizes the event. The tests independently enumerate small rational weight
grids, including opposing endpoints and ties.
