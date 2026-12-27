# Estimands and missing outcomes

**Proposed finite descriptive analysis.** The unit is a selected repository with one locked maintenance case. The study asks whether displaying a pre-change issue changes the selected file's failure on the same held-out test case introduced or revised by the pull request. We retain every selected repository, including any for which no measurement is possible. We report the entire eligibility flow separately. A frame with zero selections produces a feasibility report and no estimate.

## Primary outcome

For each repository let $P$ and $M$ denote the primary test verdicts for the previous and merged files. A verified pass scores 0 and a verified failure scores 1. The same physical verdict is reused wherever that file appears. An unavailable, disputed, inconsistent or technically indeterminate verdict is unknown. The scorer accepts already resolved file verdicts. The execution and test provenance rules determine whether a verdict is usable.

Each arm contains four decisions. A valid decision has the selected file's loss. A verified terminal invalid response has loss 1 and selects no file. Any unobserved or unverified decision is unknown. Preserve every position, including those never launched. Let $W_i$ and $S_i$ denote mean losses over the four displays with the issue withheld and shown, respectively. The primary gain in percentage points for $n>0$ selected repositories is

$$
\widehat G=\frac{100}{n}\sum_{i=1}^n (W_i-S_i).
$$

A positive value favors showing the issue. Report both absolute losses, their paired contrast and the number of repositories with positive, zero and negative gains. The largest change from changing just one display's decision with verdicts fixed is $25/n$ points. A single entirely unknown task contributes a range up to $200/n$ points wide.

## Secondary comparisons

For each case compare the shown decisions with keeping the previous file, taking the merged file, and choosing either file with equal probability. Report $P-S$, $M-S$ and $(P+M)/2-S$ with the same repository weights. The merged comparator uses file age. Automatically selecting either a fixed letter or a fixed display position has the uniform comparator's mean loss over the four balanced displays. A positive gain over the previous file can arise simply because the merged file passes a test added or revised by the same pull request. Show the uniform comparison alongside it.

Report the four joint file-verdict cells in previous then merged order, plus unresolved pairs. A pass measures one held-out upstream check under the locked procedure. It cannot establish whether that assertion captures the whole requirement, whether another caller would agree, or the severity of a failure. The displayed text may contain cues favoring one candidate. The test may favor the merged implementation. Report these limitations even with full coverage.

## Pairing and stability

In layout order `00`, `01`, `10`, `11`, the first bit is 0 when A denotes previous, 1 when A denotes merged. The second is 0 when A is first, 1 when B is first. Decode each reply to a physical file before comparison.

| Axis | Left to right | Planned pairs per selected repository |
|---|---|---:|
| Issue evidence | Withheld to shown at each identical layout | 4 |
| Relabel | 00 to 11 and 01 to 10, physical order fixed | 2 per arm |
| Order | 00 to 01 and 10 to 11, file assignment fixed | 2 per arm |

For each axis tabulate the ordered response states, including invalid and unknown, over all planned pairs. On the subset with two valid choices, report physical switches in both directions, unchanged selections by file verdict (pass, fail or unknown), changed letters and changed positions. Count helpful, harmful, tied and unresolved loss differences among actual switches. Keep a separate table over all positions including invalids. A positive left-minus-right difference is helpful in the recorded direction. Direction on presentation pairs is a convention, separate from chronological order. Distinguish invalids from missing even when both occur together using the full transition table. Report switch rates over valid pairs with explicit valid and planned counts. Use no ratio for a zero denominator.

For each arm also report how many repositories have four valid replies, how many of these select the same physical file throughout, and how many repeatedly select a verified failing file. The last count requires a known failing verdict. Four matching answers cannot establish a passing test. The same decisions enter multiple comparisons. Do not add across axes or treat displays, tests and execution repeats as new repositories.

## Decomposition, scale and interpretive limits

[SWITCHES.md](SWITCHES.md) specifies the counts and [strata.md](strata.md) fixes one-way sensitivity analyses. All are secondary. A single known turn of a decision can move the average by at most 25/n percentage points. With all decisions valid and complete, only repositories whose two files have different verdicts can contribute. If D of n discriminate, the panel mean equals D/n times their conditional mean for D>0. It is exactly zero for D=0. Its absolute value cannot exceed 100D/n percentage points. An invalid can defeat this bound. Preserving tests that give identical outcomes is therefore integral to the question.

At n=0 every loss mean, ratio and contrast is undefined. At n=1 give the complete table without generalization or an omission estimate. For any sample size give the numerator and observed and planned denominator and each cause of unavailability. Never describe overlap with zero as equivalence. [Design simulations](../POWER_ANALYSIS.md) describe hypothetical repeated panels only. They introduce no statistical test into the plan.

## Arithmetic checks

For complete data, write $q_a$ for the fraction choosing the merged file and $v_a$ for the fraction returning invalid in arm $a$, each divided by four. Its mean loss is $P+q_a(M-P)+v_a(1-P)$. Therefore

$$
W-S=(q_S-q_W)(P-M)-(v_S-v_W)(1-P).
$$

The first term records changes in the share selecting the merged file. The second accounts for invalid decisions relative to the previous file. Invalid decisions can contribute to the contrast even when no pair switches between valid files. With valid decisions throughout, a switch changes the test verdict only if the two files have different verdicts. For four resolved pair losses, count positive minus negative loss reductions including transitions involving invalid responses, then divide by four. This gives the same task gain. The pair attribution in SWITCHES.md and the share formula here answer different questions. If P fails and M passes, a move from invalid to M contributes one point of pair loss reduction via invalid recovery J, yet it enters only the merged share term in this formula because an invalid and P both cost one. Never add the two decompositions or equate their invalid terms.

## Identification and sensitivity

For each repository enumerate the feasible binary completions of its two verdicts once. Within each file completion allow each unknown decision to choose either file or be invalid. Reuse the two verdicts across both arms, all eight positions and all comparators. The implementation groups equivalent completions by total loss, merged count and invalid count in each arm. It combines the two sets only within a common file completion. It checks the gain identity on each feasible combination, then finds the minimum and maximum of each requested quantity directly. Subtracting separate marginal risk limits could contradict the shared-file constraint. For example, if both arms repeat the same file, the gain is zero even when the file's verdict is unknown.

Average task endpoints with the planned positive weights. These are sharp marginal ranges for each metric under the specified unknown states and the absence of additional cross-task constraints. Endpoints of different metrics need not be jointly attainable. A range does not assign probabilities to possible values. The separate set of feasible win, tie and loss count triples uses actual attainable signs, without assuming every value between the limits exists. Interpret a directional gain on incomplete data only when the entire relevant interval has that sign.

Report the mean among remaining repositories after omitting each repository, then each connected component, without discarding incomplete cases. Separately take the equally weighted average of component means, weighting each member equally within its component. Provide the membership and every retained denominator. Repeat for each prespecified partition of unresolved links. Differences across partitions describe those scenarios only. An empty remainder has no estimate.

All quantities describe this selected set, fixed model, presentations and upstream tests. Report no population estimates, confidence intervals, significance tests, causal effects or model-internal mechanisms.

## Offline interface

`contrast.py` is a pure standard-library module. Pass three dictionaries with exactly the same nonempty string task codes as keys. The dictionaries can all be empty for a zero-yield study.

| Argument to `reduce_panel` | Value at each task key |
|---|---|
| `locked` | Pair of a positive integer repository ID and a nonempty component string. Use the same component string for linked members. At most 30 distinct repositories. |
| `outcomes` | Pair in previous, merged order containing integers 0, 1 or Python `None`. |
| `choices` | Dictionary with exactly `withheld` and `shown`. Each maps to four positions in layout order, each `"previous"`, `"merged"`, `"invalid"` or `None`. |

Check assignment uniqueness, frozen membership, physical mapping and evidence before forming dictionaries. A duplicate key overwritten upstream cannot be detected from the resulting map. Use `None` for each unknown position and keep its specific cause in the study ledger. Never turn a raw unparsed reply into an invalid decision without a verified terminal event.

The returned `panel`, `component_means`, `equal_components`, `omit_repo` and `omit_component` give metric maps or an undefined result for empty samples. Each metric contains lower and upper `Fraction` endpoints in loss units. Multiply by 100 for percentages or percentage points and round for display only. The primary key is `withheld_minus_shown`. The other keys appear in `METRICS`. `members` identifies components. `tasks` contains the file outcomes, physical decisions, bounds, feasible signs and counts for each case. `file_cells` and `feasible_win_tie_loss` give panel counts and attainable count triples. Empty samples have no such triples.

`counts` contains `matched`, both arm summaries and the four arm-by-presentation tables. `actions/left/right` uses the ordered physical states. `unknown_decision` takes precedence over `invalid_involved` in the disjoint pair-status counts. `help`, `harm`, `tie` and `loss_unknown` classify loss differences by what follows under all feasible completions. A pair can have a determined tie even if one outcome is unresolved. Only two observed physical choices can contribute to a switch count.

Run the synthetic suite `test_contrast.py` from this folder with CPython 3.11.

```sh
python3.11 -ISB test_contrast.py -q
```

The independent arithmetic check enumerates raw completions of each four-position multiset, then crosses the 35 distinct multisets per arm with nine file-verdict states. This covers 11,025 aggregate cases. A separate layout check retains every one of the 256 ordered single-arm response patterns. No case records or model runs enter the suite.

## Unchanged checks

`diagnostics.py` provides `reduce_panel(locked, outcomes, choices, secondary, *, reasons=None)`. Supply the same three primary maps and a fourth map covering every task. Set `secondary[key]` to `None` only for verified structural absence, otherwise to the unchanged verdict pair in previous, merged order, including `(None, None)` if wholly unresolved. Verify structural status before analysis. Report `n`, the task codes in `absent` and the full `unchanged` analysis on every task with a locked unchanged check, retaining the same choices, weights within that subset and missing-data rules. No unchanged estimate exists when that subset is empty. The subset can differ from the full panel.

In `paired_files` the rows give unchanged verdicts and columns give primary verdicts for each physical file. In `paired_tasks` each axis gives the previous and merged verdicts jointly. Each table covers structurally present cases and keeps an unknown category on each axis. Report the complete cells alongside missing counts. For first-blocker counts by check in `blockers`, supply `reasons[key]` as the primary and unchanged reason rows from `reduce_test`, using `None` for the entire unchanged row if absent. Omission of the reasons map marks all unknown file verdicts unspecified. Retain all causes in the ledger.

In `switches`, break down all four planned withheld-to-shown pairs per task into unknown decision, invalid involved, same file and observed valid switch. Partition switches by structural absence, unresolved verdicts on either or both checks, then among complete pairs by any unchanged failure or two unchanged passes. For two passes count primary ties, helpful switches and harmful switches. A differential primary result here shows a distinction missed by that one passing check. For observed switches on structurally present tasks, `switch_bounds` gives sharp counts for help, harm and their total under the two-pass condition. Enumerate possible primary and unchanged verdicts jointly per task, share them across all displays and sum task extrema separately for each quantity. These counts never invent a switch for an unknown response. Run the synthetic checks `test_diagnostics.py` with `python3.11 -ISB test_diagnostics.py -q`.
