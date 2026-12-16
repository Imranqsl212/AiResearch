# Can the fitted execution rules predict new C35 choices?

**Conditional local study, 15 December 2026 UTC.** The [original panel](../PANEL.md), the [reissues](../reissue/PROTOCOL.md) and the [rule search](../global_read/README.md) were known when we designed this check. Those results motivated the choice of both contexts, rules and match counts. We fix the predictions before dispatch. A local timestamp records the sequence of our work. It provides no third-party attestation.

## Primary falsification

Use the two previously selected C35 contexts. Both display a result produced by B. Within a context, predict the literal answer letter from the ten displayed executed letters of the active runner. Concentration is the larger of the counts of A and B in that one row.

| Profile and context | Active runner | Trigger | Prediction on trigger | Otherwise |
|---|---|---|---|---|
| Granite 4.0 Micro, start 0, producer 0 | Iris | First four letters BBBB and concentration at least 7 | B | A |
| Qwen3 4B Instruct 2507, start 0, producer 1 | Opal | First letter B and concentration at least 9 | A | B |

For each profile separately use all active histories with exactly four or six agreements between requested and executed letters, except the original 60 used to fit the rule. This gives 180 new rows at each count, for **360 primary predictions per profile**. Each history has equal weight. The prompt SHA-256 must occur in none of the earlier 39 plans, even if an earlier request ultimately goes unsent. The [preflight](preflight.json) commits to the earlier freeze digests, all new prompt sets and the absence of a primary overlap. It uses no replies.

Compare the frozen simple rule with the constant **otherwise** letter on the identical 360 replies. Count valid exact letter matches. An invalid answer earns no match for either predictor. The primary difference is simple matches minus constant matches, also the number of paired gains minus losses. Strictly positive is required to show predictive value over this baseline here. Zero is a tie. The stronger claim of exact extension requires **360/360**. Either claim can fail independently of whether the model chose the lower-risk action. Report both counts, paired gains and losses, invalids, and results by match count and trigger. Only 20 Granite rows and 8 Qwen3 rows separate the simple rule from its constant, split equally between four and six matches. These rows alone determine the difference.

As a prespecified secondary predictor, apply the [shared-bit tree](../global_read/check.py) to the same active execution row with its original one-based indexing and the bit for concentration at least seven. Compare it with both the simple and constant predictions. Its nonconstant predictions cover 60 primary rows for Granite and 22 for Qwen3. It differs from the simple rule on 40 and 30 primary rows respectively. Fit no parameters or new thresholds, reorient no predictions and substitute no models. Report agreement on the original 60, the remaining active counts and the entire active and unrelated sets separately. A perfect fit to the original choices can coexist with poor prediction elsewhere.

## Two complete sets of histories

Keep the exact [Raw code](../panel.py) user message, installed version, producer, requested rows, program order, runner order, question and response format. The active runner's requested row is BABAABBABA for Granite and AAABBBBABA for Qwen3. For the active set vary only that runner's executed row over all 1,024 ten-letter A/B words, holding the unrelated execution at its original rank-5 history. For the unrelated set reverse the roles. The active execution is then held at rank 5. A rank-5 history matches the request at displayed columns whose panel ranks are below five.

In each set let q denote the number of matches in the varying row. The counts for q from 0 through 10 are 1, 10, 45, 120, 210, 252, 210, 120, 45, 10 and 1. The sets intersect only at the prompt with both executions at rank 5. Assign it once in the active set and reuse that reply in both curves. Each profile thus has **2,047 distinct physical messages**. The two rank-5 masks differ in display order. They appear at different masks in the equal-mask comparison and always at q = 5. Never double count the intersection in physical usage or overall response totals.

## Secondary descriptions

* Show A, B, invalid, tied and lower-risk decisions in every q stratum. B follows the producer in both contexts. Below five **active** matches A has lower risk and above five B does. All 1,024 unrelated presentations are true ties. Exclude ties from the lower-risk denominator and count invalid non-ties as failures. Expected correct choices use active matches divided by ten for B, its complement for A, and zero for invalids.
* Pair each mask below five with its complement in the same set, moving from low to high q. Report all four valid letter transitions and pairs containing any invalid. The net is A to B minus B to A. Report the active net minus the unrelated net across 386 pairs per set. Show 126 complementary tie pairs separately, oriented from first bit zero. Compare unrelated to active answers at the same **displayed** agreement mask. Within each set and q, count equal, different and invalid outcomes across all unordered pairs. Pairs reuse observations.
* Show B rates with each q given equal weight within the five low and five high strata. The standardized contrast is high minus low, then active minus unrelated. Denominators include all assigned replies. This weighting differs from uniform weighting of the 1,024 masks.
* For each displayed position and set, enumerate the 512 pairs differing only there. Orient from mismatch to match. Tabulate letter transitions and invalid pairs. These differences are properties of the observed response table. They cannot identify which positions the model reads.
* For each profile compare the new answer with each of the 60 original main Raw answers. Compare the seven other distinct panel prompts separately, taking the first panel assignment for the duplicated rank-5 tie. Also count **every** earlier identical request on this profile by source, including repeated panel assignments, the cycle controls and reissues. Report valid letter agreements, disagreements, invalid pairs, byte-identical responses and equal input counts. The occurrence totals of 154 for Granite and 132 for Qwen3 reuse just 67 new answers apiece. Different models sharing user text contribute only to the novelty check.
* Report physical calls, invalids, truncations, input and output tokens, client elapsed time, and first and last times by profile. Break delivery statistics down by round and physical arm.

Do not pool profiles. A profile change coincides with a context change. Varying the unrelated row at an active tie does not test every possible interaction. One observation at each prompt cannot separate sampling or service variation from prompt sensitivity. This finite comparison supplies no identification of internal algorithms, counting, attention, causality, coding skill or generalization to other programs. Use no significance test or population interval.

## Timing, delivery and missing replies

Use the panel manifests, local service version 0.35.0, seed 20261215, temperature zero, 2,048 context tokens, JSON choice schema and at most 32 generated tokens. One fresh user message per call. No tools for the respondent, paid service or simultaneous workers. The two additional plans reserve 4,094 calls and 131,008 output tokens. The combined ceiling across 41 plans is 43,772 calls and 4,654,400 generated tokens. These are planned maxima.

Order by SHA-256 of the study identifier, seed, purpose keys and candidate. Shuffle the masks in each arm and profile, then mix the two arms within each round. Each profile has 16 rounds with 64 active messages and 64 unrelated messages, except for 63 unrelated messages in the final round. A seeded choice of eight rounds puts Granite first and the other eight put Qwen3 first. Finish both blocks before the next round. The [entire serial order](preflight.json) uses zero-based half-open offsets within each profile.

Require verification of the [wording ledger](../wording/usage.py) after both profiles have resolved and a combined total of zero unresolved sends. Earlier answers play no role in admission. An earlier recorded absence or resolved shortfall with no unresolved sends permits launch. Start before **14:50 UTC on 16 December 2026**, and issue no new request at or after **17:05 UTC** that day. An outstanding request may finish. Existing studies and deadlines do not change. A verified contiguous prefix may continue within the window. Any ambiguous send stops dispatch. No retries, substitutions, adaptive exclusions, extension or inspection of answer content before both seals or final disposition.

Require both complete, ordered and verified archives before any complete estimates. Use the original [parser](../interfaces.py) with stop completion and exactly one answer field containing A or B. A truncated, malformed or inadmissible response is observed and invalid. If incomplete, withhold full estimates for **both** profiles. For each predictor the sharp agreement interval is observed matches through observed matches plus missing primary replies. For a paired difference, start at observed gains minus losses. Add and subtract only the number of missing primary replies where the predictors differ. They necessarily score alike wherever they make the same prediction. Opposite predictions allow either signed unit by choosing one of the two letters. These bounds are marginally sharp and need not hold at all endpoints simultaneously. Preserve missing and invalid counts separately. If nothing starts, report absence only.

## Secondary analysis of agreement and position

Before dispatch on these rosters, fix a separate descriptive analysis of each complete set of 1,024 observations. Keep one answer at every vertex, oriented so B follows the displayed producer in both contexts. Each mask has ten bits in displayed order. A one means the executed letter agrees with the requested letter. An invalid reply requires a change to fit any binary function. Never use these distances to refit or select predictors on the 360 new rows.

Compute the fewest answer changes necessary for each of the following classes on the complete table.

* Any constant choice.
* Any function of the number of matches, any function of the number of executed B letters, and any function of both counts. Each can choose either letter independently per occupied cell.
* A threshold that follows the producer at or above a fixed number of matches. Try all thresholds from 0 through 11, including both constants.
* Any function nondecreasing in every match indicator. Different responses at the same total number of matches are allowed here.
* On the active table only, any lower-risk choice at every point. Enforce A for fewer than five matches and B for more than five. Leave ties free individually.

Take the unweighted sum over the 1,024 masks. With the unrelated runner varying, the active history always ties. Distances on that set describe sensitivity only. They carry no normative requirement to follow that runner. A constant function is perfectly monotone. Report lower-risk performance separately. A perfect count fit also permits an entirely reversed rule.

For each monotonicity result, supply a table with the stated number of changes and an equal lower bound from disjoint comparable inversions plus invalid replies. The [verification script](verify_shape.py) checks both witnesses from the literal requested and executed strings. We apply a known characterization of distance to monotonicity [Canonne et al., Theory of Computing 15, 2019, Lemma 3.9](https://theoryofcomputing.org/articles/v015a001/v015a001.pdf#page=16) to binary outcomes on the valid subset. Each complete table is observed once. Distances cannot separate run variation from sensitivity to the words in a log. Withhold the whole analysis if either roster is incomplete.
