# How much of the display evidence could be unrelated?

Secondary sensitivity analysis fixed locally on 15 December 2026 without seeing
transfer outcomes. Keep the [pilot](../transfer/README.md) prompts, deliveries,
guarded joint grades and equal project weights fixed. Compare Raw with Masked
Edit separately for Qwen3 (primary) and Granite.

Suppose a share ρ of new displays came from a different runner with a fair deck.
The output still identifies the program that ran. The printed attribution would
then be misleading. This exercise changes the link between the output and the
request. It cannot tell us how often that happens or how a model would respond
to a warning. The prescribed mechanism has ρ = 0.

## A constructed example

Raw delivers the more likely behavior and keeps on ties. Masked switches on
half the contexts and keeps on the rest. Preservation and repair are 80% and
60% with linked Raw displays, 60% and 40% with unrelated Raw displays, and
50% and 50% with Masked. Suppose the share of unrelated displays can differ
between strong (1 or 9 matches), weak (4 or 6) and tied histories.

| Target for Raw minus Masked | Common share | Every allocation | Some allocation |
|---|---|---|---|
| Gain ≥ 5 pp in preservation, lose < 5 pp in repair | [0, 3/4) | [0, 3/8) | [0, 7/8) |
| Same gain, lose < 2.5 pp in repair | [0, 5/8) | [0, 5/16) | [0, 13/16) |
| Both gains strictly positive | [0, 1/2) | [0, 1/4) | [0, 3/4) |

For example, at ρ = 3/8, concentrating all unrelated displays in strong
histories costs 0.4 × 3/8 = 15 repair points. The resulting 45% repair misses
the first target at equality. Uniform mixing costs only 7.5 points. Ties can
absorb a fifth of all displays without changing either endpoint.

At ρ = 1 the two Raw rates sum to the fraction of deliveries passing either
contract. If every Masked delivery passes one contract, simultaneous strict
gains are then impossible even with perfect Raw files.

## Calculation

Within group i let uᵢ ∈ [0,1] be the probability of drawing from the unrelated
runner, independent of the request and chosen before the producer is observed.
At n matches the new probability of executing the requested mode is

    q = (1 − uᵢ) n/10 + uᵢ/2.

Equal priors and symmetry leave each producer equally likely. Its posterior
support is q. Use working-start probability w = q when the producer is installed
and 1 − q otherwise. Pair n with 10 − n at the same uᵢ, so each Masked context
still averages to 1/2. The 40 Masked answers enter once.

Let K and R mark delivery of the installed and alternative behaviors. Compute
Raw rates by summing (wK, (1 − w)R) over 200 rows and dividing by 100. Subtract
the Masked means of (K, R). Write d for this difference at nominal weights w₀.
For group mass mᵢ = rowsᵢ / 200, let vᵢ be its mean of
2(1/2 − w₀)(K, −R). Then

    Raw minus Masked = d + Σ mᵢ uᵢ vᵢ,     ρ = Σ mᵢ uᵢ.

Use one group, then three count groups as above, then separate count groups
for each project and installed mode. Both producers share the same uᵢ. The
last case permits arbitrary variation within these restrictions. All rates
stay between nominal and 1/2 but a strong history may become less informative
than a weak one. The [channel analysis](../channel_shift/README.md) shares the
common path and separately studies ordered rates. Here the budget is the
overall fraction of unrelated displays.

**Sharp intervals.** At fixed ρ, maximize any weighted sum of gains by filling
groups in descending order of their weighted slopes, splitting the final group.
Moving mass from a smaller slope to a larger one proves optimality. The maximum
is piecewise linear and concave in ρ. For *every* allocation to pass, take each
endpoint's minimum separately. Remove both failure intervals from [0,1].
For an upper bound on ρ, require the entire range from zero to that bound to
remain inside the guarantee.

For *some* allocation to pass, the same allocation must meet both targets.
The attainable pairs at fixed ρ form a compact convex set. Separation from the
closed target quadrant would give a nonnegative weighted sum missing its
target. Check weights (a, 1 − a) at a = 0, 1 and where slopes exchange order.
Between these values the maximum is linear in a. Require strict slack whenever
a strict endpoint has positive weight. This finite check allows increasing the
strict thresholds by a common positive amount. Intersect the resulting share
intervals, preserving open ends.

With ρ unrestricted, the largest achievable smaller gain equals the minimum,
over a, of the weighted gain maximized over all allocations. The same separation
argument applies to equal targets. Include crossings with zero because each
group can now be used or omitted. A nonpositive value certifies that these
fixed grades cannot gain strictly on both endpoints under any allowed allocation.
These are algebraic bounds, with no sampling or population interpretation.

## Replay

Run synthetic checks from the repository root with Python 3.11.

~~~sh
python3.11 -B -S -m unittest paper.astra_next.source_shift.test_shift
~~~

Only after both full waves close and the primary transfer replay verifies the
grades, run the following command. Append `--json` for exact fractions, slopes
and input digests. The reader checks both completion headers before opening
`transfer/grades.json.gz`, checks assignment identities and reconstructs guarded
joint grades. It opens no response logs and cannot authenticate the grades by
itself. Omit this analysis on a truncated pilot.

~~~sh
python3.11 -B -S -m paper.astra_next.source_shift --sealed
~~~
