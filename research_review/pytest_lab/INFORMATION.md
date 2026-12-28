# When does displaying an issue lower the minimum possible test loss?

**SYNTHETIC DATA, 28 December 2026 UTC.** This is an AI-assisted mathematical check of interpretation. The [local plan](README.md#how-much-could-a-split-between-prompts-identify) at `1b2dfd79` followed the first synthetic example. The examples and the punctuation control were already known. The check changes no draft field, denominator or measure. It supplies no observations about GitHub or model performance.

Two different questions can be asked about the same panel.

* Does one **particular** decision rule choose files with lower loss when it sees the issue? This is the [planned descriptive contrast](../v2/ANALYSIS.md) when the decisions are observed.
* Does the extra field let **any** fixed function of the displayed bytes distinguish targets that otherwise force contradictory answers? Compare the two lowest possible empirical losses after seeing every test result. This diagnostic deliberately allows hindsight. It has no train/test split.

If every hidden-condition request is unique, a lookup table already identifies every observed request. It can attain the same minimum as a table that also sees the issue, even when the model benefits greatly from reading it. Conversely, one punctuation mark can let a lookup table separate conflicting targets. No new factual information about the program is necessary. Both examples rule out interpreting the change in minimum as evidence of comprehension.

## Exact criterion, including reversed chronology

There are $n$ tasks, two files each, four equally weighted layouts per arm and a common template. The two displayed source strings have to differ within each task. [The checker](information.py) reconstructs each full request, verifies the source-to-letter assignment and checks that the four bodies per task in each arm coincide as sets or do not overlap. Shown groups must nest in withheld groups. The checks reject an omitted layout, altered envelope, changed candidate order or displaced request. Unknown replies remain in the schedule.

In each withheld group $h$, index the pair of **visible strings** in lexicographic order. The older file can be either string. Indexing by file age could count identical preferences as opposing ones. Let $\ell_{i0},\ell_{i1}\in\{0,1\}$ be the two test losses in this common orientation. Positive $d_i=\ell_{i1}-\ell_{i0}$ favors string 0. Write $d_g=\sum_{i\in g}d_i$ for the margin of a group. A tie contributes zero, including two failures. Let $F$ count tasks with two failures. For arm $a$, partition the tasks into groups $\mathcal{G}_a$ with identical sets of four request bodies.

On each layout, choosing the better letter for a group costs the smaller of its two summed losses. The four body-specific assignments can be chosen independently, and each can implement the same choice of visible source. Hence the minimum **fraction** of failures is

$$
b_a=\frac{\sum_i(\ell_{i0}+\ell_{i1})-\sum_{g\in\mathcal{G}_a}|d_g|}{2n}
=\frac{F+\sum_{g\in\mathcal{G}_a}\min(n_{g,+},n_{g,-})}{n},
$$

where $n_{g,+}$ and $n_{g,-}$ count strictly positive and negative task preferences. The same lower bound applies in expectation to a policy with a common answer distribution for each exact body. A mixture of the two group sums cannot beat their minimum. Realized stochastic replies need not obey a common deterministic mapping.

Within one withheld group $h$ let $P_h$ be the sum of positive margins of its shown subgroups, and $Q_h$ the sum of the magnitudes of negative margins. Then

$$
b_W-b_S
=\frac{1}{2n}\sum_h\left(\sum_{g\subseteq h}|d_g|-\left|\sum_{g\subseteq h}d_g\right|\right)
=\frac{1}{n}\sum_h\min(P_h,Q_h).
$$

Here the inner sums run over shown subgroups. A reduction requires and is implied by at least one withheld group splitting into subgroups with **opposing strict majorities among discriminating tasks**. A split alone is insufficient. This quantity lies between zero and $\lfloor n/2\rfloor/n$. Empty panels have no rates. Counting both failures separately matters for the absolute minima, though their contribution cancels from the difference.

## Link to decisions and shared missing outcomes

Let $r_W,r_S$ denote the actual loss fractions for a fixed completion. Then

$$
r_W-r_S=(b_W-b_S)+(r_W-b_W)-(r_S-b_S).
$$

The last two terms in parentheses are each nonnegative for a fixed rule of request bytes. A completed invalid response costs 1 and cannot improve either minimum. When identical requests elicit different replies, the corresponding difference can be negative. The checker counts these conflicts without changing any replies. With a missing suffix the recorded bounds allow independent completions for each absent reply, so even an absence of *observed* conflicts cannot establish consistency. The identity is arithmetic. It does not identify a causal mechanism.

Each unknown file verdict is completed once per task and reused in both arms and all layouts. Each missing reply can complete as A, B or invalid. To find a sharp endpoint for any reported linear combination, keep the best assignment for each attainable net margin within a shown group. Include the term in the sum of both file losses immediately. For fixed losses, fill unresolved answers with a least costly choice or an invalid according to the signed objective. Close each shown group with its absolute-margin term. Combine siblings by adding their margins before applying the withheld absolute value. Discarding an inferior assignment at the same margin is exact because all future terms depend on that group only through this margin. Finally add the independent parent extrema. Reverse signs for a maximum.

Every endpoint comes with a completion that is re-scored by reading both candidate strings directly from the serialized messages and comparing summed letter costs for each full byte string. The bounds are coordinatewise. Different extrema can require different completions. They do not imply that intermediate fractions are all attainable.

A second calculation ignores replies and uses only the interval $[l_g,u_g]$ of possible margins in each shown group. For a given parent, the lower contribution in task units is

$$
\min\left(\sum_g\max(0,l_g),\sum_g\max(0,-u_g)\right).
$$

This follows by minimizing each side of the inner minimum. For the upper contribution choose an endpoint per shown group. Increasing the absolute margin without changing its sign can never decrease $\min(P_h,Q_h)$. For every attainable positive total retain the largest negative magnitude. This independently handles imbalanced splits. With three groups of ten fully unresolved tasks, each group has only one net sign. At most one sign can occupy two groups, so the maximum reduction is $10/30$, below the generic $15/30$ upper bound.

## Synthetic checks

| Invented setting | Positions per arm | Minimum W | Minimum S | Paired drop in minima | Paired drop for stipulated replies |
|---|---:|---:|---:|---:|---:|
| Same 12 cases, always A | 48 | 8 | 8 | 0 | 0 |
| Same 12 cases, previous then merged | 48 | 8 | 8 | 0 | 0 to 16 |
| One changed punctuation mark | 48 | 8 | 4 | 4 | No replies transferred |
| Two cases, one passes both, one fully unresolved | 8 | 0 to 4 | 0 to 4 | 0 | No replies |

All numeric outcome columns count failures or their signed differences. The second rule uses concealed chronology as a deliberate stress case. The first two rows reuse the same [48 synthetic executions](README.md#opposite-tests-behind-the-same-request) and the same four unknown verdicts. The one-byte control changes one displayed issue only. Its limits describe a look-up table. In the final row, the two displayed issues differ. The missing file pair determines the same minimum in both arms. Subtracting separate intervals would admit a spurious improvement of four failures.

[Tests](test_information.py) enumerate all letter functions on the small request sets, every file completion and all missing replies for 324 two-task panels. They also cover 40 seeded heterogeneous panels, reversed chronology, different source pairs, both-pass and both-fail cases, corrupted records, counterbalancing, the empty panel and four 30-task settings with 60 unknown file verdicts and 240 missing replies. The recorded contrast is compared with the unchanged draft scorer. No repeated display is treated as a new repository.

~~~sh
python3.11 -ISB research_review/pytest_lab/test_information.py -q
python3.11 -ISB research_review/pytest_lab/information.py
python3.11 -ISB research_review/pytest_lab/information.py --certificates
~~~

The two output digests with a final newline on CPython 3.11.18 are `b0c617a77b73f98be2fd38ad6b79ceda0dd652c72c7500f0b4b4c51dc4a4df82` and `305b7fb93aa1f3ef39974033f41a3df1183f79675e8849c9b977dc3018fbfe1a` respectively. The optional witnesses use physical file order (previous, merged), with fills in arm order (withheld, shown). A fill only applies to absent replies. No proposed OSF archive includes this development exercise.
