# Can an argument from a release test expose a false pass?

## Retrospective plan before the new joins

28 December 2026 UTC. The original [outcomes](../paper/xq6eu_tse/results/summary.json), the [release inventory](../paper/xq6eu_tse/CAP.md), [source assertions](XQ6EU_RELEASE_CALLS.md), [referral study](../paper/xq6eu_tse/REVIEW_BUDGET.md) and the fact that calibration distinguishes every pair unresolved by the separate check are already known. This is a post hoc question chosen with that knowledge. It adds no measurement or human judgement and cannot amend XQ6EU.

An engineer may have two candidate files and some arguments from existing tests but no specification of the desired default. If the files produce different results on one such argument, **one reliable answer** about the desired result would let the engineer check the selection. If the results coincide, even a reliable answer on that argument cannot distinguish the files. Count the best possible detection under this two-option contract. There are no data on whether anyone could supply that answer. A recorded test argument, by itself, supplies no answer.

### Fixed inputs and comparisons

1. Start from all 30 projects and the two existing [source](../paper/xq6eu_tse/UPSTREAM_PLAN.md) and [completion](../paper/xq6eu_tse/CAP_PLAN.md) receipts. Verify source identity, the original exclusion of all ten in-panel arguments per project under ordered JSON hashing, the complete distinct-argument census, the order reversal and agreement with both explicit references. Keep exceptions separate. Candidate differences for this exercise must be between two typed returns. No downloads, recomputation of program outputs, models, new examples or real task search.
2. Use all pairs with two returns, then the subset with at least one import-supported occurrence under the frozen extraction rules. These are projections into the study clients. Retain projects with no usable argument. Keep the initial check. Do not use the expected values of source tests, calibration truth, withheld outcomes or selected files to choose a probe.
3. Compare no additional evidence, the first usable argument by digest, one uniformly sampled usable argument (exact expectation), and the first differing pair in digest order. The last policy may compare many candidate outputs to find one question. Compare also a random order of inspection without replacement, stopping at the first difference or exhaustion. Give the work in paired argument comparisons before asking, distinct from the number of required answers. Report the chance of finding at least one difference after at most 1, 2, 4, 8 or all such comparisons. Restrict the search to one per project, reusable across all decisions. Include a direct request for the **desired** calibration result and the desired setting itself as upper benchmarks. The former requires a fresh reliable answer even though a noisy observation already exists.
4. Average over the original true requests, rates, layouts and choices within each arm, the three implemented main profiles including adjusted Rnj, and all projects equally. Preserve the initial check. If it resolves the two files no new question is needed. On an unresolved pass, compare the selected result with the result under the true setting only when an informative probe is available. Under perfect answers measure removed false passes (at least one of eight differs), removed single-call mismatch (uniform over eight), residual mass per start and risk among those still accepted. Report how many projects contribute to a rescue, how many have no such opportunity and why. Do not presume any extra failure is a repaired decision. Show what the proposed extra check could reject even when none of the eight differ.
5. Vary a hypothetical probability of giving the opposite of the desired answer from zero through 1/10, 1/4, 1/2 and one. Apply it on informative referrals only, independently of the actual candidate selection. Count newly rejected right settings and incorrectly accepted wrong settings. Derive the answer reliability at which following the answer instead of the selection breaks even in single-call loss on those referrals. Keep this substitution calculation separate from screening. Compare to a deterministic more probable choice available from the stated rate with a known mapping or directly from the posterior. Report undefined ratios explicitly. Do not infer human performance.

Use exact rational arithmetic, compare finite sampling with direct subset enumeration on small examples, and independently reconstruct the initial project masses and the informative pool. Do not infer a population rate or a treatment effect from these comparisons. No assumption of independent replies. Keep losses per start and conditional risks distinct.

## Result and a limit on what further search can do

**Only four of the 21 unresolved checks have a distinguishing release example under this projection.** Counting all 30 projects, the initial check separates nine pairs. Among the other 21, eleven supply no usable pair of returns, six supply pairs but never distinguish the candidates, and four allow an informative question. The more restrictive import screen also loses P27. The 195 argument receipts consist of 46 differing returns, 141 equal returns and eight equal exception classes. The supplied literal includes only the projected argument. A pair of return commitments reveals whether the question would separate the files, without revealing the correct setting.

The local plan was committed as `63175e1d` after seeing earlier results. There is no independent sample. The search used neither estimated selection errors nor the expected output of the source test. To illustrate the computation, on P11 all ten return pairs distinguish the two choices. On P17 both files return the same value for all 78 arguments. Trying more of those arguments cannot help.

| Project with an informative question | Distinct returns / usable | First distinguishing rank | Wrong pass in posterior arm | Fraction of eight that differ |
|---|---:|---:|---:|---:|
| P11 polyline | 10 / 10 | 1 | 19/40 | 3/4 |
| P19 dictdiffer | 1 / 2 | 2 | 7/15 | 1/2 |
| P27 iso8601 | 1 / 2 | 2 | 13/30 | 5/8 |
| P29 sqlglot | 22 / 28 | 1 | 9/20 | 3/4 |

### Why the ceiling is sharp

Fix an original pass, its visible evidence, the selected file and a project whose two files pass the initial check. The possible settings have positive probability under the experimental distribution. **Assume the setting does not independently leak through the selection.** Limit further evidence to asking which of the two returns the caller wants on arguments in the specified pool. Require each answer to come from the *same* true setting. The screen may adapt its questions to earlier answers but must not reject a correct file in any compatible state.

If every available pair agrees, both states yield the same answers. By induction, the next question and answer are also the same when coupled on the same internal randomness. Rejecting a wrong file in one state would reject a right file in the other. With a distinguishing pair, one truthful answer identifies the setting. Thus, once the pool has been searched, no additional question in this class can extend the coverage of the first distinguishing example. This argument does not require the fixed tests to represent actual usage.

Let $w_j$ be the initial joint mass of passing and selecting the wrong setting in project $j$, $d_j$ the fraction of its eight withheld calls that differ, and $f_j$ the probability of finding an informative example. With a perfect answer the removed false-pass mass is the equal-project mean of $f_j w_j [d_j>0]$ and removed single-call mass is the mean of $f_j w_j d_j$. No project drops from the means. A wrong setting with no difference on the eight would count only as an extra rejection. None occurred here. There is no assertion about a true user bug.

In the posterior arm, the initial false-pass mass is 371/1,200. The four rows remove at most 73/1,200, or **73/371 = 19.68% of initial false passes**. Single-call mismatch on a pass is 383/1,920 per start. The maximum reduction of 23/576 removes 20.02% of that mass. Restricting to import-supported calls reduces the two shares to 15.00% and 15.49%. A direct question about the setting or a *fresh trusted* answer on the panel's calibration case would detect every wrong pass. Calibration happens to separate every unresolved pair here. Neither question is in the release-only class.

### Amount of evidence and number of questions

For a pool of $n$ returns with $d$ differences, the probability of no discovery after $k\le n$ distinct draws in uniformly random order is $\binom{n-d}{k}/\binom n k$. The expected work through budget $k$, stopping at discovery, is the sum of those probabilities for draws zero through $k-1$. A budget above the pool size uses all pairs. Only unresolved projects enter search. A search that finds a distinguishing example prepares one question reusable across selections. The desired answer to it can change **per request**.

| Posterior arm, unrestricted | Comparisons across 30 | Questions per 100 starts | False passes removed (%) | Misses removed (%) | Mismatch among accepted (%) |
|---|---:|---:|---:|---:|---:|
| None | 0.00 | 0.00 | 0.00 | 0.00 | 23.23 |
| First digest | 10.00 | 6.67 | 9.97 | 11.59 | 21.30 |
| Uniform, one | 10.00 | 9.29 | 13.79 | 14.60 | 20.87 |
| Random order, two | 14.21 | 13.20 | 19.48 | 19.79 | 20.03 |
| Random order, four | 18.26 | 13.33 | 19.67 | 20.01 | 19.99 |
| Random order, eight | 22.26 | 13.33 | 19.68 | 20.02 | 19.99 |
| Random order, no limit | 92.26 | 13.33 | 19.68 | 20.02 | 19.99 |
| Digest order, no limit | 93.00 | 13.33 | 19.68 | 20.02 | 19.99 |
| Desired calibration return | 0.00 | 70.00 | 100.00 | 100.00 | 0.00 |

Comparisons are inspections of *existing return pairs* after identifying which inputs produced two returns. Their counts do not include extraction, calling the code, certifying stability or the cost of finding a knowledgeable caller. The last row uses a different information source. A question requiring an answer about a preselected calibration case takes no search in the release pool. The opportunity for a short search is specific to the highly concentrated patterns in the four rows above. On P29 only six of the 28 pairs agree, so seven distinct draws always find a difference. The reported percentages use exact probabilities before rounding.

### Sensitivity to the initial choices

| Selections | Initial false passes per 100 | Initial accepted misses per 100 | False passes removed (%) | Misses removed (%) | Accuracy at break-even for substitution (%) |
|---|---:|---:|---:|---:|---:|
| Hidden | 35.00 | 22.50 | 19.05 | 19.44 | 50.00 |
| Stated | 35.67 | 23.06 | 19.63 | 20.00 | 47.30 |
| Posterior | 30.92 | 19.95 | 19.68 | 20.02 | 54.37 |
| More probable setting | 7.00 | 4.50 | 19.05 | 19.44 | 90.00 |

These comparisons use all usable return pairs and perfect answers to screen. The first two columns are **joint masses per 100 starts**, including all initial failures in the denominator. The next two divide by the corresponding initial mass. The last asks a different question. If the answer replaces the selection whenever a question is available, how often must the answer be right to match the original loss? Assume the same independent answer error probability $e$ throughout. With $u_j$ indicating an unresolved check, the change in single-call loss per start is the mean of $f_j d_j(e u_j-w_j)$. The break-even reliability is one minus the ratio of the means of $f_j d_j w_j$ and $f_j d_j u_j$, undefined for a zero denominator. This is the threshold for always following the answer on these starts. It is not a recommendation to do so. A rule already choosing the more probable setting requires over 90% accuracy to improve by that substitution.

| Hypothetical error (%) | Right choice rejected per 100 | Wrong choice rejected per 100 | Accepted per 100 | Wrong passes left per 100 | Mismatch among accepted (%) | Misses per 100 under substitution |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0.00 | 6.08 | 79.81 | 24.83 | 19.99 | 15.95 |
| 10 | 0.73 | 5.48 | 79.69 | 25.44 | 20.52 | 16.83 |
| 25 | 1.81 | 4.56 | 79.51 | 26.35 | 21.32 | 18.14 |
| 50 | 3.63 | 3.04 | 79.22 | 27.88 | 22.66 | 20.33 |
| 100 | 7.25 | 0.00 | 78.64 | 30.92 | 25.37 | 24.70 |

For this last table the posterior choices are fixed. Screening rejects when the answer conflicts with the file. Its wrong and right rejection masses in a project are $(1-e) f_j w_j$ and $e f_j (u_j-w_j)$, respectively. At 50% error, the question carries no information about truth. The risk among those accepted can still fall because only the four projects with informative examples receive the extra screen. That change is selection. Substitution, in contrast, would increase joint single-call loss above its 19.95 per 100 baseline.

### Offline checks

The [main calculation](xq6eu_probes.py) checks both sealed release receipts. The [second calculation](test_xq6eu_probes.py) reads the two published argument tables and an independent S8 decoder, then enumerates all 320 equally weighted elementary cases per project, profile and arm. Hidden and stated choices are reused across unshown factors. Those cases do not increase sample size. The tests also enumerate all inspection orders through six arguments and the four answer and selection outcomes. The two implementations share historical evidence. Both the analysis and its tests were prepared with AI assistance.

~~~sh
python3.11 -ISB reproduction/xq6eu_probes.py --projects
python3.11 -ISB reproduction/xq6eu_probes.py --arm all
python3.11 -ISB reproduction/xq6eu_probes.py --scope import --profile rnj --error 1/10
python3.11 -ISB reproduction/test_xq6eu_probes.py -q
~~~
