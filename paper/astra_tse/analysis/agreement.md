# Can agreement across labels screen an edit?

This retrospective diagnostic was specified with access to the published aggregates, the per-arm degree of invariance and the four-answer patterns. It reuses the ten chats for an installation. There was no live screening system, vote, request for clarification or second call conditioned on a first answer.

## Decision rule

The unit is one underlying request or evidence condition on a given installation. It comprises two independently presented versions, one per assignment of the menu names. Canonicalize each response to its proposed **physical default** by using its own menu. Return the value only when both are usable and they are equal. Otherwise abstain. The rule sees the menu and the two answers. It has no need to identify which version was installed, which letter was a target or which deck was shown.

Report the number accepted and, within the accepted set, the number optimal, the number choosing the opposite action, and the expected agreement with the client under the stated task. Keep the number of unusable pairs separate from the number with two different usable answers. Use no accuracy estimate for an empty accepted set. There are 120 comparisons per complete task, 60 per arm. Keep the masked replies separate since both available actions tie. Preserve the partial score on its 27 observed cases, separate from any complete comparison.

## Alternative checks

For the two opposite prompts under one labeling, a contrast check accepts both choices only when both are usable and the two choices differ. It needs an opposite prompt in addition to a reply. This probe is feasible in the present audit because the experimenter knows the opposite order and the paired sampling regimes. It requires more access than a consumer of one reply. It can accept a completely reversed pair.

A four-prompt check requires the same physical choice under relabeling for each action and a different physical choice under opposing prompts for each labeling. A binary response pattern that passes has one of two orientations. All four choices are optimal, or all four are reversed. Count both. The criterion cannot distinguish those orientations without at least one external anchor. Its unit of coverage is an installation. This is a property of the finite test design. An experimenter who can compute the correct action directly has no need for this check as a decision procedure.

## Comparability

For the label check, two prompts that agree each earn the same score, so keep one choice and one weight per condition. For the contrast check one comparison contains two different decisions. For the full check one installation contains four decisions. Accepted comparisons have uniform scores within the comparison under each of the three checks. Conditional scores can therefore be compared across checks, but the number of accepted comparisons is in different units. Report decision counts as well. An invalid response never counts as a successful agreement. A method that abstains on everything has no precision, and an accepted fraction is separate from a success rate.

The explicit task has a unique known target. On visible evidence, an optimal choice has expected agreement 0.9 and a nonoptimal one 0.1. In addition to reporting that expected agreement, calculate how many optimal answers the check excludes, how many errors remain and how many errors are set aside. A rejected reply could have been correct. Treat neither abstention nor agreement as a correct override. A caller's separate compatibility test is not available to any of these checks.

### What the margins imply

For the label or contrast check restrict attention to N comparisons where both answers are usable. Let K be the number accepted and J the number of those with the right orientation. The 2N individual decisions contain S optimal actions. A split on a binary decision always leaves one correct response. Thus S = 2J + N − K, which implies

    J/K − 1/2 = (N/K) [S/(2N) − 1/2]   if K > 0.

The observed conditional rate can be far from the unfiltered one. Its difference from one half always has the same sign in this setting. For Qwen3 letters, S − N is 109 on explicit orders and −1 on visible evidence. Either two-answer check necessarily has this same excess of correct over reversed comparisons. Agreement between these two diagnostics therefore cannot be counted as an independent confirmation. The scaling identity needs the binary alternatives, the known relation between correct responses, two usable decisions and a nonempty accepted set. It does not apply to three alternatives, arbitrary meanings of disagreement or the four-answer screen.

The [primary calculation](agreement.py) takes physical proposals as input to the check. The [separate reader](../checks/agreement.py) reconstructs all decisions by verifying whether the correctness bits coincide instead. The [finite tests](../checks/test_agreement.py) try every vector of four choices including the unusable symbol, compare the implied costs at eleven prices and check rejection of both unusable answers. The [comparison file](../results/agreement.csv) includes the trial identifiers in each group. The [summary](../results/agreement.json) contains exact fractions and uses null for undefined rates or an empty cost interval.

## What if a client could resolve a rejection?

Consider an idealized policy that sends a request to a perfect client whenever the check abstains. Set the loss of an unmatched or wrong answer to one and the cost of a perfect clarification to c, measured on the same scale. Ignore the cost of model calls for all policies. Compare accepting every original decision, asking on rejection, and asking always. The reference decision is uniform over the relevant archived prompts. For the label check this is equivalent to choosing either assignment with equal probability before receiving the answer.

Let a be the accepted fraction of decisions and r and s the conditional expected losses on accepted and rejected decisions. The three losses are a r + (1 − a) s, a r + (1 − a) c and c. For 0 < a < 1, asking on rejection alone improves on both alternatives exactly for r < c < s. There is no strict improvement if that interval is empty, or when the check accepts all or nothing. We compare against these two particular policies only. A tool that reads the original order or the majority of three cards has other options. Costs, new model replies, customer responses and a deployment distribution were never observed.
