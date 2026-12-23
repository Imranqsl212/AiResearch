# Sensitivity to the decision rule, package roster and scoring threshold

## Methods

We linked the choices in the original release task to measured outcomes for the seven executable packages. Each package supplied only its assigned migration direction, both letter assignments and both reliabilities, giving 28 choices per profile. For each choice we averaged mismatch over four inputs and weighted the two requests 9 to 1 in favor of the setting implied by the observed binding and reliability. We compared the models with three rules using the available information. They retained the installed setting, switched it or chose the more likely request. Two other rules also had historical output costs. These minimized calibration loss with equal or updated request weights.

For each paired loss difference we removed one package at a time and exactly enumerated the bootstrap distribution of seven package draws with replacement. Each draw kept all observations from its package together. The 2.5th and 97.5th percentiles describe sensitivity to package composition. We also restricted evaluation to inputs with four normal returns. In the separate probability-display task we varied the direct-control threshold from 70% to 80% and counted blocks with at least three correct answers. These exploratory checks preserve the original 75% screen and four-correct decision rule.

## Matched program outcomes

On the new inputs, expected mismatch ranged from 32.68% to 41.43% across 15 profiles. Always switching yielded 42.86%, always retaining the installed setting 35.71% and choosing the more likely request 27.86%. Respectively 15, five and zero profiles had lower mismatch than those rules. Both rules with additional cost information produced lower loss than any model, at 21.43% with equal weights and 10.00% with updated weights. The 10.00% applies to one direction per package with a visible binding. The separate two-direction experiment used a potentially ambiguous output as evidence.

The number of profiles beating retention fell to one when marshmallow was removed and rose to 14 when either Click or peewee was removed. All 15 central resampling ranges for model loss minus retention loss included zero. Phi-4 had the lowest observed model loss, with a difference of −3.04 percentage points and a range from −12.86 to 5.89. No profile beat the more likely setting on the 25 new inputs with four normal returns, or across all historical inputs. The latter comparison reuses the same model decisions and measures sensitivity to the choice of inputs.

## Block and control thresholds

Requiring 70%, 75% or 80% on each literal control qualified three, two or one profile, respectively. Neither designated 7B profile qualified even at 70%. Allowing one error per four-choice block changed the numerical and posterior counts to 9 and 48 for Instruct and 13 and 93 for Coder out of 240. These partial successes still allow a failure under relabeling or reversed evidence.

## Reproduction

After checking the original S1–S3 archives and reproducing S4, run the following from the directory containing the extracted data. Set SCRIPT to the location of baselines.py before running the command.

~~~sh
python3.11 -B -S "$SCRIPT" paper/caller_study/results/summary.json replay-results/verified.json checks
~~~

The analysis reads two verified summaries. It does not launch a model or collect new measurements. It uses the three original profiles from S1 and the twelve additional profiles from S4 for the binding comparisons. All probability-display results come from S4. Profile IDs follow profiles.csv in S4.

Each package contributes four uniquely labeled decisions. For each decision and input there are ten units of probability weight. Integer counts recover the exact grid from the reported decimal losses, with a check against the original pooled means. A full panel has 7 × 4 × 4 × 10 = 1,120 units of weight. These units serve as a denominator. They are not independent observations. A loss of one denotes an output disagreement. A difference below zero favors the model. The same physical outcome can be used in several policy, prompt and profile comparisons.

For package bootstrap quantiles, each of the seven paired package differences initially has mass 1/7. Repeated convolution counts all 7⁷ = 823,543 ordered draws including the correct multiplicities of equal differences. Divide each sum by 1,120 for a loss difference. Percentiles take the smallest value whose cumulative proportion reaches 0.025 or 0.975. There is no simulation seed or between-profile independence assumption. No probability statement about unseen packages or significance test follows from this distribution.

## Table dictionary

- **package_losses.csv** has one row per input panel, profile and package. The six policy columns give weighted mismatch counts out of 160. The model choices come from the original evidence prompts. The codes keep, switch and follow_mode mean retain the installed setting, use its alternative and choose the more likely request. The codes blind and calibrated minimize the historical cost matrix under equal and updated request weights, respectively, retaining the default on a tie. Both have additional information.
- **paired_baselines.csv** compares each profile against each of the five rules in each panel. The _pct fields are percentages and _pp fields are percentage points. Differences always subtract rule loss from model loss. Packages_lower, packages_tied and packages_higher compare the profile with the rule. The leave_one fields are the extreme six-package differences. The q025 and q975 fields are the exact package bootstrap percentiles. The success fields weight each input with four normal returns equally, with 25 new and 26 historical inputs. This restriction changes the weights of the packages.
- **package_deletions.csv** gives each profile’s difference on the full roster (omitted = none) and after deleting each named package, with the retained amount of probability weight.
- **rule_sensitivity.csv** counts profiles with lower, equal or higher loss relative to each rule. The condition is none for the full roster, a package name for its deletion, or success_only for the restricted panel.
- **block_criterion.csv** summarizes strong evidence in the probability-display task. Required_hits is four for the planned criterion or three for the exploratory criterion. Columns numbers and posterior count successes out of 240 paired blocks. Gained and lost count discordant blocks, net is gained minus lost and delta_pp gives the percentage-point change. Each control count has denominator 240. Minimum_pct is the smaller control accuracy.
- **control_cutoffs.csv** varies the cutoff for both literal target counts. The positive count requires passing the screen and improving the strict block count. Support requires both designated profiles to meet those conditions. Only the 75% row is the original decision rule.
