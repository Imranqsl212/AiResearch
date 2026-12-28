# Where can a leave-one-payload-out choice improve on a fixed encoder?

## Retrospective plan before the new decomposition

28 December 2026 UTC. This is a post hoc study of **historical** S5 and S9 literal byte expectations, separate from XQ6EU, the pending GitHub proposal, model responses and any new measurement. The [frame comparisons](../paper/xq6eu_tse/results/fixtures.csv), [best single fit in hindsight](../paper/xq6eu_tse/BODY_CONTRACTS.md), [source selection](../paper/xq6eu_tse/SELECTION.md), [file comparison](../paper/xq6eu_tse/FILE_EFFECTS.md) and synthetic [revision-mix demonstration](../research_review/pytest_lab/ALIGNMENT.md) are known. The hindsight argument shows the held-out procedure cannot beat the better of the two project-wide constants. Check the stronger statement below.

1. With exactly two fixed encoders, minimize the total mismatch count on all **other** payload groups. Break ties consistently. Test the implication that if the fitted choice varies across omitted groups **within one project**, the sum of held-out mismatches is at least as high as that of the *worse* of the two constants. Derive equality conditions. If true, a project gaining over compact must use the legacy encoder on every fold. Seek counterexamples to the implication for three policies, changed evaluation weights and the distinct file-exclusion rule.
2. Partition gain relative to compact into the product of the average legacy selection share and the average advantage of legacy, the between-project covariance, and the average within-project remainder. Use equal weights per eligible project and equal weights for distinct targets within project. Describe how many projects always select each rule, how many vary and the direction and size of changes within each group. The same quantities should reconstruct the original gains. The reference fixes a marginal frequency in hindsight. It is not an alternative executable prediction. No p-values, population estimates or causal claims.
3. Keep S5, S9 R, E and T separate. Within E report the earlier and later segments separately at the original boundary. Repeat with ties to the other encoder, pooled fixture weights and after removing cross-project file copies where available. Compare matched paths in E, retaining the original path–expectation units, under payload and file exclusion. The pooled and path-weighted scores use different weights. Check rather than assume the stronger implication outside the exact training and evaluation scheme in item 1.
4. Derive the answers offline with two independent checks on pinned archived rows, training totals, payloads, project denominators and conclusions. Verify the algebra by exhaustive small examples. Keep all historical archives, the primary H1, registered claims and future tasks untouched.

## Result after plan `e591cff7`

The 24.50 percentage point gain in historical frame E arose across projects. **All 22 projects that improved chose the earlier encoder on every fold.** Of the 10 projects that changed encoders across folds, six tied the poorer constant and four did worse than both. Here “constant” means using one encoder on all targets of the same project. The training rule still looked at other expectations in that project. A stable decision across folds was an outcome of training.

| Sample | Projects | Targets | Compact throughout | Earlier throughout | Both used | Gain (pp) | Common mix | Between | Within |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S5 releases | 7 | 17 | 6 | 0 | 1 | −7.14 | −4.08 | +4.08 | −7.14 |
| S9 R | 9 | 30 | 5 | 2 | 2 | +16.67 | −6.02 | +31.02 | −8.33 |
| S9 E | 74 | 466 | 42 | 22 | 10 | +24.50 | −1.66 | +30.40 | −4.24 |
| E earlier | 61 | 392 | 38 | 18 | 5 | +26.59 | −3.44 | +32.48 | −2.46 |
| E later | 13 | 74 | 4 | 4 | 5 | +14.71 | +9.78 | +17.54 | −12.61 |
| S9 T | 2 | 8 | 1 | 1 | 0 | +40.00 | −5.00 | +45.00 | 0.00 |

Within each project let $x$ be the fraction of targets receiving the earlier encoder, $d$ the compact error minus earlier error and $g$ the compact error minus fitted error. With equal project weights, $\bar g=\bar x\bar d+\operatorname{cov}_n(x,d)+\overline{g-xd}$. These terms are the last three columns, separately rounded. The middle term measures whether projects that select the earlier encoder more often tend to benefit more from it. These retrospective summaries use reconstructed literal expectations, with no evidence that any end user experienced a defect.

Changing the tie rule to earlier gives +27.38 pp in E, weighting distinct targets equally gives +25.11 pp, and removing cross-project copies and reapplying eligibility gives +27.12 pp on 65 projects. These are separate sensitivities. On 477 matched path–target pairs from 56 projects, the gain is +24.49 pp holding out the payload and +12.67 pp holding out both the payload and file. The last design has overlapping exclusions.

## Why changes within a project cannot explain a gain here

For any finite set of fixed alternatives let $T_a$ be total cost over disjoint groups, $c_{ag}$ cost on group $g$, and $R_{ag}=T_a-c_{ag}$. Let $b$ minimize $T$ and let $a_g$ minimize $R$ for that omitted group. With identical additive costs for fitting and scoring, subtraction gives

$$
\sum_g c_{a_g g}=T_b+\sum_g(T_{a_g}-T_b)+\sum_g(R_{bg}-R_{a_g g}).
$$

Both sums on the right are nonnegative. The first includes at least the largest excess cost of any alternative used. Therefore the left side is at least the cost of the **worst alternative actually used**. Equality requires every training difference in the last sum to vanish and at most one positive term in the preceding sum. If both encoders occur, switching cannot improve over either constant. If every fold uses one encoder, its total is exactly that constant's cost. Both cases give $g-xd\le0$. This is a finite training-rule property, not an out-of-sample guarantee.

The scope matters. For three alternatives with group costs (1,0,2) and (0,1,2), the third is unused. Its cost of four exceeds the held-out total of two. For costs (2,0), (1,0), (0,1) and ties to the first, scoring the second group twice without retuning gives three held-out errors against four for the first constant. For two files X and Y put the earlier expectation for payload A and compact for B in X, with the opposite expectations in Y. Removing the file and payload leaves the correct encoder's example each time. The fitted cost is zero against two for either constant. The partition proof no longer applies.

The related issue of class composition in leave-one-out evaluation is established. See the majority-rule example of [Tsamardinos, Greasidou and Borboudakis, Machine Learning 107, 1895–1922 (2018)](https://doi.org/10.1007/s10994-018-5714-4) and the negative training–test association in [Austin, Pe’er and Korem, Science Advances 11, eadx6976 (2025)](https://www.science.org/doi/10.1126/sciadv.adx6976). The calculation above concerns fixed additive costs on this finite archive. We make no priority claim.

## Reproduce without writing tables to disk

~~~sh
python3.11 -ISB reproduction/xq6eu_holdout.py
python3.11 -ISB reproduction/xq6eu_holdout.py --projects
python3.11 -ISB reproduction/test_xq6eu_holdout.py -q
~~~

The first path reads S9 snapshot facts. The tests read S9 fixture rows and the checked path-pair tables, then reconstruct training choices, signed contributions and all 60 summaries. Both use the same archived S5 loss indicators. The 748 project rows include repeated views and alternative tie rules. These are not 748 independent observations. This analysis stays outside the manuscript and reviewer ZIP.
