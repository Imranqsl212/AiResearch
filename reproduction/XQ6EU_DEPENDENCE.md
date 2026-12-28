# Could additional project links remove the negative upper endpoint?

## Retrospective plan

27 December 2026 UTC. Before this calculation we have seen the project effects, the two recorded connected groups, the exploratory operation groups, the project and linked intervals, and several other sensitivities. This is an additional stress test. It has no confirmatory status. Retain the complete implemented XQ6EU panel and its original mean, including the adjusted Rnj profile with weight one third. No observation, exposure or task will be added or removed.

1. Recompute all project contrasts on the saved inputs and compare to the article. Reconstruct pair links from the archived owner and shared package footprints. Reconcile their components with the recorded grouping. Treat a link as an assumption that two projects must travel together in a resample. It does not measure statistical dependence.
2. With $m$ nonempty components, sample $m$ components uniformly with replacement. Carry all project scores and their counts together. Divide by the number of projects drawn. Count the ordered draws exactly. Keep the registered 10,000-draw project interval unchanged. Compare both existing exact percentile benchmarks.
3. For the observed links inspect **all distinct partitions** obtained by including any subset of links. Those are weaker grouping assumptions. Separately, start with every recorded link and allow any one or two further mergers between components. If neither allows a nonnegative upper endpoint, include all partitions with three further mergers. Count partitions once, regardless of how many link sets or orders produce them. This is a stress envelope over hypothetical connections, without any estimate of their likelihood.
4. Report how often, over ordered resamples, the mean is at least zero. At each number of mergers report its minimum, maximum and the number of partitions whose exact 97.5th percentile reaches zero or above. Also compute full exact percentiles for a representative maximizing partition at each depth. Ties may have different quantiles. Show the previously published operation grouping separately, both alone and joined with the footprint links. The labels were chosen post hoc. They do not establish independence or dependence.
5. Verify the sign criterion by full distribution reconstruction for representative partitions and by independent enumeration on small synthetic panels. Check partition totals and compare a separately derived count of distinct sign laws. Keep a witness of each extreme and enough information to check it. No tail frequency here is a significance test, posterior probability of H1, or repeated-sampling coverage guarantee.

## Further question after the first pass

The first calculation found 170 partitions reaching zero at three joins. The maximizing example placed three additional projects in the large support block. We had also seen the interval for the five operation groups include zero. Before summarizing the 170 cases, separate one four-block component, a triple and a pair, and three pairs of initially distinct components. Verify all counts using ordered merger histories divided by their multiplicities, the reversal identity on S8, and a separate coefficient recurrence. Check whether the additional mergers can be supported solely by shared operation labels. Here an allowed merger requires a path of such links among the initial components inside the final component. This is a descriptive explanation chosen after seeing the first calculation. The labels do not establish actual dependence.

## What the archived panel permits

**Three additional component mergers are necessary and sufficient for a nonnegative exact upper endpoint under the scheme below.** No change occurs to the observed −0.75 percentage point (pp) mean. The [registered project interval](../paper/xq6eu_tse/results/contrasts.csv) remains [−1.3125, −0.1944] pp, rounded to four places. The question is how sensitive a *resampling description* is to the assumed unit. Neither the total number of possible groupings nor the fraction meeting a threshold tells us how likely any grouping is in this software ecosystem.

We rebuilt the scores from the archived files and decisions and compared them with [all 30 project effects](../paper/xq6eu_tse/results/projects.csv). Two projects are connected when they share a repository owner or the intersection of their runtime footprints includes any package, including the target itself. All 30 recorded owners differ. Eight shared-package edges connect P06 to P07 through webencodings, all six pairs among P07, P08, P21 and P24 through six, and P09 to P28 through idna. This gives a block of five, a pair, and 23 isolates. The [S8 archive](../paper/caller_study/output/Intent/S8_File.zip) member `Statistics/Panel/reuse.csv` reports the transitive groups. Dependence through maintainers, build tools or shared practices need not follow these edges.

### When does the interval touch zero?

Draw as many components as the partition contains. If a component appears twice, include every project in it twice. Give equal weight to every project occurrence. For each partition let $r$ be the exact fraction of these ordered draws with nonnegative mean. With the discrete inverse-CDF convention, the 97.5th percentile is nonnegative **if and only if** $r>1/40$. At equality there is already 97.5% of mass strictly below zero. This is a check of a percentile definition on the recorded values. No threshold on $r$ is a decision about a population parameter.

| Grouping | Distinct partitions | Multisets of sums | Smallest r, % | Largest r, % | Upper at least zero | Example interval at largest r, pp |
|---|---:|---:|---:|---:|---:|---:|
| Any subset of the eight edges | 60 | 44 | 0.18935 | 1.29373 | 0 | [−1.41414, −0.08464] |
| All recorded links | 1 | 1 | 0.44140 | 0.44140 | 0 | [−1.23874, −0.19345] |
| One additional merger | 300 | 95 | 0.03160 | 1.03714 | 0 | [−1.25613, −0.10833] |
| Two additional mergers | 40,250 | 3,656 | 0.00724 | 2.32484 | 0 | [−1.31466, −0.01603] |
| Three additional mergers | 3,200,450 | 75,380 | 0.00066 | 4.43151 | 170 | [−1.35833, +0.07246] |

The first row includes both the project-only and all-links groupings. It also includes a partition with P06–P08 together and P21 with P24 that has larger $r$ than either. The two endpoints of a sequence of dependence assumptions need not bound its intermediate cases. The count of distinct sums refers to multisets of component totals, retaining multiplicity. Different partitions with the same multiset have the same sign counts but need not have the same fractional quantiles because component sizes can differ.

Starting with all links, one maximizing example at successive depths attaches P29, then P22, then P03 to the five-project block. The idna pair stays intact. Each of the three added projects and P06 perform encoding in the [exploratory classification](../paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md). Their actual dependence is unknown. The examples were selected for their extreme resampling frequency and cannot justify replacing the primary interval.

### How the groups must join

The local plan at commit `a9217516` preceded counting. The following breakdown was chosen **after** the 170 cases were known, at `2485f464`. Count sizes here in original connected components, including single-project components. A three-join outcome can join four original components, join a triple and a separate pair, or form three separate pairs. The rightmost column restricts joins to those connected by shared operation categories. A single project can connect to a different component through another member of its own component. The resulting graph needs a spanning tree. There need not be a single shared category across every member.

| New group sizes | Upper at least zero / all | Upper at least zero / operation-connected |
|---|---:|---:|
| Four | 60 / 12,650 | 52 / 510 |
| Three and two | 110 / 531,300 | 48 / 8,032 |
| Two, two and two | 0 / 2,656,500 | 0 / 27,243 |

The operation restriction permits 67 possible edges among the 25 initial components. Exactly 100 of its 35,785 three-merger partitions reach zero. The zero count for three pairs is a property of these project scores. It gives no guarantee for a different panel, additional mergers or a model with a different weight.

As a further check on ties, 97 of the 170 upper endpoints are strictly positive. The other 73 equal zero exactly. For this check count resamples strictly above zero and apply the same strict threshold of 1/40. The two programs drop the zero coefficient in different ways. One truncates the polynomial a degree earlier and the other subtracts its last coefficient after calculation.

### A smaller calculation by hand

For an extreme sensitivity scenario, assume every project in an operation family must travel together, irrespective of recorded links. The five families encode, display, normalize, interpret and compute have sizes 10, 6, 4, 6 and 4 and **sums** of −106, −14, 0, 6 and 6 in units of 1/480 of loss. The project estimate is still $-108/(480\times30)$. Of $5^5=3,125$ ordered resamples, 483 are nonnegative, including one all-normalization tie. Any sample that includes encoding has negative total even with four contributions of +6. Among the $4^5$ other samples, all $3^5$ samples without display are nonnegative. With one display, at least three of the other four draws must be positive. This adds $5(4\times2^3+2^4)=240$ samples. With two or more displays even three positive draws are insufficient.

The exact interval is [−1.71053, +0.20833] pp. Respecting both operation and recorded links leaves only three components and 27 ordered draws, eight nonnegative. Their interval is [−1.18750, +0.20833] pp. Both calculations demonstrate how much the unit matters. With so few constructed groups, neither interval estimates population uncertainty reliably. Shared operation is a post hoc classification, not evidence of common contributors or perfectly correlated errors.

## How to check the enumeration

[The first calculation](xq6eu_dependence.py) uses the [forward reconstruction](xq6eu_mix.py) and only signed integer sums to find the potentially crossing partitions. With $m$ component totals $s_i$ and $b=\max_i s_i$, the required count equals the sum of the coefficients up through degree $mb$ in
$$
\left(\sum_i z^{b-s_i}\right)^m.
$$
For negative $b$ it is zero. Each ordered draw contributes to exactly one term. The coefficient digits fit in an integer base larger than $m^m+1$. Discarding degrees above the threshold after each multiplication cannot remove any path ending below it. Summing the resulting digits by reduction modulo the base minus one is exact. The largest possible sum of digits is less than this modulus. Full example intervals use a separate two-coordinate convolution on score and project count. The number of partitions after $d$ links is the Stirling number of the second kind $S(25,25-d)$ when each link joins previously separate components.

[The other calculation](check_xq6eu_dependence.py) verifies the source letters and typed executions using the article's separate input reader, reconstructs scores from correct minus reversed rate switches, and builds links from the locked package metadata. It enumerates ordered pair mergers. A component of size $h$ can form by $h!(h-1)!/2^{h-1}$ internal pair sequences. Interleaving across components gives $d!\prod_i h_i!/2^d$ orders for each final partition. Dividing by that factor prevents large groups from receiving extra weight. To check the coefficients with a different algorithm, write $H=G^m$ and equate coefficients in $GH'=mG'H$. For each witness it groups draws by counts of the nonsingleton components and checks the mass on either side of both reported quantiles. The operation-restricted check enumerates connected sets directly, independently of the first program's edge triples.

Both programs use CPython 3.11 and only the standard library. Run from the repository root. The pipeline passes the report in memory. For a readable summary run the middle command without its JSON option and without the pipe.

~~~sh
python3.11 -ISB reproduction/test_xq6eu_dependence.py -q
python3.11 -ISB reproduction/xq6eu_dependence.py --json |
    python3.11 -ISB reproduction/check_xq6eu_dependence.py
~~~

The [tests](test_xq6eu_dependence.py) include explicit ordered draws on small vectors, distinct denominators, tied draws, every set partition through eight elements at the stated depths, and a changed rank. These additional checks are offline, outside the reviewer ZIP. No follow-up work authorizes new measurements.
