# What can a panel of at most 30 repositories resolve?

**SYNTHETIC DATA · Design sensitivity only.** No empirical effects, model outputs, issue records, test results or observed eligibility rates entered this exercise. The assumptions probe the design. Neither version of the proposed registration gains a population hypothesis test, confidence interval, enrollment target or early stopping rule from these calculations.

**Keep the 30-repository study descriptive.** At the most favorable enrollment count allowed, the reference simulation detects a 5 percentage point difference in about 11% of panels and a 10-point difference in 29%. Non-rejection by this hypothetical t test would leave substantial uncertainty about the generating mean. With complete data a finite-panel contrast of zero is exactly zero for those decisions. Reporting the magnitude, the observed switches, the invalid contribution and the identification range is more informative than classifying the study as a success or a failure.

![SYNTHETIC DATA. Detection across hypothetical designs and false positives at 30 repositories.](power/precision.svg)

## Two different questions

The proposed quantity is the observed average for the selected repositories. Let $X_{ij}=L_{Wij}-L_{Sij}$ on the same layout $j$ with the issue withheld and shown. Loss is 1 for a failing file or a verified terminal invalid and 0 for a passing file. Both arms and all four layouts reuse the previous and merged verdicts for repository $i$. Write $D_i=\sum_j X_{ij}/4$.

* **Finite panel.** The target $G=100\sum_i D_i/n$ is known exactly when all necessary values are determined. With gaps, report the sharp lower and upper endpoints over admissible shared completions. There is no sampling error for this target. For $n=30$, the smallest nonzero grid step is $25/30=0.833$ percentage points (pp). A wholly unavailable task can leave a range $200/30=6.67$ pp wide. At zero yield the mean is undefined.
* **Hypothetical repeated sampling.** Suppose independent repositories could be drawn repeatedly from a specified artificial process. Then $\delta=100 E[D_i]$ is the target in pp. Power below means the frequency of rejecting zero in either direction under that process. Coverage means the frequency that the interval includes the generating $\delta$. Neither quantity describes repeated decoding of the same repositories. The actual roster is purposive, selection can be informative, layouts are fixed and the test can favor the integrated file.

## Reference results with complete observations

Each entry is based on 10,000 simulated panels. The table gives two-sided paired t rejection percentages and the **full** mean 95% interval width at zero. Only the first four sample sizes fit the fixed cap. Negative effects were simulated separately. [Full results](POWER_RESULTS.csv) include both signs, all methods, theoretical moments and Monte Carlo standard errors.

| Repositories | Null rejection | +2.5 pp | +5 pp | +10 pp | +15 pp | +20 pp | Null width, pp |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1.86% | 2.4% | 2.9% | 7.3% | 14.3% | 26.4% | 51.9 |
| 15 | 3.72% | 4.0% | 6.0% | 14.8% | 30.7% | 53.2% | 41.6 |
| 20 | 4.44% | 5.2% | 8.4% | 20.4% | 41.5% | 70.0% | 35.6 |
| **30** | **4.62%** | **6.3%** | **10.9%** | **29.3%** | **58.4%** | **86.6%** | **28.7** |
| 40 | 4.94% | 6.4% | 12.9% | 36.9% | 70.3% | 94.4% | 24.6 |
| 50 | 5.05% | 7.0% | 14.9% | 44.3% | 80.3% | 97.8% | 22.0 |
| 75 | 4.87% | 8.2% | 20.3% | 61.0% | 93.1% | 99.9% | 17.9 |
| 100 | 4.91% | 9.7% | 24.3% | 73.5% | 97.9% | 100.0% | 15.4 |

At $n=30$, rejection for −2.5, −5, −10, −15 and −20 pp was 6.04%, 10.51%, 29.28%, 57.82% and 87.12%, respectively. The simulations hold the withheld baseline fixed, so variances can differ with direction. A rounded 100% in a simulation does not guarantee detection.

### How large would a difference need to be?

At $n=30$, 20 pp is the smallest **tested** magnitude with at least 80% paired t rejection in both directions. At 10, 15 or 20 repositories even 20 pp falls short. At $n=50$ the +15 pp estimate barely reaches 80%, and subtracting two Monte Carlo standard errors takes it below 80%. At $n=100$ even +10 pp falls short. [The grid thresholds](power/mde.csv) give first crossings in each direction for each method, with blanks when none occurs. The second crossing column requires the estimated rate minus two Monte Carlo standard errors to reach 80%. This is a simulation sensitivity check. It does not adjust for selecting among cells.

For scale, the usual two-sided normal approximation to a minimum detectable effect at 80% power is $(1.960+0.842)\sigma_0/\sqrt n$ pp with $\sigma_0$ the null repository SD in pp. The reference SD is 39.15 pp. The approximation gives 20.0 pp at 30 repositories and 11.0 pp at 100. Inverting it gives roughly 121 independent repositories for 10 pp or 482 for 5 pp, assuming unchanged variance. A different sampling design would need to justify that model. These figures are outside the cap and are not recommendations to extend enrollment. A discrete simulated crossing need not equal the normal approximation.

### Why the unit matters

| Procedure at 30 repositories | False positives | Null coverage | Null width, pp | Rejection at +10 pp |
|---|---:|---:|---:|---:|
| Paired t on repository differences | 4.62% | 95.38% | 28.66 | 29.32% |
| Repository percentile bootstrap | 6.86% | 93.14% | 27.01 | 33.73% |
| Exact conditional sign flip | 3.24% | — | — | 24.98% |
| Naive independent layout pairs | 21.46% | 78.54% | 17.96 | 57.94% |

The bootstrap's higher rejection rate at +10 pp comes with excess null rejection. Even treating the four layouts as paired within each arm contrast is inadequate if their dependence within a repository is then ignored. The naive method understates uncertainty. Under the reference null, the within-repository correlation of $X$ is 0.457, giving a variance inflation factor $1+3(0.457)=2.37$ relative to independent layouts.

* **Paired t.** Use the repository mean plus or minus $t_{n-1,0.975}$ times the sample SD of $D_i$ divided by $\sqrt n$. The differences are bounded and discrete. Student calibration is approximate. The computation uses the Student integral with the substitution $t=\sqrt{n-1}\tan\theta$. Critical values at 10, 15 and 100 repositories are 2.26216, 2.14479 and 1.98422.
* **Repository bootstrap.** Resample $n$ complete repositories with replacement and take the 2.5% and 97.5% quantiles of their mean. The empirical distribution of $4D_i$ has at most nine atoms. Powering its probability polynomial to $n$ computes the entire conditional law in floating point without inner Monte Carlo noise. Quantiles use the first cumulative mass reaching the target, with $10^{-12}$ tolerance. This removes numerical resampling noise while leaving finite-sample calibration error.
* **Sign flip.** Conditional on each $|D_i|$, enumerate the distribution of all independent fair sign changes of whole repositories by convolution. Include ties in the two-sided tail of $|\sum_i D_i|$ and reject at probability at most 0.05. A zero sum has tail probability 1. This gives a test only. It requires independent symmetric null differences, a stronger condition than zero mean. The design has no random issue assignment. The sign flips are a model-based benchmark, with no design-based randomization claim.
* **Naive comparison.** Apply a normal interval with sample SD to $4n$ paired layout differences as if independent. Include it solely to quantify the cost of the wrong unit. All interval procedures reject if zero lies outside the closed interval. If variance is zero the interval collapses to the sample mean by convention. Such samples provide no reliable variance estimate. The zero_variance field counts panels with zero between-repository variance in the paired differences. Layout-level variance can still be positive.

## Data-generating assumptions

The reference process gives the two files different binary verdicts with probability $q=0.70$, both failures with probability $f=0.06$ and both passes otherwise. When different, previous fails with probability 0.80. This orientation affects the file identities. The model for the contrast specifies the probability of choosing each loss directly. It assumes no inherent advantage from a label, position, arm order or time trend. The four layouts are exchangeable for planning. The simulation does not estimate presentation effects or the impact of changing prompt content between protocols.

For differing files, draw a task-specific pre-invalid gain $g_i=g\pm h$ with equally likely signs. Set $p=0.50$, $d=0.35$ and $h=0.04$. The joint loss probabilities before invalid responses are

| Withheld loss | Shown loss | Probability |
|---:|---:|---|
| 1 | 0 | $(d+g_i)/2$ |
| 0 | 1 | $(d-g_i)/2$ |
| 1 | 1 | $p-(d+g_i)/2$ |
| 0 | 0 | $1-p-(d-g_i)/2$ |

Map each loss to its physical file. When verdicts tie, use the same binary draws as arbitrary file preferences, assigning the label equal to the previous file's verdict to previous. Either file then receives the same true loss. With probability $c=0.50$ repeat one latent pair across all four layouts. Otherwise draw four independent pairs conditional on this task. Each of the eight actions independently becomes invalid with probability $v=0.02$, incurring loss 1. Set $g=(\delta/100)/(q(1-v))$. The unconditional withheld failure rate is $v+(1-v)(qp+f)=42.18\%$. At zero gain the paired loss correlation is 0.470 and loss discordance is 25.84%. These rates are assumptions or their algebraic consequences.

An independent moment calculation averages over the four outcomes and task classes. For common marginal second moment $a=E[X_j^2]$ and cross-layout moment $b=E[X_j X_k]$ for $j\ne k$, the variance of $D$ is $(a+3b)/4-(\delta/100)^2$. The implementation integrates the shared latent draw before multiplying the independently invalidated outcomes. It checks the simulated mean losses, discordance and standard errors against these moments.

### Sensitivities

Each row changes the reference assumptions as specified. Every scenario crosses 10, 15, 20, 30, 40, 50, 75 and 100 repositories with 0, ±2.5, ±5, ±10, ±15 and ±20 pp except where probabilities would be impossible. No infeasible effect was clipped. The file lists all 992 feasible cells.

| Scenario | Change | Implication in synthetic panels |
|---|---|---|
| `independent_layout_draws`, `repeated_pair` | $c=0$ or 1 | At 30 repositories, paired t rejection at +10 pp ranges from 54.5% down to 19.9%. Shared verdicts and task propensities persist at $c=0$. |
| `lower_baseline`, `higher_baseline` | $p=0.35$ or 0.65 | Withheld failure rates are 31.89% and 52.47%. Corresponding +10 pp rejection at 30 is 28.0% and 29.6%. |
| `high_discordance`, `high_heterogeneity` | $d=0.60$ or $(d,h)=(0.50,0.20)$ | At 30, +10 pp rejection is 18.8% and 20.7%. The latter changes two inputs together. |
| `frequent_invalid` | $v=0.15$, $d=0.40$ | At 30, +10 pp rejection is 26.2%. |
| `invalid_only` | $g=0$ and $v_W,v_S=0.20\pm(\delta/100)/(2(1-qp-f))$ | An expected +10 pp can arise entirely from fewer invalids. Rejection at 30 is 29.6%, close to the reference. Report valid switches separately. |
| `sparse_signals` | $(q,d,h,c,v)=(0.25,0.16,0.02,0.90,0.005)$ | Only 0 and ±2.5 pp fit the grid. Under zero, 44.2% of 10-repository panels and 9.3% at 30 have zero sample variance. |
| `related_pairs` | Neighboring repositories share identical draws in pairs, with one singleton for odd $n$ | This violates independence. At 30, false positives rise to 18.6% for paired t, 23.1% for bootstrap and 15.9% for sign flips. Respect linkage and report component sensitivity. |
| `asymmetric` | Gain +1 on all layouts with probability $(0.25+\delta/100)/1.25$. Otherwise one uniformly chosen loss change of −1 with three passing ties, giving $D=-0.25$. No invalids. | At zero, independent repository means are asymmetric. At 10, sign flips reject 11.65% of the time, despite exact tail calculation. |

## Missing evidence on the finite panel

![SYNTHETIC DATA. Identification range widths and the fraction spanning zero for five evidence losses.](power/missingness.svg)

The [missingness table](power/missingness.csv) reuses each complete reference panel under seven separate masks. For each task enumerate all binary completions of its two verdicts once across all eight positions. Within a completion an unknown decision ranges from the smaller file loss to 1, which includes invalidity. Minimize and maximize the paired contrast directly, then average endpoints. The code checks that each original finite result lies inside every computed range. No test was run on an imputed panel.

**SYNTHETIC DATA, 30 repositories and +10 pp expected gain.** The realized finite-panel gain can be positive, zero or negative under that same expectation.

| Missingness assumption | Mean width, pp | Ranges spanning or touching zero |
|---|---:|---:|
| v1 UID order, mean 5% tail | 9.40 | 24.32% |
| v2 adjacent pairs, mean 5% tail | 9.43 | 24.34% |
| v1 UID order, mean 20% tail | 37.54 | 95.11% |
| v2 adjacent pairs, mean 20% tail | 37.70 | 95.31% |
| Independent 5% per file verdict | 2.97 | 8.55% |
| Missing 25% of failing verdicts and 2% of passes | 6.82 | 19.93% |
| Independent 10% chance of losing an entire task | 20.00 | 54.55% |

For request stops, the number of unsent positions has a binomial distribution with $8n$ trials and mean missing fraction 0.05 or 0.20. Treat the ordering hashes as uniform and independent of data. Under v1, Bernoulli masking has the same distribution as a uniform suffix with that random length. Under v2, order the $4n$ matched blocks uniformly, alternating polarity by repository rank. Start shown on 00 and 11 for odd rank counted from zero and 01 and 10 for even rank. Delete full trailing blocks and only the second response of a cut block. The simulation models an interruption with a usable ledger and eventual verified test outcomes. A failed integrity gate can instead preclude analysis entirely.

Adjacency preserves complete pairs on either side of a cut but cannot reconstruct unobserved choices. Under these exchangeable layouts the two orderings give similar widths. That finding cannot exclude a benefit for controlling temporal drift. The other masks are independent across files or tasks conditional on their specified rates. The inclusion of zero describes the endpoints, even if some interior values are unattainable. A strictly signed range concerns the realized panel. Its agreement with a nonzero generating sign is recorded separately from power.

## Low enrollment

The [yield calculation](power/yield.csv) assumes $m$ completely screened repositories, each independently yielding one selected case with probability $r$ after all filters. Then $P(n=0)=(1-r)^m$. These probabilities illustrate possible attrition. Shared access failures, deduplication, common dependencies and heterogeneous activity can violate independence. An incomplete global census that triggers a stop is outside this calculation.

| Hypothetical rate per completed repository | Expected cases among 30 | Probability of zero | Probability of at least 10 |
|---:|---:|---:|---:|
| 1% | 0.3 | 73.97% | <0.001% |
| 5% | 1.5 | 21.46% | 0.00012% |
| 10% | 3 | 4.24% | 0.045% |
| 20% | 6 | 0.124% | 6.11% |
| 33% | 9.9 | 0.00061% | 55.29% |
| 50% | 15 | <0.00001% | 97.86% |

The fixed-size simulations condition on attaining the stated count. They do not predict the study's yield. Preserve the screening funnel, disclose unresolved repositories and use a feasibility report if nothing qualifies. With a handful of selected cases, show the complete per-repository contrasts and their sensitivity to individual repositories and linked groups. Avoid relaxing eligibility after seeing results.

### Shared causes of exclusion

![SYNTHETIC DATA. Interval widths and empty panels with correlated eligibility.](power/intervals.svg)

A common missing history service or unsupported test convention can correlate eligibility across repositories. [A separate analytic sensitivity calculation](power/dependent_yield.csv) holds the marginal eligibility rate $r$ fixed. For correlation $\rho>0$ draw a shared success probability from Beta$(r c,(1-r)c)$ where $c=1/\rho-1$, then conditionally draw $m$ independent indicators. The empty-panel probability is $\prod_{j=0}^{m-1}((1-r)c+j)/(c+j)$. At $m=30$ and $r=0.10$, the independent result is 4.24%. It becomes 24.71% at $\rho=0.10$. In both cases the expected count is three. The independence threshold for a zero risk below 5% is $r>1-0.05^{1/30}$, about 9.50%. No such rate is guaranteed by protocol changes. The example conditions on completed screening and abstracts from the mechanics of duplicate removal. A global access stop is separately reported as incomplete coverage and cannot be treated as an observed zero.

## Independent calculation without simulation

The [second implementation](power/enumerate_reference.py) reads the reported numbers only for comparison. It uses no draws, simulation functions or scoring imports. For each of the eleven reference effects it enumerates the law of $Z_i=4D_i$ on integers −4 to 4, averaging the two heterogeneity states only after combining layouts. The common latent pair is drawn once in its branch of the mixture. Invalids are independent in both branches. For 30 independent repositories propagate integer probability weights for $(T,Q)=(\sum Z_i,\sum Z_i^2)$ from $(0,0)$, adding $(z,z^2)$ for each atom. The nominal paired t interval has center $25T/30$ and half-width $(25/30)t_{.975,29}\sqrt{(30Q-T^2)/29}$ in points. Check total mass, marginal mean and constant panels. Weights are exact. The separately computed t quantile and square roots use floating point.

| Assumed gain, pp | −20 | −15 | −10 | −5 | −2.5 | 0 | +2.5 | +5 | +10 | +15 | +20 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Rejection by enumeration, % | 86.93 | 58.61 | 29.16 | 10.50 | 6.13 | 4.72 | 6.12 | 10.48 | 28.93 | 58.00 | 86.22 |

At zero, enumerated rejection is 4.7155%, coverage is 95.2845% and the mean width is 28.6658 points. Across all 33 comparisons of rejection, coverage and mean width the largest absolute difference from the simulation is 2.898 Monte Carlo standard errors computed from the enumerated law. The five-standard-error software diagnostic is a numerical tolerance. It has no role in the proposed primary analysis. This check concerns complete independent reference panels only. It cannot establish realistic recruitment, dependence, causal identification or population power.

## Monte Carlo precision and reproduction

The 9,920,000 simulated panels use deterministic SplitMix64 streams with distinct cell seeds beginning at 48106712. Separate streams mask the same complete reference draws. Each cell is an independent simulation exercise. Binary rate Monte Carlo standard errors use $\sqrt{\hat p(1-\hat p)/10000}$, at most 0.5 percentage points and about 0.22 points near 5%. An empirical zero standard error at 0 or 1 reflects the boundary estimate. For continuous summaries use the sample SD across panels divided by 100. At 30 repositories the null mean interval width has Monte Carlo SE 0.058 pp. These errors address simulation variability only.

The results file uses rates on 0–1 scales and pp where named. `theoretical_se_pp` describes dispersion of panel means. `mean_gain_pp_mcse` describes numerical precision of their average. `within_cap` marks sizes allowed by the proposed protocols. The other tables retain the same units. The [driver](power/study.py), [simulation kernel](power/simulate.cpp), [figures](power/figures.py) and [tests](power/test_power.py) use only standard libraries. Use Python 3.11, a C++17 compiler and an available development SDK. From the checkout root run

```sh
python3.11 -ISB research_review/power/test_power.py -q
python3.11 -ISB research_review/power/study.py --verify
python3.11 -ISB research_review/power/enumerate_reference.py
```

The checks compare fabricated panels up to the cap with the v1 scorer (or its packaged copy at `research_review/v2/contrast.py`), enumerate raw bootstrap and sign combinations for small examples, verify t cutoffs, compare analytic moments, parse all three figures and check scheduling independence. The second command recompiles in temporary storage and recomputes all five CSVs and three SVGs for byte comparison. `--workers 1` allows serial execution. For study.py use `--write` only to regenerate the eight products. The last command checks the eleven reference cells by enumeration. No network, model, case acquisition or external Python packages are needed.
