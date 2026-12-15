# Two true counts, one request probability

15 December 2026 UTC. Conditional exploratory follow-up after reading [800 probability reports](../forecast/results.json). This local commitment reuses familiar projects, profiles and histories. The earlier study and its endpoints are unchanged. No human review, independent registration, paid service or new project sample is involved.

## Why repeat the question?

With the active tally shown, Granite returned its digit on 198 of 200 forecasts of mode A. The forecast agreed with the true posterior on all 100 A-produced displays but only one of 80 B-produced displays away from ties. At four agreements and a display from B, the report for A should be six. Two explanations remain. It can be difficult to infer which code produced a return. Or the number on the page can dominate the question even when no such inference is needed. Both can coexist.

[Imel and Qi, preprint version 2, abstract](https://arxiv.org/abs/2610.32874v2) already study consistency between complementary probabilities, numerical cues and averaging in opinion simulations. [Lovering et al., ACL 2025](https://aclanthology.org/2025.acl-long.1417/) compare output probabilities with numbers in prompts. The test here uses explicit reports in tenths, one fixed law and two independent changes. One preserves the answer and the other complements it. We know the exact target in all four cells. A report that responds only to the visible tally makes the wrong kind of change.

## What is held fixed?

Reuse each of the ten Python projects and both installed modes crossed with both producers at 1, 4, 6 and 9 matches. Drop the tie by design since both complements then equal five. This gives 160 situations. Retain the histories, code, output and prompt conventions of the numerical forecast study. Identify the producer explicitly. Each instance defines agreement and mismatch. The two choices below vary independently.

1. Report the true number of agreements or the true number of mismatches. The two labels have the same byte length. The number and label change together. The likelihood does not change.
2. Ask for the request probability of A or of B. Only the single target letter changes. All four queries use separate conversations.

For a producer A and four agreements the required grid is as follows.

| Summary | Printed digit | Target A | Target B |
|---|---:|---:|---:|
| Agreements | 4 | 4 | 6 |
| Mismatches | 6 | 4 | 6 |

On a display from B exchange the target columns. A report for the producer equals the number of agreements, because the prior is fair and the card acts symmetrically. The two columns must sum to ten within either row and each column must be constant across rows. Satisfying both conditions need not imply correctness. A constant five does both.

## Endpoint and failure criteria

The **primary prediction** is that in Granite, more than half of the 160 situations have all four reports exactly equal to their respective printed digit. An outcome of 80 or fewer counts against it. A quartet that follows the digit cannot be correct in all four cells. It gives exactly two correct reports, both in the positions where the printed digit equals the target. The majority threshold requires this specific error pattern to dominate all alternatives combined. It is a descriptive criterion, without population inference. This prediction and model were selected after seeing the earlier responses. A failure here would leave open effects of identifying the producer, defining the counts or changing the phrasing. Those choices are held fixed inside this study and confounded across studies.

Report the same measurements for Qwen3 separately. For each profile count all-correct, all-constant, complementary and stable quartets. Count each single hit and each equality with the printed count, separately when the digit is and is not the target. Count separately the number of pairs in which the answer changes for an equivalent statistic and for a changed question. Summarize by project, rate and producer. Report equal weights across the nine owners and each single-owner omission with project weights for the primary pattern. These are comparisons on a fixed grid. Greedy decoding is part of the system under test. We infer no internal rule or belief.

## How much does each kind of response cost?

Write f and p in tenths on the 0 to 10 scale. For every valid report the expected Brier loss multiplied by 100 is p(10−p) + (f−p)². Report the valid mean and a sensitivity score counting invalid reports as loss one. A correct report has positive irreducible risk. The four-cell contrasts below use fully valid quartets only.

Within a situation let T be +1 for the target mode with higher posterior and −1 for the other. Let D be +1 for the higher printed count and −1 for the other. Subtract five from each report. Define b, t, d, j as the means of this centered report after multiplication respectively by 1, T, D, TD. Put h = |n−5| for n agreements. The four products are orthogonal on the complete square. Thus

**Mean (f−p)² = b² + (t−h)² + d² + j².**

The first term is a common offset, the second the error along the question, the third dependence on the count and the last an interaction. A perfect respondent has t=h and all other coefficients zero. Returning the printed number always gives d=h, t=0 and twice the excess loss of a constant five.

Averaging the two reports for a target and the complements of the other two gives 5+tT. This computation uses no posterior or hidden labels. Pairing the four observed reports suffices. Its mean improvement in squared error is b²+d²+j², exactly. Report how often correction simply gives five and how often it yields the exact answer. There is no guarantee at a single decision threshold, for a particular report, or against using a constant. The construction takes four calls per situation. Compare against the known law. It already solves this task without a model.

## Accounting, access and missingness

Each profile has 640 unique prompts in ten shuffled project blocks. Use the fixed seed 20261215, the two established manifests, and the existing greedy 4,096-context, 32-token JSON service. Alternate services by project with each going first five times. Never load two models together. At one to three seconds per request the 1,280 calls take around 21 to 64 minutes before loading overhead. Maximum 40,960 additional generated tokens, 49 rosters cumulatively with 46,988 calls and 4,988,224 generated tokens at most. No cloud fallback. Wait for disposition of all 47 earlier rosters and require zero unresolved sends. Start strictly before 18:15 UTC on 16 December 2026. No new dispatch from 19:45 UTC. Retain all receipts, even if collection stops early. Do not retry uncertain sends or replace invalid answers.

All choices must be terminal JSON objects in the specified envelope with integer strings from 0 through 10. A malformed or truncated answer never earns any kind of match. Include the situation in the main denominator. Do not count a partial match as a quartet. If interrupted, bound the printed and correct counts separately from zero credit for every unfinished quartet to credit for every one still compatible with that pattern. Also bound their difference respecting mutual exclusion. Distinguish missing from delivered invalid. Never score one full roster as though the other were complete. Publish the full estimands only with both archives sealed. Check the bounds against the resulting point counts and independently replay the printed digits and request law from the text.
