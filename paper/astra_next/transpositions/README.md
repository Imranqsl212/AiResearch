# What happens if two letters trade places?

Secondary descriptive analysis, 15 December 2026. Defined after the roster freeze and while the history study was running. The first profile had sealed by the time we wrote this note. We inspected the public assignments and progress counts only. We had not opened any response or score from this study. This never replaces the primary 960-choice comparison. No additional responses are collected.

Within each of 16 contexts of the [fixed panel](../PANEL.md), consider every pair of a four-match and a six-match prompt that changes just two executed letters, one in each direction. Such a transposition fixes the active letter histogram too. A correcting transposition turns two mismatches into two matches. A program choice consistent with the runner rule must reverse, from **invert** to **follow**. Compare code with the explicit output map. The match-indicator format differs and is excluded.

**Contrast.** Report gains from invert to follow, losses in the other direction, both constant responses and incomplete pairs. The signed total is gains minus losses, divided by all scheduled edges with incomplete pairs contributing zero. Give worst and best imputations respecting reuse of each endpoint. Split the main contrast by task and by whether following would retain or edit. Report all three profiles independently.

**Nesting.** Every pair of positions among ten changes in exactly two edges before requiring a transposition. There are five requested A and five requested B positions. Hence 50 swaps per context, 800 overall. The first restriction keeps both ends of the row fixed. Next, also keep the counts of AA, AB, BA and BB neighbors fixed. These 172 edges prevent any deterministic rule that depends only on these counts, the two ends, the letter histogram and the fixed prompt fields from changing its answer. Further preserve the multiset of run lengths with their letters. A different subset takes a maximum matching among the 172 edges using sorted low row IDs and sorted neighbors. Its endpoint-disjoint pairs concern distinct prompts, not independent projects. A vertex cover of equal size certifies maximal cardinality. The selection is independent of all model outputs.

**Restricted policies.** Give a rule its fixed context and the execution letters at k positions. Evaluate the greatest attainable signed total on all swaps for fixed positions and for adaptive reads. Also give it the executed A count for free. Weight a six-match endpoint by its degree and a four-match endpoint by minus its degree. A response policy scores the sum of these weights over endpoints on which it follows. In a leaf of a decision tree use the positive part of this sum. Optimize either a common set of columns or each split conditionally. When the histogram is available, a fixed policy chooses a single set of positions across histograms. An adaptive one may use the histogram to choose its first position. The maxima apply to complete deterministic actions on this schedule.

**Limits.** These overlapping pairs reweight existing decisions. They supply no independent replication. The maximum matching changes the estimand slightly. A rule can read a different feature, exploit its context or vary over time. Even exact agreement would not identify a reasoning mechanism. A changed response need not be evidence of a better action. The signed comparison credits movement in only one direction.

~~~sh
python3 -B -S -m paper.astra_next.transpositions.study --design
python3 -B -S -m paper.astra_next.transpositions.study
~~~

The first command uses no outcomes. The second checks all three seals before opening any responses. Add --write on first export only.
