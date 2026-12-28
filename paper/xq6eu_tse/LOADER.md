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

The four-change example works differently. Replacing all four P05 hidden replies by invalid ones raises that arm's loss from 5/16 to 1, taking the panel mean just above zero. This improves the signed comparison by **making the hidden interface fail**. It offers no evidence of better inference. There were no invalid main replies in the recorded run. These thresholds concern the mean. The last table examines the upper bootstrap endpoint separately.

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

## A fixed set of changes across all draws

**Post hoc question.** Could a small set of different Rnj decisions bring the **upper** endpoint up to zero? That would remove the descriptive separation from zero. It would leave the registered requirement on the **lower** endpoint unsatisfied. The [internal plan](LOADER_ENDPOINT_PLAN.md) followed inspection of the main results. Nothing here changes the main analysis or imputes original-loader replies.

We keep every project in place. For each proposed change we add its signed contribution whenever its project appears, including multiple appearances. All 10,000 draws use the same altered panel. With ascending one-based rank 9,750, at least 251 draw totals must be nonnegative. Exactly 250 would put the first such total at rank 9,751. The implemented panel has 36. Even the best single valid switch reaches only 113, and the best pair reaches 231.

The empirical-law check counts all $30^{30}$ equally weighted ordered resamples of 30 projects with replacement. The first value whose cumulative mass reaches 97.5% is nonnegative precisely when **more** than 2.5% of the mass is at or above zero. With a pair of valid switches the largest such mass is 2.47327%. This comparison isolates the effect of using a finite resampling grid. Neither calculation establishes population coverage.

| Allowed changes | Changes at first crossing | All sets at that count | Seeded grid | Full empirical law | Both |
|---|---:|---:|---:|---:|---:|
| Switch files | 3 | 53,101,884 | 21,012 | 27,296 | 20,628 |
| Switch files in distinct projects | 3 | 47,995,200 | 9,936 | 15,072 | 9,552 |
| Switch files or invalidate a reply | 1 | 1,368 | 28 | 28 | 20 |

Each valid set counts unordered prompt IDs, with the other file uniquely determined. The last row counts two possible operations per ID. The last three columns count sets whose upper endpoint reaches or exceeds zero. The distinct-project row is a subset of the first. These counts are **not probabilities of a runtime effect**. In particular, a real loader change could affect many related responses together. Even the two counts of 28 refer to different sets.

As an example, three stated changes in P15 shift the sum from −864 to −672 in panel units of $1/115200$. The mean is then −0.5833 pp and the seeded interval is [−1.2431, +0.1042] pp. A separate construction uses P01, P15 and P28. A single invalid P05 hidden answer can instead raise the upper endpoint by worsening hidden loss alone. [Exact prompt IDs, both endpoints and counts](results/loader_endpoint.json) are recorded for each construction.

**Why the search is exhaustive at the first crossing.** Removing a zero or negative step can only weakly increase every draw. A smallest qualifying set therefore contains strictly positive steps only. A valid hidden change contributes zero. A stated invalid terminal cannot lower stated loss. Hence each prompt has at most one strictly positive operation. Of the 684 prompts, 219 admit positive valid switches. Only those 219 can enter a minimum triple. Grouping by project, operation and gain preserves all draw totals. We weight each group of size $m$ used $j$ times by the binomial coefficient $\binom{m}{j}$ and multiply across groups. The denominator still includes all changes, including adverse and neutral ones. The reported frontier does not extrapolate this pruning rule to counts above the minimum.

The [primary calculation](loader_endpoint.py) reconstructs the costs from S8, uses integer comparisons on the recorded index grid and computes the full-law upper tail by polynomial multiplication with exact integer coefficients. A [second implementation](check_endpoint.py) uses the published per-ID costs, enumerates improving ID subsets, adds ordinary integer totals on a separately generated grid and combines two independent 15-draw sum distributions. It checks the complete distributions for the examples. Synthetic tests also enumerate every draw directly on small panels.

**Observed contrast with the same runtime.** On the six previously repeated projects all 404 Rnj request hashes matched across lanes. No file differed. Substituting the 44 hidden and 88 stated decisions into H1 therefore changes the contrast by zero. The [repeats](results/repeat_effects.csv) share the implemented loader and relative order. They provide no estimate of the missing unmodified-loader outcomes.

## Reproduce

Run from a checkout or from the root of the extracted review package.

```sh
python3.11 -ISB paper/xq6eu_tse/loader.py
python3.11 -ISB paper/xq6eu_tse/test_loader.py
python3.11 -ISB paper/xq6eu_tse/loader_endpoint.py
python3.11 -ISB paper/xq6eu_tse/check_endpoint.py
python3.11 -ISB paper/xq6eu_tse/test_loader_endpoint.py
```

[Individual loss terms](results/loader_moves.csv) · [first crossings](results/loader_crossings.csv) · [attaining operations](results/loader_witnesses.csv) · [verification summary](results/loader.json)

The loss columns in the first table are in eightieths. The signed weight multiplies their differences. The operation list records mathematical alternatives by design identifier. It contains no replacement replies. A selected construction estimates neither the number nor the direction of changes that would occur under a repaired loader.
