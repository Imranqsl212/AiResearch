# What can thirty independent projects distinguish?

**Hypothetical design calculations.** These examples apply two decision criteria to new, explicitly assumed populations. The [calculation plan](DESIGN_SCENARIOS_PLAN.md) was recorded after the study and before computing these numbers. No observed contrasts are inputs. The [OSF plan](https://osf.io/xq6eu/overview) gives approximate half-widths for hypothetical project standard deviations. A half-width alone does not supply a probability of meeting a decision rule.

## Same average effect, different probability of a decision

Consider independent projects with complete schedules and valid answers. Each contrast is $+a$ with probability $p$ or $-a$ otherwise, so $\mu=a(2p-1)$ and the standard deviation is $\sqrt{a^2-\mu^2}$. For example, either sign of $a=0.20$ is feasible if four of eight withheld outcomes differ and every stated pair reverses, correctly or oppositely, on a distinctive observation. The other amplitudes correspond to two and six differing outcomes. These are deliberately simple hypothetical project types, far more homogeneous within project than the saved responses.

Suppose the underlying average improvement is exactly **+5 percentage points**. The table integrates over independent samples of projects and over 10,000 independent bootstrap draws for each sample. The direction criterion requires a lower endpoint above zero. The stronger benchmark requires a lower endpoint at least +5 points. The latter is a subset of the former.

| Amplitude in points | Probability of a positive project | Direction, 30 projects | Benchmark, 30 projects | Direction, 60 projects | Direction, 120 projects |
|---|---:|---:|---:|---:|---:|
| ±10 | 3/4 | 80.34% | 3.74% | 98.17% | 99.99% |
| ±20 | 5/8 | 25.79% | 3.26% | 48.31% | 75.79% |
| ±30 | 7/12 | 13.26% | 2.92% | 24.21% | 40.71% |

The small benchmark probabilities at its boundary are expected. A lower confidence bound rarely reaches the true mean. With a true mean of +10 points the 30-project benchmark probabilities in the same order are 100%, 34.81% and 16.68%. The first population is then degenerate. With mean zero each of the three 30-project scenarios gives about 2.14% per direction. This describes these particular discrete populations. It does not imply general size control.

## Calculation

Given $k$ positive projects among $n$, the number $B$ of positives in a resample is binomial with parameters $n$ and $k/n$. Its contrast is $T=a(2B-n)/n$. For $M=10,000$ independent resamples, the lower order statistic is rank 250 and the upper rank 9,750.

| Event | Single-resample probability $q$ | Required number among $M$ |
|---|---|---:|
| Lower endpoint above zero | $\Pr(T\le 0)$ | at most 249 |
| Lower endpoint at least 0.05 | $\Pr(T<0.05)$ | at most 249 |
| Upper endpoint below zero | $\Pr(T\ge 0)$ | at most 250 |

For each event, take the corresponding binomial lower tail with parameters $M,q$. Average it using the probabilities of $k$ from the original binomial law with parameters $n,p$. This integrates Monte Carlo variation. The code uses rational mass for the small counts, then decimal recurrence in both directions at 65-digit precision for the long tails. The largest nonmonotonicity in the initial near-one numerical check was below $5\times10^{-62}$. The check now tolerates $10^{-53}$ for this numerical comparison alone. Reported probabilities are unchanged by that check. The registered tie tolerance and decision tests are untouched.

[Scenario probabilities](results/design_scenarios.csv) include two other checks. The exact empirical-law percentiles remove Monte Carlo noise. A fixed-seed calculation also places positive projects first or last in the roster at $n=30$ and runs the registered index stream on each arrangement. In both arrangements direction requires at least 21 positive projects for each of these equal-amplitude populations. Benchmark counts are 27, 24 and 23, respectively. [Count thresholds](results/design_thresholds.csv) apply only to the stated two-point supports. The actual project contrasts differ in magnitude and include zeros. No decision on the observed panel can be read from those counts.

Independent sampling from a two-point population is a modeling assumption. Project selection, shared dependencies, missing blocks, unknown runtimes, invalid responses and changes across prompts all limit its use for planning. Repeating many queries on the same projects cannot supply the independent sampling assumed here. Increasing the number of projects does not fix an unrepresentative sampling frame.

```sh
python3.11 -ISB paper/xq6eu_tse/design_scenarios.py
python3.11 -ISB paper/xq6eu_tse/test_design_scenarios.py
```
