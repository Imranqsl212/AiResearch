# Does withholding a test file merely reduce the number of examples?

**Historical GitHub sample E, exploratory.** The [plan](FILE_PLAN.md) describes prior knowledge and the comparison fixed before calculating the size reference. This is an analysis of recorded JSON layout expectations. It has no language model, no calibration observation and no role in the XQ6EU hypothesis.

Consider roster position 264. One test file supplies three distinct expected strings. A second file also contains one of these, a string that both encoders match. The other two favor legacy. To predict one of these latter strings, excluding its payload leaves one vote for legacy and one neutral example. The fitted rule chooses legacy and succeeds. Also withholding its file leaves only the neutral example, so the tie rule chooses compact and fails. Of two possible one-example training sets, one fails. The loss increase of one splits into one half for sample size under uniform selection and one half for which example survives. This is a worked example chosen after the calculation. See [the two rows](results/file_pairs.csv) with fixture prefixes `4832cf3d43` and `7e36654fd2` at slot 264.

## Common denominator

Starting from the stored snapshot facts, we verified the roster and reconstructed assertion sites, file hashes, layout losses, payload membership and training sets. The [comparison log](results/file_checks.json) covers 3,859 rows across eight tables, including all eight historical shared-file sensitivity rows. It checks counts, identities and scoring fields used here. The source for a fixture is an extracted feature record. This check does not repeat every original download or recover lost expected text. The [selection audit](SELECTION.md) and [source replay](results/transport.csv) cover other parts of this chain. A subsequent [check of pinned test files](LOCATIONS.md) now covers every location contributing one of the matched targets.

Of 420 selected repositories in E, 286 returned fact records. For the original payload analysis, 74 repositories with 466 distinct expected strings yielded a 24.50 percentage point reduction in byte mismatch relative to compact. File exclusion requires a different sample. On **the same 477 path–expectation pairs in 56 repositories**, compact error is 44.27%, payload-holdout error 19.78% and file-holdout error 31.60%. Each repository has equal weight, with equal weights across its cases. Positive numbers below mean **increased error** on withholding a file. The original gain tables use the reverse sign.

For a target payload, let $P$ contain all distinct expected strings for other normalized payloads in the same repository. Let $F$ contain the corresponding strings found outside the target path. A string present on two paths survives if the other path remains. We keep exactly the historical matched cases with $|F|>0$. For any training set $A$, select legacy only when it makes strictly fewer errors on $A$ than compact. Let $e(A)$ denote the resulting binary mismatch on the target. Draw $U$ uniformly from the size-$|F|$ subsets of $P$. Then

$$
e(F)-e(P) = \underbrace{\mathbb{E}e(U)-e(P)}_{\text{size}}
            +\underbrace{e(F)-\mathbb{E}e(U)}_{\text{composition}}.
$$

If the counts favoring legacy, favoring compact and tied are $a,b,c$, the number of subsets with counts $i,j,k$ is $\binom ai\binom bj\binom ck$ for $i+j+k=|F|$. Legacy wins if $i>j$. We sum integer counts and take fractions. An independent recurrence over subsets checks every margin. An optional full enumeration also checked every case with both tie policies. The 35,034,141 assignments for the full sample and 14,350,634 after filtering count subsets separately for each evaluated case. No simulation is needed for the uniform reference.

## Results

| Scope and tie rule | Projects | Cases | Smaller training set | Error with P | Expected after uniform reduction | Error with F | Total, pp | Size, pp | Composition, pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full, compact | 56 | 477 | 213 | 19.78% | 20.63% | 31.60% | +11.81 | +0.85 | +10.97 |
| Full, legacy | 56 | 477 | 213 | 17.91% | 19.57% | 29.60% | +11.70 | +1.66 | +10.04 |
| Unshared, compact | 47 | 332 | 151 | 21.01% | 22.04% | 25.72% | +4.71 | +1.03 | +3.68 |
| Unshared, legacy | 47 | 332 | 151 | 18.78% | 19.89% | 23.34% | +4.56 | +1.11 | +3.45 |

Rounding follows aggregation. See [all weights, tie rules and time segments](results/file_effect.csv). Under equal case weighting the full-sample composition term is +14.98 points. It is +11.20 for the earlier 43 repositories and +10.19 for the later 13 under equal repository weighting. These segments have little common support and the later result is sparse. The two segments use 401 and 76 path–expectation pairs, distinct from the earlier 392 and later 74 unique strings used in the broader payload analysis.

The unshared comparison removes every test file whose digest appears in another sampled repository, then refits and checks eligibility. Across all frames, 418 distinct test file digests appear in more than one repository. Digest equality is exact and cannot detect edited copies.

## Dependence and concentration

The first three rows below retain the same 56 projects and weight projects equally for the mean and interval. Components are formed before resampling by linking repositories that share an assertion-contributing test, an owner namespace, or either relation. The interval uses whole connected components with replacement. The final column changes the estimand to weight each component equally.

| Composition term | Groups | Largest | Mean, pp | Group percentile interval | Equal groups, pp |
|---|---:|---:|---:|---:|---:|
| Shared test | 45 | 11 | 10.97 | 0.67 to 22.00 | 3.77 |
| Owner | 51 | 4 | 10.97 | 4.23 to 17.82 | 7.72 |
| Either | 45 | 11 | 10.97 | 0.67 to 22.00 | 3.77 |
| After filtering, shared test | 47 | 1 | 3.68 | 0.56 to 7.50 | 3.68 |

The largest shared component accounts for 144 pairs, including 66 of 76 additional errors. The one correction lies outside that component. Dropping that component leaves a composition term of +2.78 points. Removing shared files throughout the data and refitting retains 47 projects and gives the different estimate above. In the unfiltered sample just 15 of 56 projects contribute a positive composition term, two a negative one and 39 zero. After filtering the corresponding counts are 5, 2 and 40.

The historical procedure used CPython 3.11 `Random(20261222).choices`, 10,000 draws and one-based ranks 250 and 9,750. Here uniform draws are implemented by flooring the product of a unit variate and the group count. The index sequence is shared by all contrasts. Each draw divides total project contributions by the sampled project count. Computing ranks anew after negating a contrast can change a boundary by one order statistic. [All component results](results/file_clusters.csv) retain both original gains and exploratory increases.

Most of the observed gap to the file holdout remains after accounting for the number of distinct training strings under this reference. File location can encode common style, related tests, projects copied together, or differences in what the cases cover. Uniform subsets are a diagnostic comparator. The files were never randomly assigned and the interval does not identify a causal mechanism. Byte conventions may be immaterial to consumers. This result gives no estimate of user-visible harm.

## Reproduction

```sh
python3.11 -ISB paper/xq6eu_tse/file_effects.py --exhaustive
python3.11 -ISB paper/xq6eu_tse/test_file_effects.py
```

The two scopes of the [case table](results/file_pairs.csv) overlap and must be read separately. Match rows by roster slot, path hash and fixture ID. File and payload hashes denote separate objects. Each group identifier has meaning only within its scope, holdout and linkage rule. Exact fractions are stored as text. The `P_` and `F_` columns count votes for a layout, including neutral examples. A `tieL` suffix changes the rule only when the training errors are equal.
