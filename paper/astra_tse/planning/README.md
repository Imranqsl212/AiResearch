# How many independent projects would a follow-up need?

**Planning examples only.** There are no new model observations. The [seven-package pilot](../future/PROTOCOL.md) remains unrun and unchanged. Only three of its projects can contribute to its primary contrast. A larger study would need an independent frame, new inputs and fresh qualification. The calculation below concerns the direction of the difference across projects. The pilot's stronger conjecture requires a gain in every project.

## Why 60 projects could be too few

Suppose a quarter of projects tie. Among the rest, suppose the table presentation outperforms the two-branch program 75% of the time for each of two named families. With 60 independent eligible projects, a family has probability 0.8647 of a positive rejection by the two-sided sign test at level 0.025. The two families use the same projects. With no assumption about their dependence, the probability that both tests favor the table is bounded below by 0.7294. The upper bound is 0.8647.

Both bounds precede control screening. If controls always pass, 66 projects suffice for the lower bound to reach 0.80 in this scenario. If the chance that at least one family fails a control can be bounded above by 5%, the count rises to 71. With no credible cap on that chance, the study has no guaranteed positive probability of meeting both requirements. These examples make no estimate of the actual failure rate.

## Sensitivity to effect size and ties

The entries below use the same hypothetical probabilities for each family. Each gives the first size at which the conservative lower bound reaches 0.80 and remains there through 400 projects. The first crossing alone can be misleading. With no ties and a 65% win chance, the bound first reaches 0.80 at 135, then drops below it. At 147 it begins the stretch through 400. All decisions use exact fractions before rounding.

| Table wins among non-ties | No ties | 25% ties | 50% ties | 25% ties and either control fails with probability at most 5% |
| --- | ---: | ---: | ---: | ---: |
| 65% | 147 | 188 | 282 | 204 |
| 75% | 49 | 66 | 100 | 71 |
| 85% | 24 | 32 | 49 | 34 |

The first three project counts in each row omit the control penalty. Each project counts once, even if it contributes several directions, caller probes or layouts. The [full grid](projects.csv) includes the lower bound at the first crossing and the preceding size. The [tail probabilities](probabilities.csv) also report the probability of rejection in the wrong direction. The two-sided total may differ from the sum of the printed entries by one rounding unit.

## From eligible projects to scheduled calls

The design for one eligible project uses two directions with two probes apiece. Each probe gives one or two distinct displays. At least one probe must distinguish the settings and make different files strictly preferable for opposite requests. This gives five to eight displays. Per family each display contributes 32 main prompts, two neutral, 18 clarification, four history and four abstract. Add 64 direct orders per project. For two families the total is 728 to 1,088 attempts per project. At 66 projects it is **48,048 to 71,808 attempts**. The number of projects to screen for eligibility is unknown.

A reduced design could fix one informative direction and probe per project before examining replies, use both displays and retain the direct orders for that direction. That gives 64 main prompts and 32 orders per family, or 192 attempts per project for two families. At 66 projects it would use 12,672 attempts. It loses the other diagnostics, directions and coverage of ambiguous observations. Neither the assumed probabilities nor the control settings automatically transfer to that design. A different protocol would be needed.

A statistically detectable difference would still leave the size and practical cost of the effect open. Report the actual within-project changes, harms, ties, eligibility flow, abstentions, truncations and direct margins. Establish a minimum useful change in caller loss before any larger study.

## Reproduce without a model

See [assumptions and derivation](assumptions.md) and the [integer calculation](joint.py). The [independent tests](test_joint.py) check small samples by enumerating sign vectors, use direct binomial sums for the full table, compare with the pilot probabilities, and examine dependent outcomes and control failures. Run from the repository root with CPython 3.11.

~~~sh
python3.11 -B -S -m paper.astra_tse.planning.joint
python3.11 -B -S -m unittest paper.astra_tse.planning.test_joint
~~~

The calculations do not determine spending, hardware requirements or authorization for an actual run. The planning files stay outside the pilot ZIP and the two evidence archives.
