# When is a second answer useful for referral?

**Retrospective screen of the posterior arm.** We matched how often a decision is set aside, after the original check, within each project and profile. Referring selections that contradicted the displayed probabilities first left **17.96%** expected mismatch on an accepted call. Referring selections that changed file under reversal of the probability rows left **22.76%**. The [plan](REVIEW_BUDGET_PLAN.md) records what we already knew. No one reviewed or repaired a choice for this analysis.

## The decision and the denominator

A tool may be allowed to decline automatic acceptance without being allowed to substitute a file. We compare referrals after the same existing check, retaining all projects and the three implemented profiles. A failing choice never enters automatic acceptance. Among passes, rank each first response by either its disagreement with the paired response or the probability of the selected option in the original prompt, lowest probability first. Randomize within ties. Treat either recorded order as the first with equal weight. A third rule draws uniformly among passes. These rules neither query a held-out label nor consult execution differences to rank choices.

The matched volume is the mass of passes on which the two orders selected different files. Its retrospective computation uses both replies even for the one-answer comparator. To set the budget without that information, choose a fixed fraction of passes in advance. Unconstrained referral is uninformative because referring every case would leave no accepted cases to assess.

| Referral rule | Referred per start | Accepted per start | Accepted and at least one miss | Accepted and miss on one call | Miss on one call given acceptance |
|---|---:|---:|---:|---:|---:|
| Check alone | 0.000% | 85.89% | 30.92% | 19.95% | 23.23% |
| Order disagreement | 16.875% | 69.01% | 24.28% | 15.71% | 22.76% |
| Uniform at matched volume | 16.875% | 69.01% | 25.12% | 16.24% | 23.54% |
| Probability at matched volume | 16.875% | 69.01% | 19.09% | 12.39% | 17.96% |

We first average joint masses with equal project and profile weights. We then divide by accepted mass. Each of the last three rows accepts exactly 4969/7200 of starting mass. Their residual risks refer to potentially different choices. Uniform referral can change pooled conditional risk when some strata refer more than others. Matching prevents this composition difference **between the three matched rules**. The ordinary check row has different coverage.

The paired rule consults another recorded reply on 773/900 of starting mass. It refers 13/360 of starting mass even in strata where the check resolves the request. Each matched policy spends that same volume in those strata. The difference of joint mismatch masses between paired and probability rules is 191/5760. The corresponding conditional difference is 4.80 percentage points after rounding the exact difference. This is a cost comparison in decisions. Neither the time required for review nor the quality of the eventual action was measured.

## A check by hand

Use the [16 OLMo pairs in P01](results/sort_links.csv), restricting the mode to main. Nine always choose the more likely setting, three always choose the less likely setting, and four switch. Both files pass. Their outcomes differ on six of eight withheld inputs. A rule that sets aside the four switching pairs withholds one quarter of the decision mass. It removes an expected 1/8 of wrong-file mass, because averaging the two original orders puts equal weight on the two files in every switch. A priority rule can instead flag one quarter of all choices among the 5/16 that choose the less likely setting. It removes 0.9/4 of wrong-file mass. The difference, multiplied by 6/8, is 0.075 per starting call in that stratum. The [stratum ledger](results/review_strata.csv) gives 27/160 and 3/32 as the two residual joint risks.

## Which part is mechanical?

For a fixed project, the same fraction d of the eight calls changes when going from either file to the other. After a separating test passes the accepted loss is zero. When both pass, the selected file has expected loss d(1−p) given the displayed probability p of its setting. The answer carries no extra information about the simulated request conditional on the prompt. Among two choices with different p, referring the one with smaller p at fixed volume can only reduce or preserve loss. Ties may be split uniformly. This is an application of selection by conditional risk, as in [Franc, Prusa and Voracek, Sec. 2.3](https://jmlr.org/papers/v24/21-0048.html).

For a distinguishing observation and an unresolved check let s be the proportion of pairs switching and u the proportion stable on the less probable option. The paired policy removes s/2 of wrong-file mass. The probability rule has u+s/2 of lower-probability choices available. Its advantage per starting call at the same referral volume s is exactly

    d × (0.1s + 0.8 min(s, u + s/2) − s/2) = 0.8 d min(u, s/2).

The improvement vanishes if either pattern is absent, or if the files agree on all eight inputs. It also vanishes with equal probabilities. This explains why the sign does not test a hypothesis about model reasoning. The measured sizes of these intersections determine the magnitude. A stable lower-probability choice can still be correct for a particular request.

| Profile | Disagreement | Uniform | Probability | Projects lower | Same | Higher |
|---|---:|---:|---:|---:|---:|---:|
| OLMo | 18.96% | 20.89% | 12.81% | 21 | 9 | 0 |
| Rnj adjusted | 26.19% | 26.10% | 19.93% | 21 | 9 | 0 |
| Gemma | 23.03% | 23.57% | 20.62% | 16 | 14 | 0 |
| All profiles | 22.76% | 23.54% | 17.96% | 21 | 9 | 0 |

Columns two through four are mismatches given acceptance at matched volume. Project counts compare **joint** mismatch for probability priority against disagreement. Counting joint mass keeps a project in the analysis even if none of its choices is accepted. Profile-specific volumes can differ. A profile comparison is not the comparison of rules.

## Budgets fixed without observing disagreement

| Share of passes referred in each stratum | Accepted per start | Disagreement first | Uniform | Probability first |
|---|---:|---:|---:|---:|
| 0 | 85.89% | 23.23% | 23.23% | 23.23% |
| 1/8 | 75.15% | 22.83% | 23.23% | 19.81% |
| 1/4 | 64.42% | 22.51% | 23.23% | 15.25% |
| 1/2 | 42.94% | 22.39% | 23.23% | 5.85% |
| 1 | 0.00% | Undefined | Undefined | Undefined |

For a budget below the size of the priority group, flag a uniform fraction of that group. Above it, also flag a uniform fraction of the remainder. The last three columns again condition on automatic acceptance. The population fractions define a randomized allocation in expectation, not a guarantee of an integer workload on a new batch.

Two alternatives in the [full table](results/review_budget.csv) ask different questions. The threshold rule refers every passing choice below one half. That uses a different volume. The substitution rule simply supplies the more probable file, choosing file zero in ties, before applying the check. It needs no model. If this action is permitted, a further model query is unnecessary for selecting the Bayes action under the specified loss.

## Boundaries and replay

The historical check uses a true explicit reference for the request. Real test suites may lack this property. A field system would need a credible request distribution and a comparable unit of loss. A different cost for each direction, a global budget that shifts cases between projects, uncalibrated probabilities, and unequal initial order probabilities all require new calculations. Extra inference is a hypothetical lookup. A paired reply is not a fresh deployment. Adjusted Rnj remains one third of the analysis. Repetition, prompt effects and model internals cannot be disentangled here.

The [earlier rotating check](results/triage.csv) sets aside one of eight inputs and scores the other seven. No case is reserved in this analysis. Uniformly rotating the omitted case preserves the expected fraction of misses but drops the only discrepancy in one eighth of rotations whenever exactly one input distinguishes the files. Keep the any-of-seven and any-of-eight events distinct.

Run the following at the repository root. The first script reads the archived prompts, decisions and paired executions, then checks the previous rotations. The second imports the separate S8 reader, enumerates 320 equally weighted paths for each project and profile, infers priority by counting latent states, and computes thresholds by the number of observations ahead and tied. The two implementations share the original measurements and assumptions. No independent replication is implied.

~~~sh
python3.11 -ISB paper/xq6eu_tse/review_budget.py
python3.11 -ISB paper/xq6eu_tse/check_budget.py
python3.11 -ISB paper/xq6eu_tse/test_review_budget.py -q
~~~
