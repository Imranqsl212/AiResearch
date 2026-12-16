# The displayed value and the sampling rule

## Why separate them?

Reviewers asked whether replacing the displayed value could explain a reversal. The two visible decks hold the value fixed within each pair, but the design assigns only one display to a site. We can compare different packages receiving displays that match or differ from the installed setting. We can also measure what happens between the two visible decks and the masked condition at the same site. These comparisons have different interpretations.

This is a retrospective analysis. We have seen the response archive, its display and preservation totals, the release proxy checks and the earlier sensitivity results. For the complete Qwen3 letter series we know that 93 high replies and 94 low replies match the display. The simple differences below are algebraically implied by those counts. The analysis unpacks the original balance and the location of the changes. It supplies no new independent trials, population inference or significance test.

## Allocation and coding

Use the [release plan](../../astra_next/binding/plan.py) and the four complete primary series. Each series has the same 60 ordered packages. Group every four consecutive packages according to their **allocation**. The field called block in [installations.csv](../results/installations.csv) numbers individual ten-prompt sites from 1 to 60. The allocation group is one plus the integer part of (block minus one) divided by four. Verify all 15 groups against the original assignments. Within an allocation group, pair the two packages assigned the old base and pair the two assigned the new base. In each of these 30 comparisons one display matches its base and one differs. The two packages have different APIs. Hold both labelings together.

For each of five conditions (high, low, masked, explicit keep, explicit switch), count keep, switch and unusable outputs with both labelings. A keep is any valid choice of the installed binding. Keep has this meaning even when it is wrong. Never convert an invalid literal to a keep. Compute the difference in the fraction keeping between matching and differing sites. Calculate it again using the 30 pairs of sites. Report the direction of each paired difference, both base releases separately and the range after dropping one whole allocation group. The masked prompt has one presentation per site and labeling. Never count it twice as a recorded observation.

If all replies are usable, write K+ and K− for the number choosing keep in the matching and differing groups, each of size 60. Then F, the total following the display, equals K+ plus 60 minus K−. The difference (K+ − K−) / 60 is exactly 2F / 120 − 1. With missing choices, replace the 60 in the count of followers by the number of usable replies in the differing group. Display following and the difference in keeping therefore give two readings of the same data.

Between-package comparisons can describe an association under the recorded assignment. In particular, high and low should show opposite signs for a rule that follows the most probable request. A constant keep rule has zero gap and a display copier has a positive gap on both. No comparison observes a package with the other display. The sign in a pair can depend on which packages were assigned, and it cannot establish why an individual reply was generated.

## Paired check against the masked prompt

Within each package and each labeling compare the high, low and masked choices. Count identical decisions across all three only if all are usable. If the visible replies agree and differ from the mask, the masked decision changes twice. If the visible replies differ, a valid masked reply matches exactly one. Assign every remaining case to a separate incomplete category. Also evaluate high and low individually against the same masked answer on the same target. An unusable reply has zero credit. Retain the full table of invalid and valid transitions.

For valid choices only, a change toward the more probable action adds 0.8 expected agreement under the stated law. A change away loses 0.8. The two changes in a triple with identical visible choices cancel. If a reply becomes invalid or valid, compute the exact score difference using credits of 9, 1 and 0 in tenths. This check differs from asking whether a model is sensitive to the **order** of cards or to the **meaning** of a displayed value. The high, low and masked prompts differ in wording or length. Equality of decisions is not proof that the model ignored part of a prompt.
