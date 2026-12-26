# How much can the missing runtime matter?

**The unmodified Rnj comparison is incomplete.** The [registered loss bounds](results/bounds.csv) for the panel are −33.9375 to +32.7292 percentage points. They allow each unobserved loss to range from zero to one. There are 60 observed project–profile blocks under that requirement and zero projects with all three. The main article retains the implemented configuration and reports the loader change.

This [post-study sensitivity calculation](LOADER_PLAN.md) asks a narrower question. Suppose all Rnj decisions had been returned for the same tasks. Keep the clients, true requests, their probabilities and both other profiles fixed. Which means could these decisions produce? The exercise makes no prediction about a working implementation. Some mathematical combinations may be impossible for a given model. It uses no new model output.

## Two different restrictions

Each of the 684 Rnj rows in the primary contrast counts once. There are 228 hidden and 456 stated responses, with each hidden response reused under both true rates. A different file or a switch to a completed invalid answer counts as one change. No control or posterior response enters this count.

| Hypothetical response set | Smallest attainable mean, pp | Largest attainable mean, pp | Fewest changes to reach zero or above | Fewest to exceed zero | Fewest to reach a mean of +5 pp |
|---|---:|---:|---:|---:|---:|
| Either file, valid replies only | −8.882 | +7.674 | 14 | 14 | 134 |
| Either file or a completed invalid reply | −22.549 | +29.618 | 4 | 4 | 44 |

These are total counts across the panel. For valid replies, the best mean after 13 changes is −0.02778 pp. At 14 it is +0.02778 pp. In one construction the stated responses change eight times in P07 and six times in P15. All 14 changes reduce the loss by 0.8 on a row with weight $1/(16\cdot3\cdot30)$. Hidden responses with equal request weights cannot move the mean by changing files.

The four-change example works differently. Replacing all four P05 hidden replies by invalid ones raises that arm's loss from 5/16 to 1, taking the panel mean just above zero. This improves the signed comparison by **making the hidden interface fail**. It offers no evidence of better inference. There were no invalid main replies in the recorded run. None of these thresholds describes a bootstrap endpoint.

For the second restriction give each project its own allowance of at most $k$ changed answers, using the same $k$ for all projects. The possible count per project is 24 for distinct calibration outputs and 12 for a shared output. This is an absolute cap. A change at one project does not consume another's allowance.

| Hypothetical response set | First cap with possible upper endpoint ≥ 0 | First cap with possible lower endpoint > 0 | First cap with possible lower endpoint ≥ 5 pp |
|---|---:|---:|---:|
| Valid only | 1 | 2 | 7 |
| Including invalid terminals | 1 | 1 | 3 |

For example, the valid-only vector maximizing every project with $k=1$ has a mean of +0.285 pp and an interval of [−0.250, +0.813] pp. With $k=2$ the maximizing vector gives +1.319 and [+0.764, +1.868] pp. These require intentionally favorable changes across projects. The second table does not claim that two answers across the whole panel suffice. A largest attainable **lower** endpoint of 4.493 pp at $k=6$ misses the benchmark. At $k=7$ it reaches 5.361 pp. [All caps](results/loader_caps.csv) include both favorable and unfavorable directions.

## Why the extrema are attainable

Write $d$ for a project's fraction of differing calls. The matching explicit option agrees on each input. With a unique calibration output the stated loss of a valid reply is $0.1d$ or $0.9d$. With a shared output it is $d/2$. A valid hidden reply also always has loss $d/2$. Let $m$ be the smaller stated loss. Valid Rnj contrasts therefore range from $m-d/2$ to $d/2-m$. Permitting completed invalid answers extends the endpoints to $d/2-1$ and $1-m$. Average with the two fixed profiles in each project, then take the project mean. The unrestricted endpoints agree with the direct comparison of selected and explicit calls.

At a fixed count, changing one reply affects only its own weighted term. For each row keep the largest positive change available, then take the largest of these up to the budget. A better assignment would have to use a worse operation at some row, replace a larger gain by a smaller one or exceed the budget. Negating the changes yields the other endpoint. A separate dynamic program retains all allowed operations and checks the optimum for every budget. Calculations use units of $1/115200$ of the panel mean. Project-level gains use units of $1/3840$. No threshold uses rounded percentages.

Under the per-project cap, each project may independently take its optimum. All project multiplicities in each bootstrap draw are nonnegative. Thus the same allowed vector maximizes **every** draw, and hence every sorted order statistic. The minimizing vector works identically. We use the 10,000 CPython 3.11 draws and ranks 250 and 9,750 specified in the registration. An additional interval implementation checks the baseline, the unrestricted extrema, each first crossing and its predecessor. The same proof would not generally justify optimizing each draw independently with a single total budget.

## Reproduce

Run from a checkout or from the root of the extracted review package.

```sh
python3.11 -ISB paper/xq6eu_tse/loader.py
python3.11 -ISB paper/xq6eu_tse/test_loader.py
```

[Individual loss terms](results/loader_moves.csv) · [first crossings](results/loader_crossings.csv) · [attaining operations](results/loader_witnesses.csv) · [verification summary](results/loader.json)

The loss columns in the first table are in eightieths. The signed weight multiplies their differences. The operation list records mathematical alternatives by design identifier. It contains no replacement replies. A selected construction estimates neither the number nor the direction of changes that would occur under a repaired loader.
