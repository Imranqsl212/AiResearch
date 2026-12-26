# What remains uncertain after a passing check?

The original comparison uses expected disagreement on an input drawn uniformly from eight fixed held-out cases. A second quantity counts a decision once if **any** of those inputs disagrees after a passing check. It does not count that decision eight times. The probabilities include the simulated request distribution. None estimates a failure rate in deployed software.

## Three conditional questions

Write C for passing the separate check, E for at least one disagreement among eight, and D for a disagreement on a uniformly sampled one of those eight. The stated reliability arm has P(C) = 763/900, P(D) = 419/1200, P(C and E) = 107/300 and P(C and D) = 83/360.

| Sampling question | Ratio | Probability | Descriptive paired project interval |
|---|---:|---:|---:|
| For an accepted choice, is there any discrepancy? | 321/763 | 42.07% | 35.34–47.21% |
| For an accepted choice and a random call, does that call disagree? | 415/1526 | 27.20% | 22.00–31.76% |
| Among all disagreeing calls, how many belong to choices that passed? | 830/1257 | 66.03% | 47.80–83.75% |

The **joint** probability of an accepted choice with any disagreement is 35.67%. This remains the false-pass quantity. The first two conditional questions differ by the number of affected inputs. The third reverses the conditioning and counts the disagreeing calls that escaped the check. An example of an undefined rate is P(C given D) for a decision maker supplied with the true request. That policy has no disagreements. Empty entries in [denominators.csv](results/denominators.csv) are undefined, with the number of usable draws recorded.

[forward.py](forward.py) enumerates the two equally likely requests and two equally likely true rates independently. Each runner path adds an integer weight of 9 or 1, with 10 units in total. Each letter/menu layout has equal mass. File order in the posterior adds a further equally weighted bit. The same response is reused when several latent paths share a prompt. Comparing the physical file with the explicit outcome at each call precedes division. The calculation checks all three main inference arms, each fixed profile, the equal-weight panel and eight reference policies. It shares the independent parser in [streams.py](streams.py) and typed executions in [design.py](design.py). It never calls a posterior or loss routine. It rejects an incomplete or invalid main inference arm. The independent [recount](recount.py) implements the registered scoring and bounds including those cases.

## Project population and uncertainty

For each numerator and denominator the project receives the same weight before conditioning. One resample carries both totals and all profiles for each selected project. Divide after summing, retaining defined replicates only. With all 10,000 defined, use one-based ranks 250 and 9,750. [resampling.py](resampling.py) uses CPython 3.11 and seed 20261222. The linked sensitivity samples whole connected components, then divides by the number of projects drawn. No simultaneous inference is intended. A percentile range describes variation under the empirical resampling law. It cannot address purposive project selection.

Raw and weighted proportions answer different questions. There were 271 switches in 1,368 matched posterior row pairs (19.81%). Each project with distinct calibration outcomes contributes twice as many pairs as one with a shared calibration outcome. The mean of the 30 project proportions is **20.49%** (17.85–23.13%). The analogous weighted share of changed outputs is 13.78% (11.85–15.73%). Moving file 0's probability from first to second changes the expected joint false-pass mass by +0.39 points (−0.56 to +1.39). Gross instability can coexist with a small net directional change. See [order.csv](results/order.csv) for counts and linked sensitivities. The net row uses signed tenths of false-pass probability as the counting unit.

The [exact convolution](results/exact_bootstrap.csv) independently counts all ordered draws of the empirical project and linked-component distributions, using multiplicities and rational arithmetic. The respective numbers of distinct means are 950 and 24,093. The exact 2.5% and 97.5% quantiles in points are [−1.32639, −0.19444] and [−1.23874, −0.19345]. This diagnostic checks Monte Carlo variation. The 10,000-draw interval remains primary. The auxiliary last-digit rounding difference in S8 is documented in [DEVIATIONS.md](DEVIATIONS.md).

The [hypothetical design examples](DESIGN_SCENARIOS.md) separately calculate the probabilities of meeting the directional and practical criteria for assumed independent project distributions. These calculations use no measured effects.

## Same decisions, different criteria

With two choices and no invalid main replies, each project's expected loss factors into its probability of choosing the other file and the fraction of inputs on which the two files differ. This lets us keep the exact same responses and vary only the outcome comparison. The [endpoint table](results/endpoints.csv) includes per-profile results and leave-one-out ranges.

| Criterion | Differing inputs | Projects | Hidden minus stated (pp) | Wins / ties / losses |
|---|---:|---:|---:|---:|
| Registered comparison | 164/240 | 30 | −0.7500 | 7 / 9 / 14 |
| Keep only pairs of normal returns within each project | 153/229 | 30 | −0.7292 | 6 / 11 / 13 |
| Document subset, serialized text | 29/40 | 5 | −1.0417 | 1 / 1 / 3 |
| Same subset, recorded reader equality | 2/40 | 5 | −0.0417 | 1 / 3 / 1 |
| Same subset, compare parsed values ignoring mapping order | 1/40 | 5 | −0.0833 | 0 / 4 / 1 |

One of the two reader differences is at P20 in nested ordered mappings. Removing that distinction removes the one positive contrast on these five projects. The P03 carriage return still differs. None of these screens establishes which representation a caller requires. No missing reader was coded as agreement.

Run `python3.11 -ISB paper/xq6eu_tse/forward.py` after the main recount. The script compares the full field sets in five S8 diagnostic tables and selected fields of the independent project, risk and matching tables. `test_forward.py` checks weighting, undefined draws, shared calibration, distinct exceptions and a brute-force finite distribution.
