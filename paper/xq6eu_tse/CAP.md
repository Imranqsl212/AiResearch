# Sensitivity to the cap on release-test arguments

**Finding.** Equal project weights give almost the same percentage of differing outcomes with and without the cap, 31.86% and 31.76%. Pooling arguments gives 33.58% and 23.59%. These aggregations answer different questions. A fixed pattern in a single client makes a particularly large difference to the composition of the pool. This is a retrospective extension of a diagnostic. It supplies no new inference responses or registered inputs.

## What changed

The [original analysis](UPSTREAM_PLAN.md) used at most the first 32 distinct projected arguments per project in SHA-256 order. After inspecting those results, the tests and the [literal expectations](ASSERTIONS.md), we committed a [separate plan](CAP_PLAN.md) in `166a5f71`. The 27 December 2026 UTC run measured every previously omitted argument in the same static census. The ten registered inputs per project were still excluded. We did not rerun the original 134 arguments. The [batch receipts](evidence/cap.jsonl) preserve each new run in both orders. The earlier screen and its joins remain frozen.

| Project | Previously measured | Added | Total | Different before | Different among added | Different overall | Both return None overall |
|---|---:|---:|---:|---:|---:|---:|---:|
| P10 | 32 | 14 | 46 | 2 | 1 | 3 | 0 |
| P17 | 32 | 46 | 78 | 0 | 0 | 0 | 78 |
| P29 | 32 | 1 | 33 | 22 | 0 | 22 | 0 |

The [flow for all 30 projects](results/cap_projects.csv) and [additional arguments](results/cap_items.csv) distinguish absence of an eligible input from agreement. Four isolated scans verified source paths, digests and the complement of the previous selection. Eight execution processes made 488 calls to the two clients and explicit versions. Of the 61 new arguments, 59 gave equal returns, one gave two different returns and one gave the same exception. All repetitions and explicit comparisons agreed. The P29 `ParseError` is outside its original allowance. We keep it in the unrestricted tally and remove it in the supported sensitivity row. It cannot be an error on a registered trial.

P17 (`parse` 1.20.2) contributes 78/195 arguments. The client uses its own fixed `ID-{:d}` pattern. The screen projects only a test call's second positional argument. On all 78 inputs both clients return `None`. The wrapper is genuinely insensitive on these calls. This also illustrates what the projection discards. We have no evidence that the original tests failed to match their own patterns. We give P17 the same project weight as all other contributing libraries throughout the unrestricted comparison.

## What a change of file can reach

A differing outcome is between two candidate files on the same input. A paired application instead uses the two files selected under opposite probability-row orders, one project, profile and layout at a time. It can change an output only when the choice switches. All model choices are the original ones. The [full table](results/cap_profiles.csv) also gives individual profiles, import-only and support-only restrictions. The last row below requires both a matching static import and a return or permitted exception. Each registered comparison uses the eight original inputs of the **same** contributing projects in that row.

| Input frame | Projects | Differing inputs | Pooled | Equal project | Registered, equal project | Changed applications | Equal project | Registered, equal project |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Capped | 17 | 45/134 | 33.58% | 31.86% | 67.65% | 357/5,568 | 6.20% | 14.71% |
| Additional | 3 | 1/61 | 1.64% | 2.38% | 66.67% | 9/2,592 | 0.89% | 14.41% |
| Union | 17 | 46/195 | 23.59% | 31.76% | 67.65% | 366/8,160 | 6.19% | 14.71% |
| Union with both restrictions | 13 | 42/181 | 23.20% | 30.90% | 67.31% | 323/7,512 | 6.61% | 14.80% |

The union has 46 distinct-return comparisons, 141 same-return comparisons and eight same-exception comparisons. All groups retain the distinction between a project, a distinct argument and a repeated application of a pair of choices. An input taken from a release test can have little relevance to the wrapper, and successful projection need not imply dynamic binding to the target function. The projection cannot establish how frequently a user encounters a discrepancy.

## Exact sensitivity to which inputs were kept

For a project with $n$ eligible inputs and $d$ differing outcomes, let $m=\min(32,n)$. A subset of $m$ contains between $\max(0,m-n+d)$ and $\min(m,d)$ differences. Exactly $\binom{d}{x}\binom{n-d}{m-x}$ subsets have $x$ differences. [The calculation](cap.py) verifies that the counts sum to $\binom{n}{m}$ and stores their [endpoint multiplicities](results/cap_subsets.csv). With the set size held constant, each percentage below has a fixed denominator and nonnegative coefficients on the project difference counts. In particular, the number of switches in a project multiplies the number of differences there. Selecting each project's lower or upper endpoint together therefore attains the respective overall bound.

| Unrestricted comparison with the original cap | Minimum | Observed | Maximum |
|---|---:|---:|---:|
| Differing inputs, pooled | 31.34% | 33.58% | 34.33% |
| Differing inputs, equal project | 31.31% | 31.86% | 32.05% |
| Changed applications, pooled | 5.98% | 6.41% | 6.57% |
| Changed applications, equal project | 6.04% | 6.20% | 6.27% |

These [exact ranges](results/cap_ranges.csv) describe an allocation choice at fixed sample sizes. Removing the cap changes the denominators and can yield other pooled values. No confidence level or population of random releases is attached.

## The third pair of expectations

The [additional site join](results/cap_sites.csv) accounts for all 14 initially unmatched expectations on 13 P10 inputs. This brings coverage of the original static census to 65 sites on 62 distinct project-input pairs. The [typed comparisons](results/cap_modes.csv) retain the absent explicit-option-0 group. Among 61 omitted settings, 47 matched both files and 14 matched file 0 alone. All four explicit option-1 expectations matched only file 1. These are matches to recorded literal values under the frozen type rule. No upstream test code ran.

The [third URL](results/cap_pairs.csv) has digest prefix `d69214a1f8d7` in `tests/test_url.py`. The value expected at line 1356, with the setting omitted, uniquely matches file 0. At line 1360 the explicit option uniquely matches file 1. The three paired arguments all have opposing expectations. Applying the same 24 posterior pairs to each gives 27 changes of the matching expectation in 72 paired applications, including nine on the third argument. The [one-row-per-application comparison](results/cap_links.csv) retains the prior 18 changes in 48 previous applications. Only nine distinct model switches are involved. The calibrated expected loss stays 5/16 for either file. A release author's test for a default and a test for an explicit alternative can both be correct.

## Does agreement with a request imply agreement with a release?

**Exploratory, after the two earlier comparisons.** A local plan at `1205d182` distinguished keeping an upstream keyword from replacing it before matching all decisions. We chose to cross the two directions of change after seeing the project results. The primary study, argument screen and initial joins remain fixed. No additional calls were made.

The preceding URL count describes what the chosen default returns if used without an override. Retaining an explicit argument can give a different answer. Here we preserve the option at each of the four sites specifying it and use the corresponding recorded reference. This assumes ordinary keyword forwarding. We apply each chosen default only at the other 61 sites. All 65 literals agree with file 0 under that rule. File 1 misses three omitted sites in P10 and eleven in P29. Forcing the default even at explicit sites would make the three same-input pairs in P10 impossible to satisfy simultaneously. This distinction matters when interpreting a proposed default-only change.

For each project with linked expectations, compare the stated rate with the added posterior. The [calculation](results/cap_targets.csv) also includes hidden versus stated. Within a project, the fraction of site misses is the weighted average of the two files' miss fractions, with weights equal to their selection shares. Each richer display has one less informative mate. An earlier decision occurs twice. A positive difference favors the richer display. Request gain measures the reduction in expected mismatch on the project's eight withheld calls. Site gain measures the increase in agreement with the release literals. They use different inputs and reference values.

| Project | Sites | Pairs | File switches | Request gain (pp) | Site gain (pp) | Request gain, site loss | Request loss, site gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| P02 | 3 | 96 | 31 | +3.65 | 0.00 | 0 | 0 |
| P05 | 2 | 48 | 9 | 0.00 | 0.00 | 0 | 0 |
| P10 | 47 | 48 | 17 | 0.00 | −0.40 | 0 | 0 |
| P28 | 1 | 96 | 10 | +5.00 | 0.00 | 0 | 0 |
| P29 | 12 | 96 | 28 | +7.50 | −1.91 | 11 | 4 |

Only P29 has a nonzero contrast for both targets. In sqlglot 26.33.0 the 12 matched sites in `tests/test_transpile.py` all omit `identify` and compare the first output string. Eleven sites, all within lines 25–45, match only the unquoted file. One agrees with both. Eleven correlated expectations could encode one convention. There is no evidence here about database results, general software correctness or whether any maintainer would adopt the chosen file. The other 25 projects lack matched sites and cannot be scored on this target.

For example, OLMo 1317 and 1355 share the layout and a one-in-ten chance that the runner used the requested option. The unquoted calibration output thus favors the quoted option. A changes to B. Both return `SELECT 1` on the separate check. The six differing withheld calls include `SELECT x FROM t` versus `SELECT "x" FROM "t"`. Expected mismatch falls from 67.5% to 7.5%, while the count of missed release literals rises from zero to eleven.

Overall, 20 of the 28 switches in P29 reduce simulated risk and eight raise it. Thus (20 − 8) × 0.6 / 96 = 0.075. Thirteen gain release matches and fifteen lose them. Thus (13 − 15) × 11 / (96 × 12) = −11/576. Equivalently, file 1's share rises from 23/48 to 48/96. These repeated site comparisons do not increase the number of distinct decisions.

## Which release arguments could resolve a choice?

This later, post hoc calculation uses the entire argument pool after seeing both series. It is separate from the comparison with literal source expectations. A projected argument supplies a possible question. The historical test does not supply the desired setting of the simulated caller. No new caller, model or library was queried.

Seek a question when the initial check admits both files. Require two typed returns on the same argument, excluding pairs involving exceptions. Look for at least one differing pair without consulting the correctness of a selection, the withheld cases or the expected value in a source test. Use the union of the two receipts. The import restriction additionally requires a matching static import on at least one occurrence of that argument.

| Pool | Unresolved | No paired returns | Equal only | Distinguishing | Initial false-pass mass | Detectable mass | Share |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 21 | 11 | 6 | 4 | 371/1200 | 73/1200 | 19.68% |
| Matching import | 21 | 12 | 6 | 3 | 371/1200 | 167/3600 | 15.00% |

The [coverage table](results/cap_probes.csv) identifies P11, P19, P27 and P29 in the first row. The import restriction loses P27. All original projects and profiles retain their weight. The two masses use all starts under the posterior arm, averaging both probability orders. The share divides one mass by the other. In an unresolved project every wrong setting differs from the requested one on at least one of the eight withheld calls here. For each decision the probability of a wrong setting is the probability assigned to the other file. The [reconciliation](statements.py) separately sums the corresponding project and profile masses in the [referral analysis](results/review_strata.csv).

Assume one latent setting, both settings possible conditional on the visible evidence, a caller able to supply its exact intended return, and no evidence beyond the proposed return questions and the original display and check. A single differing pair then suffices. If both settings always give the same answers, even an adaptive procedure sees the same answers in both states. Rejecting a wrong selection in one would reject a correct one in the other. This bounds screens required to preserve every correct choice. It does not bound a procedure allowed to reject correct choices, ask directly about the setting or design other inputs. The calibration case in this panel belongs to that last category.

## Who inherits the selected setting?

This post hoc comparison separates the new caller from callers represented by release examples. The former gets the model's chosen setting. Under a shared change, other callers inherit the same setting unless they supply one. Under a local change, only the new caller supplies the chosen argument. All other callers keep their arguments or inherit a fixed baseline, file 0 or file 1. Neither baseline is inferred to be deployed. The [recorded keyword calls](evidence/dispatch.jsonl) reproduce the selected target results under either baseline. Reusing these results supplies no new executions.

The [calculation](results/cap_policy.csv) covers P02, P05, P10, P28 and P29, with 65 linked sites. Each project and profile has equal weight. Choices are raw counts. Target is expected percent mismatch on the eight requested inputs per choice before screening. Shared and Local are the mean percentages of release sites missed per project, keeping explicit arguments. These projected comparisons cannot establish compatibility elsewhere or in a running application.

| Arm | Choices | Target | Shared | Local 0 | Local 1 | True lost | False removed | Random | Before | After |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hidden | 96 | 33.750 | 8.722 | 0.000 | 19.610 | 7.083 | 4.583 | 4.583 | 37.500 | 37.195 |
| Stated | 192 | 34.708 | 9.263 | 0.000 | 19.610 | 8.042 | 5.292 | 5.271 | 39.167 | 39.063 |
| Posterior | 384 | 31.479 | 9.725 | 0.000 | 19.610 | 9.875 | 4.500 | 4.542 | 33.542 | 34.032 |

For a shared change, consider rejecting an initial pass if any mapped release expectation disagrees. True lost and False removed are expected rejections per 100 starts, distinguished by agreement on all eight target inputs or a difference on at least one. Random is the false passes removed by rejecting the same mass independently among initial passes in each project and profile. With initial pass, false-pass and rejection masses $p,f,r$, this is $rf/p$ when $p>0$ and zero otherwise, averaged across blocks. Before and After are percentages false among accepted choices, each a ratio after aggregation.

On P10 the initial check already detects every wrong choice. On P29 both files pass, and a target request can favor quotation even when past statements omit it. The veto can protect historical examples while rejecting choices that meet the new target. In the posterior arm fewer false passes survive per start, yet their share among accepted choices increases. The stated arm shows a small difference in the opposite direction against random rejection. These comparisons offer no estimate for the 25 projects without mapped sites.

## Verification

The first two commands work in the extracted archive and read existing records only.

```sh
python3.11 -ISB paper/xq6eu_tse/cap.py
python3.11 -ISB paper/xq6eu_tse/test_cap.py -q
```

Optional fresh execution requires a full author checkout on macOS and the original isolation mechanism. The collector fetches only the three pinned wheels and three pinned source distributions from PyPI. It checks available resources before each launch and isolates all library imports. A held resource check can delay the run. Keep any partial or failed record separate. The offline verifier requires the full complement before reporting the union. The evidence file must be a new path.

```sh
work=$(mktemp -d)
python3.11 -ISB paper/xq6eu_tse/cap_run.py --measure "$work/cap.jsonl"
python3.11 -ISB paper/xq6eu_tse/cap.py --check "$work/cap.jsonl"
```
