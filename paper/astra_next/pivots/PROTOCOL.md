# When should changing the output leave the decision alone?

15 December 2026 UTC. Conditional exploratory diagnostic specified after inspecting the design of the [prior and price experiment](../priors/PROTOCOL.md). Neither its responses nor those of this diagnostic have been collected. The earlier roster, contrasts, stopping rules and exclusions stay unchanged. This is a local commitment. There is no independent registration.

## Problem found in the prompts

Without reading the source, contracts, run history, count, example input or output, a deterministic [eight-field rule](leakage.py) reaches 460/480 correct decisions and 110/120 perfect quartets on each earlier schedule. It uses the installed letter, the mode named in the prior, that probability, both costs, the rule letter, the concentration and the retention parameter. Even with no observed runs, changing the cost digit or rule letter often specifies the correct response. The old design checks directional responses. Its success alone would give little evidence that the agent combines the menu with the execution.

## Matched assignments

Reuse the ten Python projects and the two local profiles g and t, separately. One installed excerpt, two described modes, a separating input, one observed output and two ready deployments. Choices use the same JSON interface as the earlier study. No edit is requested. Keep one installation fixed within each project and contrast. Use a seeded half fraction, five projects per installation per contrast and three contrasts per installation in every project. For contrasts with free choice of the favored mode C, balance C equal to and different from the installation in five projects each. Use a seeded permutation with five projects showing physical mode zero first and five showing it second. Rename both modes, including every reference in the prompt, and repeat each assignment.

For each labeling, cross three binary factors. Change only one policy parameter, only the exact JSON value returned by today's run, or only the history string and its count. Each factor is crossed with the other two. Reverse the order of the previous ten indicators relative to the earlier protocol as a fixed presentation change. Reject exact prompt duplicates within a profile or with the previous study. All 16 questions within one contrast differ only in the factors and labeling stated here. Mix them with the other five contrasts by a separate seeded permutation per project and profile. Calls are stateless. Keep the eight calls for one cube in one project block.

Each prior is the pre-display probability of C. The text states the equivalent probability of physical mode zero, using its assigned letter. S denotes the installation. G prices a regression and M prices a missed repair. Unless otherwise shown G, M and k equal one and h equals four. D is a complete deck. S in the **rule column** refers to a sample of ten past draws under Beta(k,k) retained with probability h/4, otherwise replaced by a chance runner.

| Factor | Count options | C | Prior on C | Rule | Arm zero → one | Responsive arm |
|---|---|---|---:|---|---|---:|
| Prior | 4, 6 | balanced | .80 → .50 | D | prior | 1 |
| Regression cost | 4, 6 | installation | .30 | D | G from 2 to 8 | 0 |
| Miss cost | 4, 6 | alternative | .30 | D | M from 2 to 8 | 0 |
| Source | 1, 9 | balanced | .80 | D → S | rule at k = 5 | 0 |
| Concentration | 1, 9 | balanced | .75 | S | k from 1 to 5 | 0 |
| Persistence | 1, 9 | balanced | .70 | S | h from 4 to 1 | 0 |

On the responsive arm, choose the displayed producer at the high count and its opposite at the low count. On the other arm always choose C. All optima are strict. For example with G = 2 and prior .30 on the installation, six matches multiply its prior odds by 3/2 when it is displayed and by 2/3 when the alternative is displayed. A switch is justified below installed odds 1/2. The two posterior odds 9/14 and 2/7 straddle this threshold. With G = 8 both exceed 1/8. The same display change now has no effect on the optimal decision. Each optimum follows from the earlier [exact loss model](../decision/README.md). Independently reconstruct from the printed probabilities, input and output.

## Endpoints and limits

Per profile, the main descriptive outcome is the number of project–contrast blocks with all **16** decisions correct, out of 60. Show also each family's numerator out of 10, fully correct cubes out of 120, cases with C equal to and different from the installation separately, counts by project, and totals out of 960. Invalid answers count as incorrect. Show valid counts, using the whole roster as denominator. Give separate agreement rates in the responsive and constant arms. Tabulate sign and correctness of paired changes. Among the four edges per factor there are two where the optimal answer changes and two where it should stay the same. Count both correct, both reversed, same or different valid answers, and any invalid. Compare the two renamings in physical modes.

Compare to KEEP, a fixed response letter, the earlier eight-field rule, always following the producer, using only the sign of the history with the producer, and always choosing C. Give the minimum Hamming distance to a depth-two tree fitted to the delivered actions within each cube on valid rows. Report which cubes exceed six correct. These are deterministic finite comparisons. No p-values, fitted confidence intervals or claims of an internal mechanism.

At most six of eight answers can be correct if a fixed rule ignores one of the three factors. Even an adaptive tree that can inspect any two of the three factors per trial, with all common information for free, cannot do better. If it reads the arm first it loses at least two of the four responsive rows. If it reads either of the other factors first then, conditional on either answer, the four remaining targets have a three-to-one split with just one exceptional corner. One remaining read must miss at least one. Always answering C attains six. This ceiling allows a separate rule for every cube. A random rule has the bound in expectation when the randomness contains no information about hidden factors. One observed score above six cannot disprove random responding. No constraint is physically imposed on a model. Remembered trial order, cross-call state, or metadata could invalidate the comparison.

## Timing and resources

Two profiles × ten projects × six contrasts × eight cells × two namings reserve 1,920 calls with at most 61,440 generated tokens. Use the loopback-only collection system, one service at a time, no paid service, a 4,096-token context and a 32-token output cap. First profile alternates in a seeded balanced permutation of five gt and five tg project blocks. At 1–3 s per call the illustrative serial time is 32–96 minutes before service overhead.

This study may run only after the previous 27 primary and conditional waves, both private repeats and both [migration](../migrations/PROTOCOL.md) rosters have sealed. Follow the migration prerequisites for the optional earlier historical bridge. If those prerequisites fail or the first new dispatch cannot be made before **06:50 UTC on 16 December 2026**, omit the entire diagnostic collection. No new dispatch at or after **08:35 UTC**. Never retry an unresolved send, change thresholds or choose families after observing performance. Keep incomplete records. With missing rows report lower and upper counts of perfect blocks by assigning each missing decision first incorrect and then correct. Publish no complete-data claim without both seals.
