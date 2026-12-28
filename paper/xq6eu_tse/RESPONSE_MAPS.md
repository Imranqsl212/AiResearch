# Same request probabilities, different recorded evidence

**Post hoc falsification check.** The signed contrast, control margins, order effects and voting results were known when the retrospective plan was written (local revision 051ac38d). After inspecting the diagnostic, we included it in this edition as a limitation on one explanation. It does not revise H1, the control threshold, the loader disclosure or the weights.

## A case to inspect before the average

In the main Gemma schedule for P01 (natsort), position 1843 gives rate 1/10 and a recorded order of `["v2","v10"]`. Position 1820 gives 9/10 and `["v10","v2"]`. In both, the displayed probabilities are 1/10 for `reverse=False` and 9/10 for `reverse=True`. A names False and B names True. The low-rate reply chose A and the high-rate reply B. The schedule delivered the high-rate prompt first.

Both files return the same result on the separate singleton check. On `["v2","v11","v1"]` they return `["v1","v2","v11"]` and `["v11","v2","v1"]` respectively. Six of eight withheld calls distinguish them. Conditional expected mismatch is 0.675 for the first choice listed here and 0.075 for the second. Their mean, 0.375, equals hidden risk for that project. The actual latent request remains uncertain. All four direct controls succeeded in that layout.

## What would a fixed rule predict?

Give a deterministic rule the more probable setting. Allow any two outputs, one per setting, including both constants and reversal. Fit a separate rule for every project, profile, assignment, menu order, arm, schedule and, where shown, absolute order of probability rows. This grants the rule perfect access to the mode and allows even an incorrect translation to a letter. It need not reproduce the direct controls.

In each informative layout there are two prompts per mode. The low rate with the opposite observation and the high rate with the matching observation give the same posterior. The prompt reconstruction checks that only the rate and observation lines differ. A split means the two replies select different files. Every rule misses exactly one choice per split. A rule can fit both replies in every agreeing pair simultaneously, so the lower bound is attained. For a split where the files differ on k calls, the same argument gives k differences over the two sets of eight applications. Each layout and each pair can reuse the same program inputs.

| Profile | Arm | Pairs | More likely twice | Opposite twice | Split | Split and both pass | Different calls in those splits |
|---|---|---:|---:|---:|---:|---:|---:|
| OLMo | Stated | 216 | 64 | 84 | 68 | 58 | 301 |
| OLMo | Posterior | 432 | 243 | 123 | 66 | 53 | 274 |
| Rnj adjusted | Stated | 216 | 87 | 90 | 39 | 37 | 185 |
| Rnj adjusted | Posterior | 432 | 163 | 157 | 112 | 88 | 430 |
| Gemma | Stated | 216 | 30 | 23 | 163 | 125 | 652 |
| Gemma | Posterior | 432 | 78 | 25 | 329 | 248 | 1291 |
| Panel | Stated | 648 | 181 | 197 | 270 | 220 | 1138 |
| Panel | Posterior | 1296 | 484 | 305 | 507 | 389 | 1995 |

Among all splits the sharp minimum is 270 of 1,296 choices in the stated arm and 507 of 2,592 in the posterior arm. At the call level the minima are 1,484 of 10,368 and 2,805 of 20,736 **applications** respectively. For the distinct question of comparing two replies, the numerators stay the same and the denominators halve. The last column restricts the count to cases where both files pass. No count here measures distinct production failures.

## Why the sign survives the control check

Within the same assignment and menu, classify a pair by whether the two letter-copy and two named-setting replies were all correct. Those prompts have no probability rows. All four successes constitute a local diagnostic. The registered interpretation rule still uses profile margins and Rnj still fails one of them. The table partitions the full hidden-minus-arm contrast. No conditional subgroup estimate or significance test is used.

| Arm | Controls | Pairs | More likely twice | Opposite twice | Split | Signed calls | Contribution (pp) |
|---|---|---:|---:|---:|---:|---:|---:|
| Stated | All four | 490 | 119 | 132 | 239 | −95 | −0.6597 |
| Stated | Other | 158 | 62 | 65 | 31 | −13 | −0.0903 |
| Posterior | All four | 980 | 356 | 202 | 422 | 819 | +2.8438 |
| Posterior | Other | 316 | 128 | 103 | 85 | 124 | +0.4306 |

For a pair choosing the modal file twice add k, for the opposite twice subtract k, and for a split add zero. A signed unit changes mean pair loss by 0.4/8. Divide the sum by 144 for stated or 288 for posterior to obtain percentage points. These factors include 30 projects, three equally weighted profiles, eight pairs per informative layout grid and two row orders in the posterior arm. The three shared-output projects have no unique mode. Their contribution is zero under every valid rule, and their risk stays in the mean. In particular, the primary numerator is −95 − 13 = −108. Matching more often on direct controls does not make the prompts with calibration evidence equivalent to direct instructions.

## Two predictions using the direct replies

Suppose the mode is recovered correctly. Look up the reply to an instruction to copy its letter, or the reply to a direct request for its named setting. Use the corresponding physical file as the prediction. In a tie use setting zero as the lookup target. Its choice does not affect risk. Count disagreements only for prompts with a unique mode. Risks average over the entire indicated schedule at fixed project and profile weights.

| Scope | Arm | Split pairs | Copy disagreements | Named disagreements | Eligible choices | Actual risk | Copy risk | Named risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Panel | Stated | 270/648 | 688 | 684 | 1296 | 34.92% | 13.86% | 12.50% |
| Six original | Stated | 59/120 | 129 | 121 | 240 | 32.12% | 14.10% | 13.82% |
| Six repeat | Stated | 58/120 | 130 | 120 | 240 | 32.29% | 14.10% | 13.40% |
| Code omitted | Stated | 298/648 | 634 | 626 | 1296 | 34.43% | 12.36% | 14.06% |
| Panel | Posterior | 507/1296 | 1129 | 1147 | 2592 | 30.89% | 13.86% | 12.50% |
| Six original | Posterior | 95/240 | 205 | 207 | 480 | 29.11% | 14.10% | 13.82% |
| Six repeat | Posterior | 96/240 | 204 | 202 | 480 | 28.98% | 14.10% | 13.40% |
| Code omitted | Posterior | 527/1296 | 1083 | 1073 | 2592 | 30.57% | 12.36% | 14.06% |

The two lookup policies are hypothetical. The much lower risks do not estimate what a new prompt would achieve. A split contradicts a deterministic rule that is allowed to use the mode and layout alone. It cannot identify which feature was used, show a specific computational failure or exclude changes in server state. Counts on the same six projects are dependent. No interval or population claim is attached to them.

## Verification

Run from the directory containing this note with CPython 3.11. The optional pair lookup prints JSON to standard output with one-based schedule positions, low rate first. It omits tied-calibration projects.

```sh
python3.11 -ISB response_maps.py
python3.11 -ISB response_maps.py --pairs
python3.11 -ISB test_response_maps.py
```

[The calculator](response_maps.py) checks the [table](results/response_maps.csv) via [raw journal and execution parsing](check_display.py). It verifies all [control margins](results/controls.csv) and [arm risks](results/sort_risks.csv). A [second computation](test_response_maps.py) uses the independent message and archive readers, rebuilds every pair from posterior weights, verifies the exact prompt differences, exhausts the four possible binary mappings per layout and counts errors on ten probability tickets times eight calls. It checks both replies even when a fixed check would have failed. Missing or invalid choices would break this diagnostic. The three complete letter schedules used here contain none.
