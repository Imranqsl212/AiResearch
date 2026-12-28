# Which release expectations can a default change reach?

## Local analysis plan

**Exploratory, outside XQ6EU and the reviewer packet.** Written 27 December 2026 UTC after the primary results, the [literal screen](../paper/xq6eu_tse/ASSERTIONS.md) and the [cap extension](../paper/xq6eu_tse/CAP.md). We know their matches and the P10 paired example. This plan precedes computing the joint decision-by-site tables. It carries no claim to prior registration, blindness or human assessment. No new calls, source retrieval or test execution.

An observed match between an expected literal and a selected **default** answers a different question from preserving the arguments of a source call. A caller that passes the option explicitly can override either client's default. What would change in the comparison if we respected that choice?

1. Retain the entire 30-project screen flow. Join the 65 recorded sites to the two existing typed return commitments on 62 project-input pairs. Check both run orders and explicit references from retained evidence. Preserve the two overlaps with the registered input list. Show projects with no matched site as uncovered. No imputation. Compare exact tagged returns to the typed literal commitments, regardless of any more permissive Python equality.
2. Compare two readings. **Preserve** uses the selected file when the original call omits the setting. For an explicit setting use its existing reference result under either choice. Assume ordinary keyword dispatch to these wrappers. **Force** evaluates the selected default on every input, even where that would discard an explicit instruction. This latter reading mirrors matching each file's unaided output against a literal. It need not describe a default-only edit. Do not pool the two readings.
3. Record both constant policies by project and the minimum possible site misses if allowed to choose a default by project or by input with full site knowledge. The latter choice cannot depend on the expected value or the original call mode once the input is fixed. Show the irreducible collisions. These are retrospective lower bounds. Make no recommendation from the sign or apparent fit to known tests.
4. Use each archived physical choice in each project's hidden, stated and posterior arm. Compute the fraction of site misses within each project and arm with equal profile weights. For the hidden to stated and stated to posterior contrasts match identical layouts and observations, expanding over the two rates or both probability orders as required. Retain shared calibrations. Count separately removed and introduced misses, changed files and unchanged matches. First take equal site weights within project and equal weights over covered projects. Also show pooled site weights, missing coverage and results excluding overlaps with the original ten inputs. Compare these same fixed choices to the simulated request contrast on the same projects. Do not carry an accuracy interpretation across targets.
5. Validate with a separate construction using the published site joins and the ledger. Check complementary probabilities, exact signed accounting, both weightings, repeated applications and explicit-call invariance. No p-values, uncertainty interval, new profile, alternative version of H1 or statements about actual library failures. These are counterfactual matches to static observations. We did not run upstream tests or observe adoption of a selected file.

## Findings from the retained calls

**The two objectives can disagree on the very same decision.** In sqlglot 26.33.0, showing the probabilities in addition to the rate reduced expected mismatch with the simulated request by **7.50 percentage points**. It increased misses against the release's recorded expectations by **1.91 points**. Only the second number uses release expectations. It does not estimate the risk of breaking a real caller.

Take OLMo positions 1317 and 1355. The calibration result is the one printed without identifier quotes. The runner had a one-in-ten chance of using the requested setting, so the option with quotes is more likely to have been requested. The response switched from A to B, enabling `identify`. Both clients return `SELECT 1` on the original check. On six of eight withheld calls they differ. One file returns `SELECT x FROM t` where the other returns `SELECT "x" FROM "t"`. Under the simulation the expected mismatch falls from 67.5% to 7.5%. On a different set of inputs, the 12 linked string expectations, the number of misses instead rises from zero to eleven. The static screen requires `transpile(...)[0]`. These comparisons concern strings, with no evidence about equivalence of query results in a database.

### Check the calls before interpreting agreement

We separated two readings of the same 65 [initial](../paper/xq6eu_tse/results/assertion_sites.csv) and [completed](../paper/xq6eu_tse/results/cap_sites.csv) site joins. The latter file resolves 14 unknowns. It adds no sites. Each entry below gives the number of missed typed expectations when choosing file 0 or file 1 throughout. An explicit call uses the recorded reference at that option, assuming keyword forwarding. We did not execute new overrides on these inputs.

| Project | Omitted | Explicit | Preserve 0 / 1 | Force 0 / 1 |
|---|---:|---:|---:|---:|
| P02 humanfriendly | 3 | 0 | 0 / 0 | 0 / 0 |
| P05 json5 | 1 | 1 | 0 / 0 | 1 / 0 |
| P10 w3lib | 44 | 3 | 0 / 3 | 3 / 3 |
| P28 url-normalize | 1 | 0 | 0 / 0 | 0 / 0 |
| P29 sqlglot | 12 | 0 | 0 / 11 | 0 / 11 |
| All covered | 61 | 4 | 0 / 14 | 4 / 14 |

Holding file 0 fixed while preserving all explicit arguments matches every literal in this screen. This statement does not establish the release's default setting by introspection or identify the preferred file for a new request. All 14 discriminating sites favor file 0 under this reading. Eleven come from just one test module in P29, at lines 25 through 45. The other three are in P10. The remaining 25 projects have **no matched site**, not zero error.

Forcing the selected default can erase a setting that the caller supplied. All four explicit calls specify option 1. In P10 three URLs carry opposing expectations for the same input. Thus a policy that ignores the supplied option must miss at least three sites even if it knows every expected answer and can choose separately for each input. File 1 in P05 and file 0 elsewhere attain this lower bound. The three collisions disappear when preserving the explicit argument. The [earlier 27 changes in 72 comparisons](../paper/xq6eu_tse/CAP.md#the-third-pair-of-expectations) describe which literal a default agrees with. They do not mean an explicit caller would change behavior on replacing the default.

### Match each pair only once

The following comparison of directions was added after viewing the site summaries. It is exploratory. For P29 the 48 stated decisions each appear with two probability orders, giving 96 matched comparisons against 96 distinct posterior decisions. Files changed in 28. The other 68 have identical outcomes on both targets.

| Among the 28 file switches | More release matches | Fewer release matches |
|---|---:|---:|
| Simulated mismatch falls | 9 | 11 |
| Simulated mismatch rises | 4 | 4 |

A switch to the more probable request lowers simulated risk by (0.9 − 0.1) × 6/8 = 0.6. The 20 gains and eight losses give (20 − 8) × 0.6 / 96 = 0.075. Thirteen switches instead gain eleven release matches and fifteen lose eleven. Dividing (13 − 15) × 11 by 96 × 12 gives −11/576. The 143 gains and 165 losses in these **reused site comparisons** do not represent 308 independent observations.

The signs follow from the evaluation targets. If files miss fractions a and b of a project's sites and q is the fraction choosing file 1, expected site loss is a + (b − a)q. On P29, q increases from 23/48 to 48/96. The simulated score also depends on which file the displayed evidence favors. More selections of the likely request can therefore coincide with fewer literal matches. A fixed test set favoring one setting cannot independently measure the ability to follow a changing request.

### Scope and sensitivity

H means hidden rate, S stated rate and P rate with the posterior probabilities. The table gives **left minus right** percentages in points, averaged over the same five projects and the three equally weighted profiles. Site pooling weights project means by their site counts. The request column uses those same project weights on each project's original eight withheld inputs. None of these rows replaces the 30-project primary estimate.

| Weights | Pair | Preserve | Force | Simulated request |
|---|---|---:|---:|---:|
| Equal project | H−S | −0.542 | +0.868 | −0.958 |
| Equal project | S−P | −0.462 | +0.243 | +3.229 |
| Pooled sites | H−S | −0.929 | −0.160 | −0.740 |
| Pooled sites | S−P | −0.641 | −0.256 | +1.630 |

The positive H−S result under forcing and equal project weights depends on P05. A single explicit site there supplies half the project weight. Retaining the keyword removes the difference entirely on that project. P10 alone supplies 47/65 pooled sites. Removing the two input overlaps in P02 leaves 63 sites on 60 inputs and leaves **every equal-project estimate unchanged**. The pooled results under preservation become −0.959 and −0.661 points. Equal-project preservation S−P is −0.812 points for OLMo, +0.080 for adapted Rnj and −0.653 for Gemma. There is no consistent profile-level penalty.

The [selection rules](../paper/xq6eu_tse/ASSERTION_PLAN.md) identify a very small convenience sample of static assertions. They cannot recover maintainers' intentions for a new client. The historical tests might be skipped, stale, dynamically bound elsewhere or insensitive to distinctions in our type comparison. Many sites may reflect a single coding convention. This retrospective join used existing decisions and left H1 and its panel intact. Earlier exposure to these tests remains unknown.

## Recompute

From the repository root with CPython 3.11. Nothing is extracted. The data sources are the pinned S8, assertion, upstream and cap receipts already present. The last command uses a separate join of the released ledger and CSV sites. It checks all paired identifiers, both weightings and each profile. After this analysis the draft added the P29 illustration. The review packet contains a [separate calculation](../paper/xq6eu_tse/cap.py) of the [preserved-keyword comparison](../paper/xq6eu_tse/results/cap_targets.csv) for all five projects. The tests compare both routes. The counterfactual that discards keywords remains outside the article.

~~~sh
python3.11 -ISB reproduction/xq6eu_release_calls.py
python3.11 -ISB reproduction/xq6eu_release_calls.py --json
python3.11 -ISB reproduction/xq6eu_release_calls.py --pairs
python3.11 -ISB reproduction/test_xq6eu_release_calls.py -q
~~~

In the JSON, contrast keys are the left arm. The two values identify H−S and S−P respectively. Fractions are in units of one. The CSV emits 576 paired comparisons and labels the direction for simulated mismatch first, site mismatch second. A gain means a decrease in mismatch. The CSV and JSON go to standard output only.

## Additional question about changing a shared default

**Local post hoc plan, 28 December 2026 UTC.** The preceding site comparison, the [dispatch receipts](../paper/xq6eu_tse/DISPATCH.md), the [question study](XQ6EU_PROBES.md) and both targets are already known. This follow-up compares ways to apply one archived choice. It has no independent sample and changes no XQ6EU endpoint.

Assume a distinct target caller and legacy callers. Give the target the selected setting. Keep legacy calls and their arguments fixed. Compare changing a shared default against keeping file 0 and explicitly supplying option 1 to the target only when selected. Also reverse the assumed starting default. Check the target check and eight outcomes using the linked, previously recorded keyword overrides in **all** projects. Compare with **all** 65 existing literal projections in the five covered projects, retaining explicit settings. Give no compatibility score to other projects. These projections are separate invocations. Do not infer the deployed default, the contents of other call sites, unrecorded execution, or whether a real caller can be changed.

For each covered project, report whether the two files can simultaneously reproduce every mapped legacy result and the desired outcomes on the eight target inputs under a single shared default, once for each true setting. Compare with the local alternative. Also consider an additional gate after the target check that rejects the selection on **any** legacy mismatch, without replacement. Count distinct selections and distinguish rejected true and false passes, acceptance and outstanding loss per start. Compare with random rejection of the same mass in every project and profile, conditional on passing. Give the rejection cost per prevented false pass, undefined for zero gain. Separately report the share of projected sites that would disagree.

Retain all three arms and profiles with equal project and profile weights. Compare the more probable setting as an analytic reference with a fixed choice of 0 for a tie. Use the original expected distribution of true settings within each display. Recompute the policy table by enumeration from a separate reader. Trace individual choices and keep all examples, including adverse results. No fresh project code, models or people are involved.

### Apply the selection at the caller or at the shared default?

**In the recorded clients the new caller could get the same result under either policy. The projected effects on other callers differed.** For instance, OLMo sequence 1355 selects file 1 for sqlglot. Its separate check passes, and its expected mismatch on the eight target calls is 7.5%. All eleven distinguishing SQL expectations favor file 0. If file 0 is shared, giving the new caller `identify=True` preserves all 12 existing expectations instead of disagreeing with eleven. It leaves the 7.5% risk exactly where it was. For w3lib sequence 1558, the corresponding option is `keep_fragments=True`. Inspect lines 115 and 31 of the [dispatch receipt](../paper/xq6eu_tse/evidence/dispatch.jsonl), respectively.

The [calculation](xq6eu_scope.py) checks every one of the 4,788 choices, covering 43,092 target results. From a hypothetical file 0 baseline, 2,239 selections use a recorded keyword override. From file 1, 2,549 use one. For each baseline, all checks and all eight results per choice agree exactly with using the selected file directly. This joins the same previously measured keyword calls to multiple selections. It supplies no new independent executions.

| Covered project | Sites | Misses with default 0 | Misses with default 1 | Either request feasible with a shared default? |
|---|---:|---:|---:|---|
| P02 | 3 | 0 | 0 | Yes |
| P05 | 2 | 0 | 0 | Yes |
| P10 | 47 | 0 | 3 | Only request 0 |
| P28 | 1 | 0 | 0 | Yes |
| P29 | 12 | 0 | 11 | Only request 0 |

For P10 and P29, request 1 is incompatible with retaining every mapped legacy result under one default. Both projects have at least one target input distinguishing the options. A caller-local setting makes either request feasible **if the legacy default is 0**. With a legacy default of 1, local scoping leaves the baseline discrepancies in place. The earlier projection does not establish which default a particular deployment uses. No compatibility estimate is available for the remaining 25 projects.

### Using agreement as a reason to reject

Apply the target check, then veto any selection incompatible with one or more legacy literals under a shared default. A **true pass** here passes the check and agrees with the desired setting on all eight withheld calls. A **false pass** differs on at least one. All columns are expected numbers per 100 starts except the first numeric column, which is mean percent of legacy sites missed *before* screening. Give each of the five covered projects and each profile equal weight. The last column gives withheld-call loss times acceptance, so rejecting everything would give zero. The more probable rule uses file 0 on ties.

| Decision | Sites missed (%) | Initial passes | False passes | True vetoed | False vetoed | Random false vetoed | Accepted | Surviving false | Surviving loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hidden | 8.7219 | 80.0000 | 30.0000 | 7.0833 | 4.5833 | 4.5833 | 68.3333 | 25.4167 | 17.8125 |
| Stated | 9.2634 | 80.0000 | 31.3333 | 8.0417 | 5.2917 | 5.2708 | 66.6667 | 26.0417 | 18.2396 |
| Posterior | 9.7252 | 80.0000 | 26.8333 | 9.8750 | 4.5000 | 4.5417 | 65.6250 | 22.3333 | 15.6042 |
| More probable | 9.1667 | 80.0000 | 6.0000 | 9.0000 | 1.0000 | 1.0000 | 70.0000 | 5.0000 | 3.5000 |

The 96 hidden, 192 stated and 384 posterior decisions are repeated applications to the same five projects. In the posterior arm, setting the option locally with baseline 0 changes projected site mismatch from 9.7252% to zero. Baseline 1 gives 19.6099%. In all three cases the same decisions incur 31.4792% target loss before screening. A local setting preserves mistakes along with correct choices.

With the shared-default veto, each false pass removed in the posterior arm costs 79/36 true passes, about 2.19. The share of false passes **among accepted selections** rises from 33.54% to 34.03% even though fewer pass in total. The reason is visible by project. P10's first check already rules out every wrong choice. Of 48 posterior decisions, 21 choose file 1. The extra veto removes their passing half in expectation. On P29, both candidates pass the first check. Of 96 decisions, 48 choose file 1. The expected false-pass share among kept choices is 45%, the same as before the veto on that project.

For a project and profile with initial pass mass $p$, false-pass mass $f$ and veto mass $r$, independent random rejection at the same volume removes $rf/p$ false passes, zero when $p=0$. Compute this *within* each block before averaging. An extra check after inspecting the results found that the posterior veto removes exactly as many as random in 13 of 15 blocks and slightly fewer in two. The differences are $-7/1280$ on P29 with OLMo and $-1/1280$ there with Gemma. No nonnegative reweighting of these blocks makes the veto detect more posterior false passes than this comparator. This algebra does not establish equivalence. The stated arm has the opposite small average difference.

These two criteria protect different callers. Requiring exact legacy agreement is appropriate if it is a binding compatibility constraint, even when doing so blocks a valid new request. None of these site comparisons executes an upstream test suite. All 65 are projections onto stored client outcomes, including four explicit choices and two P02 overlaps with the target set. Neither actual deployment constraints nor the effort of making an explicit call are measured.

~~~sh
python3.11 -ISB reproduction/xq6eu_scope.py
python3.11 -ISB reproduction/xq6eu_scope.py --json
python3.11 -ISB reproduction/xq6eu_scope.py --trace
python3.11 -ISB reproduction/test_xq6eu_scope.py -q
~~~

The CSV has one row per selection. Empty miss cells mean no legacy sites. The [second reader](test_xq6eu_scope.py) takes literal digests from the two site tables, decodes S8 and enumerates 320 weighted elementary outcomes per project and profile for each rule. It also checks every dispatch line link. Both implementations were AI-assisted.
