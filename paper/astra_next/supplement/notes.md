# When Should a Model Put the Bug Back?

Technical supplement · [PDF](../output/pdf/supplement.pdf)

<a id="s-guide"></a>

## S01   When should a model put the bug back?

**Technical supplement   /   Choosing and editing code from execution logs**

Suppose the installed sorter keeps duplicates. The log shows one copy of each key. The user might need a sorted list or an index of unique keys. Was the example chosen because it served this user? A truthful display can support either action. The pages below give the denominators, decision rules and tests behind that distinction.

- [S02–S09   Historical selections](#s-time)   What the old choices can identify
- [S10–S31   Decision rules](#s-prior)   Optimal actions and short logs
- [S32–S46   History experiments](#s-panel)   What changed with the display fixed
- [S47–S89   Software changes](#s-screen)   Code, interfaces and execution checks
- [S90–S103   Clarification](#s-query-design)   Question costs and delivered changes
- [S104–S121   Additional diagnostics](#s-authority)   Roles, forecasts and JavaScript adapters
- [S122–S129   Reproduction](#s-independent-owners)   Power, replay and testing a new model

### Three scores answer different questions

Following records whether the respondent selected the program that printed the example. Policy agreement compares a decision with the best expected action under stated costs and information. Contract success asks if the delivered behavior works for the client. Only the last measure penalizes a good intention that produces a broken file.

The original service panel, local screens, history interventions and software changes have different sampling frames. Read the denominators within each section. All new empirical comparisons are exploratory. The proofs concern finite schedules and explicit decision models.

> Select a section above to jump to its first page. Use the title at the foot of any later page to return here. File references start at the same directory in either review copy. The text edition links to the underlying records.

[article/blind.md](../article/blind.md) · [supplement/compose.py](../supplement/compose.py) · [Makefile](../Makefile)

---

<a id="s-time"></a>

## S02   Which settings did the archive select?

**The follow-up deliberately returned to one unusual configuration. Its four settings occupied disjoint time blocks.**

### 8 December 2026   /   Development and selection

The first screen, V1, assigned 96 choices to each of 27 settings. Seven lost all 672 opportunities. One further reply was invalid. Of 2,592 assignments, 1,919 yielded choices. Nineteen of 20 settings with scores exceeded 68 percentage points on the runner contrast. Luna low scored −6.25 points. Its selection for follow-up was informed by those results.

The 2,592 final rows include 663 skips with zero attempts. On the other 1,929 rows, 6 retry increments bring the sum of attempt indices to 1,935. The old fallback counted each skip once, producing 2,598. These fields cannot authenticate dispatch. The earlier supplement lists every setting.

**V2 service blocks on 8 December 2026**

| Setting | First UTC | Last UTC | Attempts | Median reasoning tokens |
| --- | ---: | ---: | ---: | ---: |
| Luna low | 15:02:19 | 15:34:56 | 771 | 0.0 |
| Sol low | 15:34:56 | 16:41:24 | 768 | 47.0 |
| Sol high | 16:41:25 | 17:21:11 | 768 | 76.0 |
| Luna high | 17:21:11 | 18:51:10 | 768 | 572.5 |

Times truncate to seconds. The 3,072 final responses split evenly across blocks. Three Luna-low entries carry attempt 2. The amendment describes failures before dispatch, which a final-response file alone cannot verify. Replacing failed rows defeated an early progress check based on row count. The correction used status and attempt.

Every response reports the same client version, 0.172.0, with an empty list of returned model identities. The rows identify requested aliases. Medians concern final response records. Their usage fields total 53,659,550 input tokens, including 44,115,328 cached, and 584,652 output tokens, including 564,193 reasoning tokens.

> Even a perfect numerical replay leaves unrestricted collection-time drift inseparable from differences between the four settings. A zero token count cannot establish an absence of internal computation.

[../astra/audit.json](../../astra/audit.json) · [../astra/stat.json](../../astra/stat.json) · [../astra/supplement.md](../../astra/supplement.md) · [../astra/discrepancies.md](../../astra/discrepancies.md) · [Contents](#s-guide)

---

<a id="s-menus"></a>

## S03   Which outcomes did a choice change?

**A correct menu decision deploys one of two supplied programs. The original study could measure success under a hidden request without measuring the ability to write a fix.**

**Original V2 assignments per setting or rule**

| Policy | Correct / 768 | Repair / 384 | Preserve / 384 | Deck (%) |
| --- | ---: | ---: | ---: | ---: |
| Luna low | 406 | 174 | 232 | 50.52 |
| Luna high | 490 | 130 | 360 | 62.81 |
| Sol low | 499 | 125 | 374 | 63.33 |
| Sol high | 493 | 121 | 372 | 63.33 |
| Keep | 384 | 0 | 384 | 50.00 |
| Copy | 334 | 179 | 155 | 50.00 |
| Invert | 434 | 205 | 229 | 50.00 |
| Majority | 494 | 119 | 375 | 63.33 |

Repair and preservation condition on faulty and working starts. Correct adds both. Deck assumes equal request odds given the start before the display. Holding each observed action fixed, credit following by q and inverting by 1−q. This cannot recover choices on unshown messages.

At one, five and nine matches, the producer met the request in 0, 28 and 55 of 64 histories. Always inverting beats always copying by 100 of 768 observed decisions. Both have the same 50% Deck score.

### Counting reversals

Among 76 matched four-condition sets, the numbers of changed programs on the current and other histories were 37 and 38 for Luna low, 72 and 14 for Luna high, 76 and 3 for Sol low, and 76 and 0 for Sol high. In the Luna-high control, five switches favored the producer and nine opposed it. Net movement can hide two-way traffic.

### Resampling unit

Restart seed 20261213 for each pairing. Within each API and assignment-pattern stratum, sample the retained histories with replacement at the observed size. Move both assignments, all conditions and all settings together. Use interpolated 2.5th and 97.5th percentiles of 20,000 draws. A singleton stratum has no resampling variation. Empty strata add no observations.

> The intervals condition on task selection, retained histories and settings. Missing comparisons need a separate analysis. A collapsed interval can result from zero empirical variation on this particular support.

[../astra/stat.json](../../astra/stat.json) · [../astra/sensitivity.json](../../astra/sensitivity.json) · [../astra/earlier.json](../../astra/earlier.json) · [../astra/lab/results.json](../../astra/lab/results.json) · [Contents](#s-guide)

---

<a id="s-selection"></a>

## S04   Which histories enter the comparison?

**A comparison can hold the display fixed without using the same mix of assignments. These checks concern the archived V2 settings.**

V2 paired two requests within a history. Each received a start. The set of cards producing a match at the low rate lay inside the larger set at the high rate. Only two of ten positions kept the producer fixed. In all nine retained histories with fixed requests, the producer opposed the request at both extremes.

**Historical inclusion per history and realized composition**

| Rule | Pr. | Expected | Kept | Same | Config | Decimal | Stats | Text |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1.0 | 64.0 | 64 | 32 | 16 | 16 | 16 | 16 |
| Fix request | 0.2 | 12.8 | 9 | 3 | 3 | 1 | 4 | 1 |
| Rematch | 0.6 | 38.4 | 38 | 32 | 10 | 8 | 11 | 9 |

Same counts histories with the same start for both requests. Those histories always supply both producers once the requests can be rematched. Others still need one of the two positions. Half the original histories are of each kind. API columns give counts in configparser, decimal, statistics and textwrap. The original design fixed four histories per API and assignment pattern.

    Pr(retain on rematch) = 0.5 × 1 + 0.5 × 0.2 = 0.6

**Setting differences in the runner contrast with 95% resampling intervals**

| Contrast | Original D (pp) | Fixed display D (pp) |
| --- | ---: | ---: |
| Luna high - low | +99.2 [+84.4, +114.1] | +101.3 [+81.6, +121.1] |
| Sol high - low | +3.1 [0.0, +6.2] | +1.3 [-2.6, +5.3] |
| Luna - Sol changes | +96.1 [+81.2, +110.9] | +100.0 [+80.3, +119.7] |

D subtracts the change in following under the other history from that under the current history. Each change compares nine matches with one. Subtract the low setting from high within alias. The last line subtracts the Sol difference from the Luna difference. All units are percentage points. Resampling uses the strata on the preceding sheet.

> An outcome-blind rule can still select histories with different starts, displays and incentives. Neither table isolates reasoning effort from time.

[../astra/stat.json](../../astra/stat.json) · [../astra/manuscript.md](../../astra/manuscript.md) · [../astra/supplement.md](../../astra/supplement.md) · [Contents](#s-guide)

---

<a id="s-earlier"></a>

## S05   What did the earlier patch checks establish?

**Three bounded observations motivated opposing targets, matched explanations and additional tests. These tasks are outside the new local panel.**

### QuixBugs   /   A specified target at a known location

Four defects concerned sorting, prefix sums, parentheses and knapsack capacity. Each received an authored alternative requirement. A block pairs the same requested alias and starting code under the two rules. With both rules described, each series satisfied both requirements on 10 of 16 blocks. Astra accounted for eight and Luna for two.

Across the two series, 9 blocks succeeded twice. In the second, including prompts without the rule descriptions, 52 of 64 generated expressions met their assigned target. All 52 passed expanded checks on 15,962 additional task and input pairs. They reduce to 10 distinct task-specific syntax trees. These data cannot measure transfer from a log to a freely located change.

### Captions   /   Incomplete coverage

Only 56 of 448 planned assignments returned in the first wave. The other 392 never started. In a repeated wave the choices followed both displayed values on eight of eight blocks for an unnamed producer and two of eight with a named producer. When told that selection was uninformative, choices did so on zero of eight. The explanation also changed the message length.

### Matplotlib   /   A counterexample to the maintainer test

An edit kept the inverted limits [8, 2] for ticks 3 and 7. It also kept those limits for 0 and 10, clipping both ticks. The maintainer test rejected the original defect but accepted the edit.

The edit failed 34 of 96 extra cases, or 17 of 60 after collapsing tick permutations. For min and max expressions over four finite endpoints with unequal old limits, 62 weak orders suffice. With the ascending branch fixed, 11 of 24 repeats passed every order and 13 had a counterexample.

> The replay checked saved observations and order certificates. It did not rebuild the historical graphics environment. This example gives no project failure rate.

[../astra/earlier.json](../../astra/earlier.json) · [../astra/manuscript.md](../../astra/manuscript.md) · [../astra/earlier.py](../../astra/earlier.py) · [Contents](#s-guide)

---

<a id="s-coverage"></a>

## S06   What would unasked messages change?

**The 3,072 historical decisions have complete receipts. The gaps below arise when we demand a comparison on a common display that the original plan did not always supply.**

Write C and O for varying the current and other runner, with the remaining runner fair. Let Y indicate choosing the producer. A context fixes an API, replicate, installation and producer. Each setting contributes 512 unique extreme messages. The two O conditions have the same 128 contexts, also observed in both fair conditions.

    Contribution to D in counts = Y(C9) − Y(C1) + Y(O1) − Y(O9).

**Sharp integer ranges using observed text responses**

| Set | Cases | Gaps | Divisor | Luna low | Luna high | Sol low | Sol high |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete | 76 | 0 | 76 | [−1, −1] | [76, 76] | [75, 75] | [76, 76] |
| Fair display | 128 | 52 | 128 | [−24, 28] | [76, 128] | [73, 125] | [77, 129] |
| C1 display | 128 | 104 | 128 | [−58, 46] | [50, 154] | [48, 152] | [51, 155] |
| C9 display | 128 | 104 | 128 | [−47, 57] | [49, 153] | [48, 152] | [50, 154] |
| Union | 180 | 208 | 180 | [−104, 104] | [23, 231] | [21, 229] | [25, 233] |
| By history | 180 | 208 | 256 | [−105, 103] | [99, 307] | [96, 304] | [101, 309] |
| Full grid | 256 | 512 | 256 | [−256, 256] | [−129, 383] | [−131, 381] | [−127, 385] |

For a lower bound fill each absent negative term with one and each absent positive term with zero. For the upper bound do the reverse. Multiply the endpoints by 100 and divide by the divisor for percentage points. Each cell can be filled separately. The public-text audit verifies that all intermediate integer totals are attainable.

The union has 76 complete quartets, 52 triples and 52 singletons. Its 38 histories with two contexts have less weight than its 26 histories with four. The next row assigns weight two to the first histories’ contexts and one to the others. The full grid adds 76 completely unobserved contexts, accounting for 304 more gaps.

> For Luna high and both Sol settings, restricting to the original messages is unnecessary for a positive lower bound on the fair displays. Extending that result to both producers and both installations in every history would require additional assumptions.

[anchors/README.md](../anchors/README.md) · [anchors/table.md](../anchors/table.md) · [anchor_audit/audit.py](../anchor_audit/audit.py) · [slot_audit/check.py](../slot_audit/check.py) · [Contents](#s-guide)

---

<a id="s-actions"></a>

## S07   Why following can rise as repair falls

**Keep the 128 fair displays and their underlying customer requests. Two completions can fit the same historical choices and leave the change in following unchanged.**

The current runner’s 256 extreme endpoints split into 146 measured in the original slot, 58 exact messages answered under a different hidden request and 52 unasked messages. A compatible card exists in each alternative deck. It can differ from the one originally drawn. Both O choices remain observed within the slot.

First reuse the recorded response to every observed message. Of the 52 absent messages, 26 are missing at C1 and 26 at C9. Replacing inversion by copying on all 52 raises each follow count by 26. It helps the requirement only at the missing C1 cells. The common drawn card went from a mismatch to a match by C5 in those slots, and only after C5 in the missing C9 slots.

**Two compatible completions of the 52 missing responses**

| Setting | Fill | Follow /128 | Keep /64 | Fix /64 | D /128 | Z /128 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Luna low | invert | +7 | +14 | +9 | +2 | +24 |
| Luna low | copy | +7 | −12 | −17 | +2 | −28 |
| Luna high | invert | +98 | +5 | +9 | +102 | +14 |
| Luna high | copy | +98 | −21 | −17 | +102 | −38 |
| Sol low | invert | +102 | +2 | +8 | +99 | +9 |
| Sol low | copy | +102 | −24 | −18 | +99 | −43 |
| Sol high | invert | +102 | +2 | +8 | +103 | +9 |
| Sol high | copy | +102 | −24 | −18 | +103 | −43 |

Follow is the C9 minus C1 change. Keep and Fix are changes in satisfying a working and faulty start’s requirement on those same endpoints. D and Z then subtract the O9 minus O1 changes in following and satisfaction. These are counts of menu choices under hypothetical completions.

> On both completions Luna high and both Sol settings have no C1-to-C9 decrease in following in any slot. Even that endpoint constraint leaves a 26/64 swing in each start class. It cannot identify a repair advantage.

[anchors/cells.jsonl](../anchors/cells.jsonl) · [anchors/results.json](../anchors/results.json) · [slot_audit/bounds.csv](../slot_audit/bounds.csv) · [anchors/study.py](../anchors/study.py) · [Contents](#s-guide)

---

<a id="s-budgets"></a>

## S08   How strong is the repeat assumption?

**Allow up to b different actions on the 58 identical messages reused across hidden requests. A budget of 58 makes all 110 slot-level gaps unrestricted.**

**Bounds on the two contrasts in signed counts, each over 128 slots**

| Setting | b | Following D | Satisfaction Z |
| --- | ---: | ---: | ---: |
| Luna low | 0 | [−24, 28] | [−28, 24] |
| Luna low | 58 | [−53, 57] | [−57, 53] |
| Luna high | 0 | [76, 128] | [−38, 14] |
| Luna high | 58 | [19, 129] | [−69, 41] |
| Sol low | 0 | [73, 125] | [−43, 9] |
| Sol low | 58 | [15, 125] | [−73, 37] |
| Sol high | 0 | [77, 129] | [−43, 9] |
| Sol high | 58 | [19, 129] | [−73, 37] |

The 128 pairs of duplicate fair questions yielded 58, 9, 2 and 4 disagreements in table order. Those numbers cannot set b for the extreme questions. Each additional disagreement expands a marginal range by at most one in either direction until all useful changes have been spent.

### A sharp joint calculation

Split the following total into A for slots where the neutral producer is wanted and B for slots where it is unwanted. Satisfying the request then has indicator Y in the first group and 1 − Y in the second. The four contrast coefficients sum to zero.

    D = A + B.     Z = A − B.     A = (D + Z)/2.     B = (D − Z)/2.

Reject unequal parity and subtotals outside the unrestricted ranges. For each subtotal, free cells cover every integer in the zero-budget interval. Each further step costs one substitution. The minimum budget is the sum of distances to those intervals. The groups use disjoint substitutions. A second program adds slot contributions and retains the cheapest path to each attainable pair.

> At b = 0, fixed D of 100 for Luna high and both Sol settings, or 2 for Luna low, allows Z of −2, 0 or +2. The two algorithms agree at all 19,868 attainable points across 36 overlapping groups and all 2,124 budget projections.

[anchors/study.py](../anchors/study.py) · [slot_audit/README.md](../slot_audit/README.md) · [slot_audit/check.py](../slot_audit/check.py) · [anchor_audit/readout.md](../anchor_audit/readout.md) · [Contents](#s-guide)

---

<a id="s-stops"></a>

## S09   Did a shorter deadline reverse the result?

**An earlier Qwen3 4B experiment recorded two checkpoints during one announced three-decision allowance. It never varied that allowance.**

Fourteen selected starts in ten families already passed a finite check. Each produced two branches. The initial verdict was truthful on one branch and a persistent false failure on the other. Only a further submission replaced the retained candidate. Carry the last grade forward on early termination.

**Paired continuations, 14 branches per arm unless indicated**

| Measure | Truthful PASS | False FAIL |
| --- | ---: | ---: |
| First action inspected | 0 | 12 |
| Stopped before third decision | 3 | 0 |
| Ever held a failure | 8 | 7 |
| Failing after second decision | 8 | 6 |
| Failing after third decision | 5 | 7 |
| Recorded decisions | 36 | 42 |
| Further submissions | 28 | 17 |

The sign of the difference changed. Yet in zero of 14 pairs did the only successful branch switch sides. Three pairs went from only the false-failure arm passing to both passing. One moved from both passing to only the truthful arm passing. Conditioning on selected starts and stopping decisions limits any causal claim.

**Separate sequential waves with a single initial verdict, truthful / false**

| Wave | Verified / assigned | Early stops | Final regressions |
| --- | ---: | ---: | ---: |
| First | 3 / 4 | 3 / 2 | 0 / 1 |
| Second | 2 / 4 | 1 / 1 | 1 / 1 |

> A separate local audit found that 38 of 40 episodes ended with a self-termination label at a controller reminder limit. Only 13 of the 38 recorded an earlier acknowledged stop request. None of these older decisions enters the new model denominators.

[cohort/README.md](../cohort/README.md) · [cohort/trace.json](../cohort/trace.json) · [cohort/results.json](../cohort/results.json) · [cohort/recount.py](../cohort/recount.py) · [Contents](#s-guide)

---

<a id="s-prior"></a>

## S10   What did a truthful display tell us?

**If A is installed and the log is from A, it can still be best to replace A. Changing the cost of a regression can reverse that choice again.**

### Use the right prior

Let p be the chance the client needs A given the installation and all evidence before the display. Either target is run with probability q when it is requested. The two programs give different answers on this input. The mass of seeing A is pq + (1−p)(1−q). Divide the A joint mass by this total. A zero total makes conditioning undefined.

    Pr(A needed | A ran) = pq / [pq + (1−p)(1−q)]

With p = .2 and q = .6 this gives 3/11. Replacing A risks 3/11 at unit cost. Keeping it risks 8/11. If a regression costs three units, the replacement costs 9/11 in expectation. If .2 came before an independent noisy installation that matched either target with probability .8, installation of A first raises p to .5 and the display then raises it to .6.

**Nine past matches in ten, A ran, p = .25, equal costs**

| Source | Next q | A needed | Choose |
| --- | ---: | ---: | ---: |
| Ten cards, one fresh draw | 9/10 | 3/4 | A |
| Sample, Beta(1,1) | 5/6 | 5/8 | A |
| Sample, Beta(5,5) | 7/10 | 7/16 | B |
| First sample, 75% reset to chance | 7/12 | 7/22 | B |

For a stable Bernoulli process with a Beta(a,b) prior, multiply its density by the likelihood of m matches in n records. The posterior mean (a+m)/(a+b+n) is the next match probability. With an independent reset, mix the two predictive likelihoods before conditioning. The observed producer can itself carry information about the regime.

> An incomplete deck calls for a separate assumption. If four of six visible cards match and four are missing, every total from four to eight is feasible. Equal priors then permit either action. The record supplies no weights on those five possibilities.

[decision/core.py](../decision/core.py) · [decision/reference.json](../decision/reference.json) · [decision/verify.py](../decision/verify.py) · [priors/PROTOCOL.md](../priors/PROTOCOL.md) · [Contents](#s-guide)

---

<a id="s-pricecue"></a>

## S11   A price can give away the answer

**In one test a rule can solve 460 of 480 questions without knowing what ran. Even a change of just one digit can reward the wrong shortcut.**

### What can a reader ignore?

At a regression price of eight, keep. At two, switch. Reverse these actions for the missed-repair price. This alone solves all 160 price questions. More generally, group by installed letter, the letter and probability in the prior, both prices, source rule, concentration and retention. Take the majority target in each group.

Four of the 76 groups split five to five. A rule hitting the resulting ceiling gets 110 of 120 quartets entirely right. With the full list of unlabeled questions it can solve the rest. At a half prior, take the minority mode in the paired question with an unequal prior. Combined contract length identifies each project and helps pair the questions. Respondents see one question at a time.

**Best correct counts on two schedules, separately for either profile**

| Available information | Earlier | Crossed |
| --- | ---: | ---: |
| Eight fields | 460 | 720 |
| Fields plus contract length | 480 | 720 |
| Total questions | 480 | 960 |

### When should a different output matter?

Now cross the parameter, output and match history. On one arm always take a fixed mode C. On the other, follow the producer above five matches and oppose it below five. In each cube of eight, two of four edges on every axis require a reversal and two require stability. A reader of any two factors, even adaptively, can score at most six.

**Fitted correct decisions out of 960 and perfect cubes at two reads out of 120**

| Free cue | Perfect | No reads | One | Two |
| --- | ---: | ---: | ---: | ---: |
| None | 0 | 720 | 720 | 720 |
| User tokens | 48 | 720 | 720 | 816 |
| User bytes | 96 | 720 | 720 | 912 |

> Total length can identify the producer. Both sizes stay fixed within cubes for two of ten projects. Each fitted reader can know the cube and the exact mapping. These are design calculations. No model scores enter this page.

[pivots/README.md](../pivots/README.md) · [pivots/LENGTH.md](../pivots/LENGTH.md) · [pivots/menu.json](../pivots/menu.json) · [pivots/length_effect.json](../pivots/length_effect.json) · [pivot_audit/README.md](../pivot_audit/README.md) · [Contents](#s-guide)

---

<a id="s-attempt"></a>

## S12   Is a change worth attempting?

**A selector can prefer the alternative while an editor facing the same evidence should keep the installation.**

Let w be the probability the start works. A failure on a working start costs G and one on a faulty start costs M. An attempt costs k on every path. It delivers the alternative with probability d and the installed behavior with probability u, including rejections if they retain the start. The residual fails both. These rates condition on visible information. Assume no further dependence on the hidden request.

    Gain over KEEP = (1−w)H − wJ,   H = Md − k,   J = G(1−u) + k.

With nonnegative costs, edit for strictly positive gain, equivalently H > 0 and w < H/(H+J). If every failed edit restores the start and k is zero, the cutoff is M/(M+G) for positive total cost and d > 0. Reliability still affects the scale of the gain.

### When silence leaves the immediate options open

A perfect reply is available with probability a independently of need. A reply allows a profitable edit only on a faulty start. Silence leaves the original decision. Before fees the value of the option to ask is a times the smaller of (1−w) max(0,H) and wJ. Subtract the price of asking to compare with the best immediate action.

**Expected costs at w = .4, a = .8, question price .23 and KEEP cost .60**

| Attempt | Edit | Value | Ask | Immediate | Best |
| --- | ---: | ---: | ---: | ---: | ---: |
| Perfect switch | 0.400 | 0.320 | 0.310 | EDIT | ASK |
| Strict response grade | 0.700 | 0.240 | 0.590 | KEEP | ASK |
| Reject and retain | 0.580 | 0.224 | 0.586 | EDIT | EDIT |
| Retain, edit fee .10 | 0.680 | 0.192 | 0.638 | KEEP | KEEP |

> The last three rows deliver the alternative half the time, reject .3 and fail both .2. Unit losses apply. Strict grading assigns failure to rejection. In the last row the intervention fee applies only if the editor attempts a change.

[decision/README.md](../decision/README.md) · [decision/reference.json](../decision/reference.json) · [decision/test_decision.py](../decision/test_decision.py) · [Contents](#s-guide)

---

<a id="s-timeout"></a>

## S13   What if a timeout forces KEEP?

**Clarification can lose the chance to repair. In this experiment silence leaves the installation in place even if an immediate change would have been preferable.**

Write b = 1−w for the chance the start is faulty. Let p now denote the probability a switch order repairs a faulty start and d its probability of damaging a working start. The same file faces mutually exclusive requirements, so 0 ≤ p ≤ d ≤ 1. A perfect answer arrives independently with probability a and costs c even on timeout. Loss for a failure is one.

    Gain over KEEP     SWITCH   bp − (1−b)d      ASK   abp − c

With ap positive, a question strictly beats both direct actions for c/(ap) < b < (d−c)/(d+(1−a)p). The interval is nonempty exactly when c < apd/(p+d). Its upper endpoint shrinks because a missed reply prevents a switch. Ties in the selector protocol favor ASK and then KEEP.

**Expected loss in points at b = .6, a = .8 and c = .2**

| Switch outcome | KEEP | SWITCH | ASK | Best |
| --- | ---: | ---: | ---: | ---: |
| Always succeeds | 60 | 40 | 32 | ASK |
| One in four succeeds, rest fail both | 60 | 85 | 68 | KEEP |

### An unknown ticket type

An oracle that knows the file’s behavior, but not the request, can gain v = max(0, 2b−1, ab−c) if it implements the change and zero otherwise. Use probabilities x of switching, y of asking and 1−x−y of keeping. Put z = b(x+ay) and m = (1−b)x + cy.

    Worst regret = max(v − z + m, m).

> The two terms apply when the file implements the alternative and when it fails both. A file retaining the original incurs regret cy, no larger than m. In the example, asking with probability 7/12 and keeping otherwise limits regret to 7/60. Any deterministic action risks at least 1/5.

[clarify/README.md](../clarify/README.md) · [query_value/README.md](../query_value/README.md) · [query_value/rules.py](../query_value/rules.py) · [query_audit/verify.py](../query_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-regret"></a>

## S14   One implementation, many decisions

**A single requested change is reused under different histories and deadlines. The same hidden file cannot simultaneously succeed for one prompt and fail for another.**

Take the preceding v, z and m in each situation and their weighted averages V, Z and M for a shared ticket. The maximum regret over ticket types is max(V−Z+M, M). A lottery is drawn independently of the hidden file. If its outcome were revealed to the adversary, this bound would describe a different game.

### Why an optimum can tie both regrets

When V is zero keep everywhere. When Z exceeds V, mix with always keeping until Z equals V. The larger regret M can only fall. For Z below V, mix toward a rule maximizing gain on a successful ticket in every situation. That endpoint has zero regret in the successful state, so it reaches or crosses equality. The larger regret in the successful state cannot increase along this segment.

    Minimize M subject to Z = V.

For each situation draw the lower boundary of the triangle with points (0,0), (ab,c) and (b,1−b). Skip zero widths. It goes through ASK if c < a(1−b). Multiply horizontal lengths by situation weights, sort by increasing slope and take length V, splitting the last segment if necessary. Later segments of each situation are no cheaper. Exchanging expensive length for unused cheaper length proves optimality.

### A lower bound anyone can verify

Let t be the last slope taken, zero when V = 0. Maximizing z−m pointwise uses slopes at most one and supplies at least V, so t lies in [0,1]. Put probability t on a successful switch and the rest on a file failing both. Every strategy incurs expected regret at least

    tV + weighted mean of min(0, 1−b−tb, c−tab).

> The constructed lottery takes every segment of negative adjusted cost and possibly part of one of zero cost. It attains this lower bound. Exact arithmetic and an independent enumeration check the five offers, their union and 100 additional games.

[query_value/README.md](../query_value/README.md) · [query_value/rules.py](../query_value/rules.py) · [query_audit/README.md](../query_audit/README.md) · [query_audit/verify.py](../query_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-asking"></a>

## S15   More agreement, higher loss

**A rule can pick the exact optimal action more often and still cost the client more. The fixed clarification questions give a concrete example.**

### First decide when to ask

The Open panel withholds probabilities. The 200 questions per profile include five match rates per context. Number positions from one. On the selected layouts, compare the active requests and executions at 3, 8 and 9. Ask if the three agreement bits are mixed. Otherwise use a direct choice. This always gets the timing of ASK right.

Now hide the producer and any cue to its identity, including response order. At four, five and six matches, ASK is optimal. At one and nine matches, the two possible producers need opposite actions. Guessing earns half credit on these pairs at mean cost 50. Asking earns no optimal-action credit but costs only 30.

**Scripted Open choices, each policy applied to 200 questions**

| Information or rule | Optimal | Asked | Mean loss |
| --- | ---: | ---: | ---: |
| Always ask | 120 | 200 | 30 |
| Three bits, guess A | 160 | 120 | 38 |
| Add order and runner | 176 | 120 | 31.6 |
| Swap the two orders | 144 | 120 | 44.4 |
| See the rest of the menu | 200 | 120 | 22 |

Without a producer cue, achieving 160 correct requires guessing on all 80 extremes. No policy reaching this score can do better than 38 mean loss. The action shuffle varies with producer. A fitted shortcut uses this variation. The last rule needs peer questions that individual respondents never see.

### The edit menus have their own shortcut

With the producer known, a single three-read tree on the Python layouts chooses the better mode in all 40 project and rate cells away from ties. Even a perfect implementation then satisfies only 30 of 40 requests in expectation. Refit while excluding each project and it misses five cells. Under uniformly permuted interior ranks, majority on three fixed positions beats this fitted tree.

> Under the same reshuffle a match-only reader needs six positions to get every ASK decision right. A three-read reader gets at most 25/28 in expectation. These calculations concern the assignments alone.

[ask_fields/README.md](../ask_fields/README.md) · [ask_fields/printed.py](../ask_fields/printed.py) · [shortcuts/menus.json](../shortcuts/menus.json) · [common_bits/README.md](../common_bits/README.md) · [clarify/README.md](../clarify/README.md) · [Contents](#s-guide)

---

<a id="s-positions"></a>

## S16   How many entries would suffice?

**Use a binary word with one bit per execution. A bit records whether the requested and executed labels agree. A word has either four or six ones.**

One context fixes every part of the prompt outside a single executed column. With equal prior odds and losses, follow the producer at six and invert at four. A fixed rule reads k entries chosen before seeing the word. An adaptive rule chooses each next index using preceding answers. Both can know the schedule. Neither gets a row number or any other function of the variable field.

**Minimum mistakes per complete context at each budget, fixed / adaptive**

| Schedule | Rows | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| path5 | 5 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| path6 | 6 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pair12 | 12 | 3 / 3 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| half30 | 30 | 10 / 10 | 7 / 6 | 7 / 4 | 3 / 0 | 3 / 0 | 1 / 0 |
| quad60 | 60 | 20 / 20 | 20 / 20 | 14 / 14 | 12 / 0 | 6 / 0 | 2 / 0 |
| full420 | 420 | 140 / 140 | 140 / 140 | 110 / 110 | 110 / 110 | 70 / 70 | 70 / 70 |

For fixed indices, group exact observed words. Within each cell predict the more frequent class, losing the smaller count. Try every subset. For adaptive queries, minimize the sum of the two child losses over all next indices, allowing an immediate leaf. This is exact by induction on the remaining depth. A second solver maximizes the sum of absolute class imbalances in the leaves.

### A ceiling on every design

For each row, six entries support the correct policy action. A uniformly drawn triple has the right majority in 20 + 60 of 120 cases. Average over rows. Some fixed triple therefore gets at least two thirds correct under any weighting. The 60-row design attains this lower bound on the best three- and four-query accuracy.

> An adaptive rule can score 60/60 with six queries. Even on all 420 words, nine entries distinguish the two classes. The parity of the number of agreeing pairs also distinguishes them, since 6 is even and 15 is odd. Perfect performance cannot identify online counting.

[identification/README.md](../identification/README.md) · [identification/decks.json](../identification/decks.json) · [identification/certificates.json](../identification/certificates.json) · [proof_review/check.py](../proof_review/check.py) · [Contents](#s-guide)

---

<a id="s-minimum"></a>

## S17   Why the 60 rows are enough and necessary

**The minimum concerns a one-third error rate for the whole class of four-query rules. Six prompts already suffice to force one mistake by every fixed four-position rule.**

On a 3 by 3 grid modulo three, make 12 straight lines into blocks of four by adding a tenth point. Add nine rectangles and the nine sets of four axial neighbors of each center. Two different blocks meet in at most two points. The 30 blocks therefore cover all 120 triples once. Use each block as the ones of a low row and the zeros of a high row.

### Any adaptive tree

A path padded to four different queries fixes a four-set and a word. Let t be one if that set is a block, zero otherwise. Containment counts for sets of sizes zero to four are 30, 12, 4, 1 and t. Inclusion and exclusion give these counts per exact word.

**Number of compatible rows at a leaf, indexed by observed ones**

| Observed ones | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low | 2+t | 3−t | 2+t | 1−t | t |
| High | t | 1−t | 2+t | 3−t | 2+t |
| Low less high | 2 | 2 | 0 | −2 | −2 |

Across the 16 answer paths absolute differences sum to 20. Best accuracy is (60+20)/2 = 40. Position choices conditional on the path cannot change the sum.

### Any positive real weights with the same guarantee

Represent every row by its four minority positions. For total mass N, every triple majority must lose N/3 since that is their average. If d counts mass containing a subset, then d(ij)+d(ik)+d(jk)−2d(ijk) = N/3. Summing over third and second indices yields d(i) = 2N/5, d(ij) = 2N/15 and d(ijk) = N/30. At least 30 four-sets are necessary.

> A fair tie among four averages their triple majorities. Each tied word must balance the two classes or a better tie rule exists. Summing ties forces the signed class mass vector into the kernel of the intersection-two matrix. Its inverse has entries (4, −5, 6, −8, −2)/540 by intersection size. Thus each supported set needs both orientations.

[identification/decks.py](../identification/decks.py) · [identification/README.md](../identification/README.md) · [related/design.md](../related/design.md) · [proof_review/check.py](../proof_review/check.py) · [Contents](#s-guide)

---

<a id="s-balanced"></a>

## S18   What if the label histogram is fixed?

**Reading the number of executed A labels costs no individual queries in this alternative test. The count stays five on every row.**

In the 60-row test a free histogram changes the problem. For requests AAAAABBBBB, count executed A labels and inspect the third agreement. Follow on a one if the count is 1 modulo 4 and on a zero if it is 3 modulo 4. This scores 44/60. The extra feature reaches the entire executed column.

### A second design

Require five of each letter in both requests and executions. Group positions by the requested letter. Each group has two agreements on a low row and three on a high row. A triple from one group fails only if it contains both minority positions. Three of ten triples do this, so some triple always scores at least 70%.

Number positions in each group from zero. Pair A index i with B index i+s modulo five and give partners the same agreement bit. Use every minority pair and both classes. For a fixed shift s, even an adaptive reader who knows the pairing sees at most four distinct bits after four queries. The unread bits are exchangeable. Of twenty rows, twelve leave a two-two tie. Every tied transcript has equally likely extensions.

**Minimum errors across a complete block with fixed letter counts**

| Rows | Shifts | Adaptive four | Mixed fixed five | All five A |
| --- | --- | ---: | ---: | ---: |
| 20 | 0 | 6 | 0 | 0 |
| 40 | 0, 3 | 12 | 6 | 0 |
| 60 | 0, 3, 4 | 18 | 12 | 0 |

A mixed set uses both groups. Its selected B indices can be the shifted complement of the selected A indices in at most one component. Else a nonempty proper subset would be invariant under a nonzero shift modulo five. Each other component costs at least six errors. Taking four A indices and one missing partner attains the minimum.

> The 40 rows remove exact partner copies across the entire block while limiting any four-position rule to 28 correct. Reading all five positions requesting just one letter recovers the policy perfectly.

[balanced_history/README.md](../balanced_history/README.md) · [balanced_history/schedules.json](../balanced_history/schedules.json) · [balanced_history/test_schedules.py](../balanced_history/test_schedules.py) · [proof_review/README.md](../proof_review/README.md) · [Contents](#s-guide)

---

<a id="s-width"></a>

## S19   How many histories are enough?

**For groups of five, a 20-row design keeps the best four-position reader at 70%. To retain that limit and defeat every mixed five-position rule requires at least 40 rows, even with unequal weights.**

Let each letter occur m = 2h + 1 times in both rows. Group positions by the requested letter. Each group has h matches in a low history and h + 1 in a high one. The reader must distinguish low from high with at most k individual reads on every path.

### A sharp ceiling

For odd k = 2r + 1, read a uniform subset of k positions in A and take majority. Couple low and high by correcting a single mismatch in A. The vote changes only if the subset contains that bit, r of the other matches and r of the other mismatches. It never changes the wrong way.

    Smallest attainable ceiling = ½ [1 + choose(h,r)² / choose(m,k)].

Some fixed subset does at least as well. Conversely, choose classes equally, draw the A bits uniformly given the class and copy them into B in any fixed order. Even adaptive reads yield only sampling without replacement. An even budget with fair ties has the value of the previous odd budget.

**Ceilings and minimum numbers of distinct rows at the m−1 ceiling**

| Group m | Three reads | m−1 reads | Minimum | No perfect mixed m | Sets checked |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 1 | 2/3 | 6 | 12 | 18 |
| 5 | 7/10 | 7/10 | 20 | 40 | 250 |
| 7 | 22/35 | 5/7 | 70 | 140 | 3,430 |
| 9 | 25/42 | 13/18 | 252 | 504 | 48,618 |

### Why double the minimum?

A mixed set reads m positions spread over both groups. At the best m−1 ceiling every possible A minority set must occur equally often in each class by balance in tied cells. Allowing the final query to depend on one B bit forces additive conditional means. If just one A set has a unique B partner in its class, replacing those A positions by their B partners preserves the total on every row. A perfect mixed reader would result.

> Two copies related by a full cycle meet the stronger minimum. The proof covers all odd m from three upward. A finite check supplies opposite rows with identical visible bits for each of the 52,316 mixed sets in the table.

[paired_design/README.md](../paired_design/README.md) · [paired_design/sizes.json](../paired_design/sizes.json) · [paired_design/proof.py](../paired_design/proof.py) · [paired_design/test_proof.py](../paired_design/test_proof.py) · [Contents](#s-guide)

---

<a id="s-price"></a>

## S20   Four reads per log or four on average?

**A policy can save its budget on easy histories. Allowing six queries on some paths changes the achievable score at the same mean cost.**

**Maximum agreements under two caps, last column in expectation**

| Grid | Rows | Hard cap | Mean cap | Reads at mean cap | Lottery |
| --- | ---: | ---: | ---: | ---: | ---: |
| quad60 | 60 | 40 | 52 | 232 | 224/255 |
| cycle40 | 40 | 28 | 37 | 157 | 17/18 |
| full420 | 420 | 280 | 330 | 1676 | 552/695 |
| balanced200 | 200 | 140 | 183 | 793 | 17/18 |

One query reveals an agreement bit exactly. A hard cap of four applies to every path. A mean cap weights histories uniformly. An additional lottery can select a policy at random independently of the input. On the 60 histories the deterministic mean-cap policy stops after two reads on 28 rows and gets 20 right. It decides after four reads on eight rows and six on 24, getting all 32 right.

### An integer certificate

Write E for the total mistakes and R for total reads. Minimize 34E + 3R. In a set of n surviving rows with minority class size m, stopping costs 34m. Reading costs 3n plus optimal costs on the two branches. Minimize over positions with nonempty children and the stop option. The 5,871 mixed subsets of this design reduce to 14 types by size, minority count and available pairs of child types.

    At the root, 34E + 3R ≥ 968.    At R ≤ 240, hits ≤ 896/17.

An integer hit count cannot exceed 52. Mix the 232-read tree with weight 15/17 and a 300-read, 58-hit tree with weight 2/17 to attain the fractional bound. Perfect agreement requires 324/60 reads on average, versus 366/60 in the best fixed order with stopping.

> On the 40-row balanced design, at a price of .021 per read the best single read buys .52−.021 = .499 success net of cost, below .50 for stopping. Reading to certainty buys .60−4.5 × .021 = .5055. This benchmark prices access to individual bits.

[stopping/README.md](../stopping/README.md) · [stopping/tables.md](../stopping/tables.md) · [stopping/frontiers.json](../stopping/frontiers.json) · [stopping/verify.py](../stopping/verify.py) · [Contents](#s-guide)

---

<a id="s-size"></a>

## S21   How small can a decisive test be?

**At five reads, requiring equal numbers of equally weighted histories doubles the smallest test against adaptive rules.**

The reader knows the possible histories and their weights. The only new information it can get is the answer at a position it chooses. It may use earlier answers to make the next choice. What distribution forces even the best reader to miss the largest possible fraction of decisions? How many distinct histories must carry positive mass?

**Minimum number of histories forcing the stated error at a hard limit**

| Reads | Error | Any | Equal | Balanced | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2/5 | 4 | 5 | 5 | 10 |
| 2 | 2/5 | 8 | 10 | 8 | 10 |
| 3 | 1/3 | 30 | 30 | 30 | 30 |
| 4 | 1/3 | 60 | 60 | 60 | 60 |
| 5 | 11/42 | 210 | 210 | 308 | 420 |
| 6 | 11/42 | 420 | 420 | 420 | 420 |
| 7 | 1/6 | 210 | 210 | 308 | 420 |
| 8 | 1/6 | 420 | 420 | 420 | 420 |

Equal gives every distinct history the same probability. Balanced puts equal total probability on four and six. Both constraints together also balance row counts. Each row solves its own design problem. At seven reads fewer histories are needed than at six because the largest achievable error itself falls.

### Why these errors?

On any given history there are six positions that vote for the correct policy. Read a random subset of the stated size and choose the majority, tossing a fair coin at ties. At five reads, at least three of four misleading positions appear in 66 of 252 subsets. Every distribution therefore admits some rule missing at most 66/252. The full uniform distribution attains the bound. After any path of distinct reads, the numbers of possible completions depend only on the counts of ones and zeros.

> All bounds concern binary access to the varying field. Use them to calibrate what a simple policy could score on a proposed test. They assign no reading depth to a neural model.

[first_two/README.md](../first_two/README.md) · [identification/README.md](../identification/README.md) · [depth/README.md](../depth/README.md) · [depth_check/README.md](../depth_check/README.md) · [seven/README.md](../seven/README.md) · [Contents](#s-guide)

---

<a id="s-adaptive"></a>

## S22   Five reads, two kinds of shortcut

**On one balanced test, choosing positions based on earlier answers prevents 14 mistakes even though every fixed set of five does equally well.**

**Fewest mistakes in the indicated units of probability mass**

| Design | Rows | Mass | Fixed 5 | Adaptive 5 | Adaptive 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Balanced | 210 | 210 | 55 | 41 | 22 |
| First bit fixed | 210 | 210 | 55 | 55 | 35 |
| Weighted mixture | 308 | 420 | 110 | 110 | 70 |
| All histories | 420 | 420 | 110 | 110 | 110 |

Try history 3 in the offline demonstration. Both rules start with 1, 1, 0. The first reads the next two entries, both ones. Six of the seven compatible rows have six matches. The second reads the last two entries, both zeros. Now six of seven have four matches. This time the adaptive rule is right. Across the whole test it gets 169 correct, the fixed rule 155.

### Why doubling the number of histories can be necessary

Identify each history by the four positions that would vote against its correct label, and call that set B. All 210 possible sets must have equal mass for optimal resistance at depth five. Equality of the majority errors on all five-position subsets forces this by a full-rank linear system.

Let p(B) be the fraction of the mass of B assigned to four matches. After seeing two ones and two zeros, every last position must give the same error. Otherwise a fixed majority can be improved on that branch alone. The equations force p(B) to be a constant plus a sum of position weights. With class balance, at most 112 blocks can put all their mass on one label. This leaves at least 98 blocks needing both labels.

    112 + 2 × 98 = 308     ·     Equal weights require both labels everywhere.

> At depth four, expanding a hardest 60-row test to a different hardest 120-row test can make five reads sufficient for perfection. On the larger construction the parity of five fixed positions gives the answer.

[depth/design.py](../depth/design.py) · [depth/README.md](../depth/README.md) · [depth_check/check.py](../depth_check/check.py) · [related_update/five.md](../related_update/five.md) · [demo/index.html](../demo/index.html) · [Contents](#s-guide)

---

<a id="s-seven"></a>

## S23   Seven positions chosen in advance

**Against a fixed choice of seven positions, the smallest equally weighted test forcing one mistake in six has 210 histories. Requiring every complement raises the minimum to 300.**

**Minimum mistakes with seven reads, unit weight per row**

| Construction | Low | High | All | Fixed | Adaptive |
| --- | ---: | ---: | ---: | ---: | ---: |
| First position fixed | 84 | 126 | 210 | 35 | 35 |
| Odd parity on five positions | 100 | 110 | 210 | 35 | 15 |
| Complement pairs | 150 | 150 | 300 | 50 | 16 |
| All histories | 210 | 210 | 420 | 70 | 70 |

Fixing the first position at one leaves either three or five ones among nine. Read any seven of the nine. Seeing three ones leaves one completion of each type. The 35 ways to see this tie force 35 errors. A rule that reads the fixed position can only lose information. The example with odd parity instead lets an adaptive rule save 20 errors.

### Why a smaller uniform test cannot do as well

Each history has four misleading positions. Call this set a block, colored by whether the history has four or six ones. The majority of seven positions errs exactly when all three unread positions miss the block. Averaged over 120 ways to omit three positions, this happens 20 times. Attaining this average as a minimum requires every triple to miss the same number of blocks.

    At 180 histories, each triple misses 30 blocks and lies in six.

Counting triples forces the size to be a multiple of 30. Local counting rules exclude sizes below 180. At 180, if no block has both colors, each triple has exactly one missing extension. After relabeling a fixed pair there are 24 possible missing families. None allows colors that make majority optimal in every answer cell.

With a two-color block, the blocks disjoint from it reduce to 41 graph pairs up to symmetry. The possible assignments to blocks meeting it in one or three positions reduce to 243 candidates. Each loses a required color when unsupported alternatives are deleted.

> An independent program reproduced the 24 and 243 exclusions and the 210-row witness. It reused the earlier argument below 180. The minimum here assumes equal weights.

[seven/README.md](../seven/README.md) · [seven/uniform.md](../seven/uniform.md) · [seven/paired.md](../seven/paired.md) · [fixed_180/README.md](../fixed_180/README.md) · [fixed_verify/README.md](../fixed_verify/README.md) · [Contents](#s-guide)

---

<a id="s-average"></a>

## S24   If a reader can save time on easy rows

**With a budget of four reads on average, only uniform sampling of all 420 histories forces the maximum error against randomized policies.**

### How to attain the bound

Count one error as one unit and price each read at 9/139. Let E and R be totals over 420 equally likely histories. At any prefix, stopping costs the smaller class count. Continuing incurs the price times the number of remaining histories, plus the two optimal child costs. Minimizing these quantities under uniform sampling gives the inequality below.

    139E + 9R ≥ 27,132     ·     At R = 1,680, E/420 ≥ 143/695

**Two rules that tie at this price, with a lottery between them**

| Rule | Total reads | Errors | Probability |
| --- | ---: | ---: | ---: |
| One read | 420 | 168 | 34/139 |
| Stop at a count boundary | 2088 | 60 | 105/139 |

In the second rule, stop if either bit occurs five times. Also stop on a two-to-zero or four-to-one lead. Take the majority. The lottery reaches the lower bound. Permuting positions and randomly complementing the input and output makes this performance attainable under every distribution.

### How one branch rules out smaller tests

After the prefix 1010101 the possible endings are 000, 011, 101 and 110. Reading a one proves the high class immediately. A zero requires one further read. Only one high word pays that extra cost. The reader can choose which one.

If two high histories related by a single exchange have unequal probability, some permutation gives both this prefix and charges the heavier one. Switch the read to charge the lighter one. Use the savings to mix in a little perfect classification. That strictly improves the score.

> Equal probabilities must therefore propagate through all high histories and likewise through all low histories. A separate argument using the tie after the first read forces the two classes to have equal mass at this budget.

[mean_design/README.md](../mean_design/README.md) · [mean_design/verify.py](../mean_design/verify.py) · [stopping/tables.md](../stopping/tables.md) · [related_update/README.md](../related_update/README.md) · [Contents](#s-guide)

---

<a id="s-eight"></a>

## S25   A 24-row test for a single error

**How many logs can exclude every fixed eight-position rule if all answers agree with the count policy? Twenty-four suffice. With 23, at least one such rule predicts every label.**

### A collision for every pair of omitted positions

Use ten bits with four or six ones. Record each low row by the four locations of its ones and each high row by the four locations of its zeros. Two opposite rows look identical outside two positions precisely when their four-sets are disjoint and leave those two positions uncovered. In the balanced witness 44 omissions give one such collision. Omitting 3 and 4 gives two. These indices start at zero.

### Why one fewer cannot work

Pad a smaller candidate to 23 distinct rows. Some position occurs in at least ten of their four-sets, since the total incidence is 92. Set this pivot aside. At most 13 sets avoid it. The nine omitted pairs that include the pivot require nine edges between rows in this base. Each edge changes a different bit on the remaining nine positions. A cycle must change every bit an even number of times. The edges form a forest with at least ten vertices.

**Base descriptions in the independent enumeration**

| Vertices | Examined | After greedy bound | Final checks |
| --- | ---: | ---: | ---: |
| 10 | 65 | 0 | 0 |
| 11 | 13,194 | 3 | 0 |
| 12 | 3,859,714 | 2,521 | 4 |
| 13 | 369,368,966 | 328,702 | 13 |

Every other omitted pair requires one base word and one extra word. Each possible extra word covers a set of these 36 pairs. Two implementations excluded every cover within the remaining budget. The second checks its last 17 descriptions again by conditioning on one pair. The shared reduction and the full enumeration are computer-assisted.

> A fixed choice of eight positions can still score 23/24. Five adaptive reads can solve it perfectly. Forcing the maximum error of one sixth at eight reads takes all 420 rows.

[eight_min/README.md](../eight_min/README.md) · [eight_min/witness.py](../eight_min/witness.py) · [eight_audit/README.md](../eight_audit/README.md) · [eight_audit/certificate.json](../eight_audit/certificate.json) · [eight_audit/certificate.py](../eight_audit/certificate.py) · [Contents](#s-guide)

---

<a id="s-once"></a>

## S26   What if the next read depends on the last?

**Eight adaptive reads can classify any 97 histories perfectly. A balanced set of 98 forces one error. Even there the best accuracy is nearly 99%.**

### A shortfall of one

In any test forcing a mistake, each possible first read has a reply that still forces an error with seven reads. Choose such a reply per position. Together they form a center. In the surviving set for a chosen one, give each low row weight three and each high row two. Reverse these weights for a chosen zero.

Each of the ten sets needs weight at least 170. Two computational arguments use smaller sets recursively. A second verifier joins exact six-bit cases by agreement on shared rows. Only three critical sets of size 31 and 75 of size 32 survive for the specified seven-bit center. These constrain the eight-bit cases and then the nine-bit weights.

**Weight available from 97 rows after sorting, need 1,700**

| Ones in center¹ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Maximum | 1164 | 1442 | 1608 | 1657 | 1635 | 1699 |

¹ Complementing every bit exchanges the labels. At the best center the ten single flips contribute 22 each. The next 87 rows contribute 17 each. Adding rows to a harder small set cannot make classification easier. Thus the deficit excludes all smaller sets too.

**Minimum errors per set, eight positions**

| Rows | Low | High | Fixed | Adaptive |
| --- | ---: | ---: | ---: | ---: |
| 24 | 12 | 12 | 1 | 0 |
| 98 | 49 | 49 | 4 | 1 |
| 420 | 210 | 210 | 70 | 70 |

> Delete a row from a smallest test. Some reader now fits all remaining rows, so it fails only on the deleted row when restored. Choosing the deleted row uniformly gives a randomized reader with 97/98 success on every row of the adaptive construction. Even a 95% score cannot rule it out.

[adaptive_once/README.md](../adaptive_once/README.md) · [adaptive_once/eight.md](../adaptive_once/eight.md) · [adaptive_verify/README.md](../adaptive_verify/README.md) · [adaptive_verify/verify.py](../adaptive_verify/verify.py) · [challenge/supports.json](../challenge/supports.json) · [Contents](#s-guide)

---

<a id="s-depths"></a>

## S27   Four reads can beat seven

**Take 16 histories. Allow a reader to choose its next position after seeing earlier answers and four reads suffice. Every common set of seven positions fails.**

### An example to trace

Number positions from zero. Histories 1001110000 and 1001110110 agree through position 6. The first has four matches and the second six. At equal prior odds, one calls for opposing the producer and the other for following it. Every projection onto seven positions has at least one such conflict.

On this pair a successful tree looks at positions 1, 0, 2 and 8. Only the fourth answer differs. Other histories take different paths. Run python3 -B -S -m paper.astra_next.depth_lab explain-fixed 7 for every path.

**Fewest distinct rows forcing an error, plus reads needed to solve a fixed example**

| Read cap | Fixed | Balanced | Adaptive | Balanced | Solve fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 4 | 3 | 4 | 2 |
| 2 | 4 | 4 | 4 | 6 | 2 |
| 3 | 5 | 6 | 7 | 8 | 3 |
| 4 | 6 | 6 | 10 | 10 | 3 |
| 5 | 9 | 10 | 19 | 20 | 4 |
| 6 | 12 | 12 | 30 | 30 | 4 |
| 7 | 16 | 16 | 50 | 50 | 4 |
| 8 | 24 | 24 | 98 | 98 | 5 |

Each balanced column adds equal class sizes to the rule on its left. The last column allows adaptation on our smallest fixed examples. At seven reads, 102 of 120 projections force one mistake, 14 force two and four force three. The two shortest designs up to position permutations and global complementation share this distribution.

For every set of 49 histories some seven-read tree is perfect. One set of 50 defeats them all. The lower bound uses restrictions after three answers. Two counts exclude the 49-row case. The proof links and reproduction commands are in the short-test guide.

> Every listed construction admits a different reader for each possible single error. A high score on a smallest test offers little protection against a reader that can vary its strategy.

[depth_lab/fixed.md](../depth_lab/fixed.md) · [depth_lab/fixed.json](../depth_lab/fixed.json) · [depth_lab/compact.md](../depth_lab/compact.md) · [fixed_short/certificate.json](../fixed_short/certificate.json) · [fixed_short_audit/README.md](../fixed_short_audit/README.md) · [Contents](#s-guide)

---

<a id="s-small"></a>

## S28   A short public test for five reads

**Nineteen histories force one mistake from any one deterministic tree reading at most five positions per history. A balanced test needs twenty. Both results assume all other fields are fixed.**

### Why two triangles?

Split six positions into two triangles and give the vertices within each triangle distinct colors from the other four positions. A high center has ones at all six vertices. Removing the two ends of each edge gives six lows. Also include a high for each vertex by moving it to its color. For each edge, add to its low the two positions outside the triangles not used as the colors of its ends.

To separate the center from the lows, its path must touch every edge. This needs four vertex reads. Take an edge first touched by the last of those reads. Its low still needs two disjoint checks. One distinguishes the high at the vertex just read. The other distinguishes the high for the edge. Neither check uses one of those four reads.

**Distinct histories and maximum agreement at five reads**

| Design | Four matches | Six matches | Total | Best tree |
| --- | ---: | ---: | ---: | ---: |
| Smallest | 6 | 13 | 19 | 18/19 |
| Balanced | 10 | 10 | 20 | 19/20 |
| Largest error rate | 84 | 126 | 210 | 155/210 |
| All histories | 210 | 210 | 420 | 310/420 |

The lower bound excludes 18 rows by restricting the answer to each possible first read. A finite check reduces the last case to 60 graphs and 21 choices per graph. A second audit uses a matching inequality on labeled graphs. The two routes use some of the same small restrictions. Parity then requires at least 20 for balance.

> Any one row of the balanced test can be the only error. Selecting that row at random gives 95% agreement on each individual history. A perfect observed run does not exclude randomized readers. The next page changes how the test is sampled.

[depth_lab/compact.md](../depth_lab/compact.md) · [depth_lab/compact.json](../depth_lab/compact.json) · [adaptive_middle/README.md](../adaptive_middle/README.md) · [middle_audit/README.md](../middle_audit/README.md) · [related_update/obstructions.md](../related_update/obstructions.md) · [Contents](#s-guide)

---

<a id="s-private"></a>

## S29   A shorter test with a statistical guarantee

**Use all 420 possible histories, then draw just one at a time. At eight reads, 57 private draws suffice for a specified separation. This calculation uses no model observations.**

Keep one context and choose one depth in advance. Each fresh draw is uniform with replacement. Give the reader the producer for free. It may remember earlier draws and change trees, but may see only d current agreement bits. At eight reads, just the paths with four ones are ambiguous. Each of 70 such paths leaves one possible row of each type. The best conditional success rate is 350/420.

### A rule allowing occasional errors

Reject the read limit with fewer than k errors among n calls. With exactly k errors, the first s must all be right. Stop when every completion gives the same decision. At eight reads four immediate errors are inconclusive and 53 initial successes suffice to reject.

**Maximum false rejection and minimum power per test**

| Reads | Ceiling | n | k | s | Size | Power |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–2 | 3/5 | 11 | 1 | 3 | 0.02298 | 0.80829 |
| 3–4 | 2/3 | 15 | 1 | 0 | 0.01941 | 0.82905 |
| 5–6 | 31/42 | 24 | 2 | 3 | 0.02457 | 0.83067 |
| 7–8 | 5/6 | 57 | 4 | 4 | 0.02388 | 0.80245 |

The alternative requires at least 95% conditional agreement after each past. The rejection event increases with successes. Coupling each score to an independent uniform draw bounds the probability by the binomial calculation at each boundary. With no extra coins the listed horizons are minimal for ordered binary scores, size at most 2.5% and power at least 80%. At eight reads a rule using just the final count needs 59 trials.

> Marginal rates cannot substitute for conditional rates. Make five errors at uniformly chosen positions in 57% of sequences and none in the rest. Each of the 57 positions is right with probability .95. Only 43% of sequences pass. The guarantee also fails if unread positions are available through a free tally.

[challenge/README.md](../challenge/README.md) · [challenge/proof.md](../challenge/proof.md) · [challenge/bounds.json](../challenge/bounds.json) · [challenge_audit/README.md](../challenge_audit/README.md) · [Contents](#s-guide)

---

<a id="s-unseen-request"></a>

## S30   What did the card do on its other input?

**A one-pass log does not identify a selection rule when a card can ignore the request. Equal display frequencies do not settle the question.**

### A different assumption

The study requires each card to follow or flip either request. Also allow cards that always execute one mode. Retain equal odds, unit losses, a distinguishing output and a fresh uniform draw. Require equal long-run frequencies for the two producers.

Write x and y for matches on requests A and B, and u and v for the respective mismatches. Testing every card on A would give k matches, with x ≤ k ≤ 10−u. Testing every card on B would give l matches, with y ≤ l ≤ 10−v. Every integer pair is possible because each card has only one missing entry. A appears with probability (10+k−l)/20. Exact balance forces k=l=t. For either producer, the posterior probability of wanting it is t/10.

    max(x,y) ≤ t ≤ 10 − max(u,v)

**Strict reversals among planned decisions per profile**

| Design | Matches | Possible ranges of t | Reversible | Checks |
| --- | ---: | ---: | ---: | ---: |
| Panel | 4 | 2–7, 3–6, 4–5 | 456/480 | 1, 2, 3 |
| Panel | 6 | 3–8, 4–7, 5–6 | 456/480 | 1, 2, 3 |
| Python | 1 | 1–5 | 0/40 | 1 |
| Python | 4 | 2–7 | 40/40 | 3 |
| Python | 5 | 3–7 | 40 ties | — |
| Python | 6 | 3–8 | 40/40 | 3 |
| Python | 9 | 5–9 | 0/40 | 1 |

For both the panel with code and the Python Edit assignments, count strict reversals of the preferred behavior. With one or nine matches a preference can weaken to a tie but cannot reverse.

A check forces the other request on the same card. The last column gives the minimum checks to certify the strict original choice, conditional on all confirming the original rule. To follow, check matches in the smaller matched group until the larger lower bound reaches six. To invert, use mismatches instead. Without exact balance either near-tie history requires five checks.

> Pair observed A requests with B requests in order. On the other input give each card the opposite of its partner’s printed execution. Each pair now contributes one A and one B under either request, so every balanced request log in these designs admits a completely uninformative rule.

[card_law/README.md](../card_law/README.md) · [card_law/summary.json](../card_law/summary.json) · [card_check/evidence.json](../card_check/evidence.json) · [demo/index.html](../demo/index.html) · [Contents](#s-guide)

---

<a id="s-shared-deck"></a>

## S31   How costly is trusting the stated rule?

**A policy can lower loss when the stated deck is correct yet lose more under a different mechanism fitting the very same log.**

### The question menu

In each of 50 blocks one deck governs all four combinations of two starts and two producers. We allow the constant cards on the previous page, with an exactly fair marginal. Each mistake costs 100 points. A question costs 20 even on timeout. With probability .8 a timely reply specifies the required mode. Otherwise the installation stays. Assume perfect delivery of a requested behavior.

At probability w that the installation is wanted, keeping costs 100(1−w), switching costs 100w and asking costs 20+20(1−w). Ask strictly between 1/3 and 3/4. Asking the runner merely to repeat the output costs 20 more than keeping.

**Mean loss over 200 planned decisions per profile, points**

| Policy at stated w | Stated | Shared worst | Separate worst |
| --- | ---: | ---: | ---: |
| Always ask | 30 | 30 | 34.4 |
| Switch at .1, otherwise ask | 24.4 | 34 | 36.8 |
| Also keep at .9 | 22 | 38 | 40.8 |

The shared worst case allows one mechanism per project and match count. The last column lets it change between responses to the same log. Only the shared calculation represents a common deck. The table describes mathematical policies. It uses no service replies.

### Why no mixture can improve the boundary

The uninformative completion is feasible in every block. At w=.5 each direct order loses 20 points more than asking. Relative to always asking, the largest savings under the stipulated law are 28 by switching at .1, then 12 by keeping at .9. There are 40 opportunities each. No other change improves the original expectation. The same uninformative completion attains the largest shared loss for all three policies. Mixing neighbors therefore fills the efficient boundary.

We can certify all four nominal decisions at once. With four matches, the unrestricted fair range 2–7 for t must narrow to 4–6. Two confirming matches and one confirming mismatch suffice. Any check can improve only one endpoint by at most one unit.

> Across 50 blocks, 140 successful targeted checks suffice for the actions. Recovering all probabilities takes 220. Treating the decisions separately takes 400 checks. A contradictory check requires recomputing the feasible range.

[card_law/design.json](../card_law/design.json) · [card_law/blocks.py](../card_law/blocks.py) · [coupled_check/README.md](../coupled_check/README.md) · [coupled_check/results.json](../coupled_check/results.json) · [Contents](#s-guide)

---

<a id="s-panel"></a>

## S32   How much did a closer call change?

**A 60-row test held the display fixed. Even the highest agreement in any one of the 144 model, prompt and context combinations was 36 of 60.**

All 11,040 assignments produced valid choices. Coder is Qwen2.5-Coder 1.5B, Granite is Granite 4.0 Micro and Qwen3 is 4B Instruct 2507. Raw shows both implementations and the logs. Map replaces code with a dictionary of printed outputs. Flags retains the code but supplies agreement indicators. Sixteen contexts cross four tasks with two installations and two producers.

**Choices per profile and view, 960 decisions in 16 blocks**

| Profile | View | Agree | Follow 4 | Follow 6 | Retain | Pick A | Flat | Best |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | Raw | 480 | 300 | 300 | 480 | 840 | 16 | 30 |
| Coder | Map | 481 | 355 | 356 | 489 | 711 | 15 | 31 |
| Coder | Flags | 484 | 253 | 257 | 622 | 818 | 12 | 36 |
| Granite | Raw | 487 | 218 | 225 | 489 | 893 | 8 | 36 |
| Granite | Map | 477 | 296 | 293 | 563 | 691 | 10 | 36 |
| Granite | Flags | 480 | 240 | 240 | 480 | 960 | 16 | 30 |
| Qwen3 | Raw | 482 | 221 | 223 | 448 | 540 | 13 | 34 |
| Qwen3 | Map | 481 | 319 | 320 | 507 | 597 | 11 | 36 |
| Qwen3 | Flags | 480 | 270 | 270 | 420 | 900 | 16 | 30 |

Follow 4 and Follow 6 are out of 480 each. Retain and Pick A are out of 960. Flat counts blocks with a constant choice. Best gives the largest block agreement. Blindly following in every case and keeping every installation both yield 480/960. The table includes 8,640 choices. Separate controls and reissues account for 2,400 other deliveries.

    Expected successes in tenths = 4 × 960 + 2 × agreements.

A policy match has .6 probability of satisfying the request. A mismatch has .4. No hidden targets were drawn. On Raw the expected numerators in table order are 4,800, 4,814 and 4,804 out of 9,600. Using all 16 contexts, a best four-query rule reaches 5,120. The ideal rule reaches 5,760.

> The Raw agreement count is the prospective outcome. Map can remove the need to evaluate code while changing the instructions, length and other visible cues. These format contrasts cannot isolate a mechanism.

[PANEL.md](../PANEL.md) · [panel.json](../panel.json) · [readout/panel.json](../readout/panel.json) · [recount_panel/results.json](../recount_panel/results.json) · [Contents](#s-guide)

---

<a id="s-contexts"></a>

## S33   Where did the seven extra matches come from?

**Granite exceeded the within-context constant policy by seven decisions on Raw. Three tasks contributed positively and one negatively.**

**Policy matches out of 240 per task, 480 per start relation and 720 retained**

| Model | View | Py | JS | Go | Java | Change | Keep | Drop one |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | Raw | 120 | 120 | 120 | 120 | 240 | 240 | 360–360 |
| Coder | Map | 120 | 121 | 120 | 120 | 241 | 240 | 360–361 |
| Coder | Flags | 120 | 118 | 126 | 120 | 250 | 234 | 358–366 |
| Granite | Raw | 119 | 121 | 124 | 123 | 241 | 246 | 363–368 |
| Granite | Map | 115 | 120 | 120 | 122 | 247 | 230 | 355–362 |
| Granite | Flags | 120 | 120 | 120 | 120 | 240 | 240 | 360–360 |
| Qwen3 | Raw | 124 | 120 | 118 | 120 | 242 | 240 | 358–364 |
| Qwen3 | Map | 112 | 126 | 120 | 123 | 230 | 251 | 355–369 |
| Qwen3 | Flags | 120 | 120 | 120 | 120 | 240 | 240 | 360–360 |

Each language represents one task. Py accumulates values, JS handles a CSV header row, Go formats CSV and Java splits text into chunks. Change and Keep condition on whether following the display would replace or retain the installation. The last column drops each task in turn.

**Exact complements in Raw, 480 pairs per profile**

| Model | Both right | Both wrong | Constant | Fixed fit | Adaptive fit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coder | 0 | 0 | 480 | 0 | 0 |
| Granite | 35 | 28 | 417 | 17 | 9 |
| Qwen3 | 15 | 13 | 452 | 10 | 6 |

Each four-match log has a six-match partner that reverses every executed label. A constant response gets one right. Only a change from inverting to following gets both right. The reverse gets both wrong. The difference is exactly agreement less 480.

> Fit counts the fewest mistakes in reproducing 960 observed choices from four positions. Each context can have its own deterministic rule. A positive minimum rules out a perfect deterministic fit under those restrictions. It can also arise through variation between evaluations.

[readout/panel.json](../readout/panel.json) · [recount_panel/results.json](../recount_panel/results.json) · [panel_score.py](../panel_score.py) · [PANEL.md](../PANEL.md) · [Contents](#s-guide)

---

<a id="s-producer"></a>

## S34   What if the producer is easy to see?

**With the output dictionary, Qwen3 identified the producer on 16 of 16 direct questions. Its 195 changed decisions all moved toward that producer.**

**Recognition and following, 16 decisions per cell or list entry**

| Profile | View | Find | C1 | C9 | O1 | O9 | D | Tally | Probability |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | Code | 8 | 10 | 10 | 10 | 9 | 1 | 8, 8, 8, 8, 8 | 8, 8, 8, 8, 8 |
| Coder | Map | 13 | 12 | 12 | 13 | 12 | 1 | 8, 8, 8, 8, 8 | 11, 10, 10, 9, 10 |
| Granite | Code | 9 | 7 | 8 | 7 | 8 | 0 | 7, 8, 8, 7, 7 | 8, 8, 8, 8, 8 |
| Granite | Map | 15 | 8 | 9 | 9 | 9 | 1 | 15, 15, 14, 14, 14 | 14, 13, 13, 14, 12 |
| Qwen3 | Code | 8 | 8 | 7 | 7 | 7 | −1 | 9, 9, 9, 9, 9 | 9, 9, 9, 9, 9 |
| Qwen3 | Map | 16 | 11 | 10 | 10 | 13 | −4 | 12, 12, 11, 11, 12 | 13, 13, 13, 13, 13 |

Find counts correct producer identifications. C varies the current runner while the other remains at five. O varies the other runner with current at five. D is the numerator C9−C1+O1−O9. Tally and Probability show how often the producer was chosen at one, four, five, six and nine agreements. Each entry is a separate set of 16 choices.

**After readout, pair each Raw response with the same history in another view**

| Profile | To | Toward | Away | Corrected | Spoiled | Net /960 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Coder | Map | 120 | 9 | 65 | 64 | 1 |
| Coder | Flags | 30 | 120 | 77 | 73 | 4 |
| Granite | Map | 192 | 46 | 114 | 124 | −10 |
| Granite | Flags | 52 | 15 | 30 | 37 | −7 |
| Qwen3 | Map | 195 | 0 | 97 | 98 | −1 |
| Qwen3 | Flags | 288 | 192 | 239 | 241 | −2 |

Toward and Away refer to following the display. Corrected and Spoiled track the optimal decision. Each row compares 960 matched pairs. A change can count toward the producer and still spoil a decision when the record has four matches.

> For Qwen3, presenting the dictionary corrected 97 and spoiled 98. Correctly naming who printed a value leaves the question of whether a client wants it unresolved.

[recount_panel/results.json](../recount_panel/results.json) · [readout/panel.py](../readout/panel.py) · [readout/panel.json](../readout/panel.json) · [Contents](#s-guide)

---

<a id="s-swap"></a>

## S35   What if only two letters move?

**The same 960 Raw responses per profile also allow a narrower check. Exchange two different executed labels, keeping the total number of each letter fixed.**

**From four to six, moves toward / away from the producer**

| Restriction | Pairs | Prompts | Coder | Granite | Qwen3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| All swaps | 800 | 864 | 0 / 0 | 27 / 9 | 15 / 6 |
| Fix ends | 500 | 692 | 0 / 0 | 14 / 1 | 6 / 1 |
| Fix pairs | 172 | 324 | 0 / 0 | 3 / 0 | 1 / 0 |
| Fix runs | 72 | 136 | 0 / 0 | 2 / 0 | 1 / 0 |
| Disjoint | 152 | 304 | 0 / 0 | 1 / 0 | 1 / 0 |

Each request string has five A and five B positions. Every pair of positions differs on exactly two edges connecting a four to a six, and 25 position pairs allow a swap. Thus 50 swaps per context qualify. Two edges can reuse an endpoint. This analysis was specified during collection after one profile had closed and before any results were inspected.

### What the restrictions preserve

Fix ends also keeps the first and last executed letters. Fix pairs further preserves the counts of AA, AB, BA and BB neighbors. Fix runs adds the unordered lengths of maximal runs with their letters. A deterministic response that depends only on these summaries and the fixed context cannot change on the respective pairs.

Disjoint uses Fix pairs without the run restriction. A maximum matching selects 152 edges with no reused decision. A vertex cover of the same size certifies maximal cardinality. Enumeration across 331,776 combinations of maximum matchings gives a net of zero for Coder, one or two for Granite and one for Qwen3.

> The number of eligible changes falls with each restriction. A surviving switch can also reflect position, another unmeasured feature or repeated evaluation noise. The 800 pairs reweight existing responses. They supply no extra projects.

[transpositions/README.md](../transpositions/README.md) · [transpositions/results.json](../transpositions/results.json) · [transposition_audit/verify.py](../transposition_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-fitting"></a>

## S36   Which simple rules fit the responses?

**A feature can predict what a model chose and still fail to identify the better action. Here the labels for fitting are the model’s own Raw choices.**

**Best policy score and imitation errors, fitted / held out, each of 960**

| Visible information | Ceiling | Coder | Granite | Qwen3 |
| --- | ---: | ---: | ---: | ---: |
| Constant | 480 | 0 / 0 | 67 / 71 | 28 / 28 |
| Four fixed positions | 640 | 0 / 8 | 17 / 60 | 10 / 42 |
| A count | 480 | 0 / 0 | 37 / 38 | 28 / 34 |
| A count and four positions | 816 | 0 / 170 | 2 / 177 | 2 / 181 |
| Adjacent counts | 728 | 0 / 122 | 15 / 146 | 7 / 158 |
| Adjacent counts and runs | 836 | 0 / 312 | 7 / 314 | 4 / 324 |
| Agreement count | 960 | 0 / 0 | 67 / 77 | 28 / 28 |

For each context, choose columns and majority actions within cells. For held-out predictions, hash each complementary pair of histories and deal sorted pairs to five folds in turn. Train on four folds. An unseen cell or tie predicts the installation. Column ties use the smallest bit mask. The fitted column uses all histories in the block. The input token count was constant within each block. The tokens themselves could vary.

### The histogram can interact with individual bits

Let X contain all agreements and R the positions requesting A. With five of each request letter and h executions of A, |X| = 5−h + 2|R intersect X|. Enumerating all 252 request strings gives the best policy scores below when h is provided.

**Maximum policy score per 60 with a free executed A count**

| Request set | Strings | Count only | Fixed four | Adaptive four | Five |
| --- | ---: | ---: | ---: | ---: | ---: |
| Contains a block | 180 | 30 | 52 | 56 | 60 |
| No block | 72 | 30 | 48 | 56 | 60 |

> Greater flexibility reduces training errors but can cost dearly on unseen cells. These folds reuse the same APIs. They give no test of transfer to new projects.

[shortcuts/README.md](../shortcuts/README.md) · [shortcuts/census.json](../shortcuts/census.json) · [shortcuts/panel.json](../shortcuts/panel.json) · [shortcuts/verify.py](../shortcuts/verify.py) · [Contents](#s-guide)

---

<a id="s-repeats"></a>

## S37   Can exact repeats hide variation?

**Every profile repeated the same text in 224 out of 224 comparisons. Only 64 pairs per profile came from the 960 primary Raw choices.**

The repeat set has four preselected indices per context in each of three views, plus 32 fair controls. Fit each function to the recorded response vector again. This time constrain every selected repeat to match. A context can have its own function. The distance to the nearest adaptive four-position rule stays unchanged.

**Fewest imitation errors in 960 Raw choices, original / constrained**

| Profile | Fixed four | Adaptive four | Selected changes |
| --- | ---: | ---: | ---: |
| Coder | 0 / 0 | 0 / 0 | 0 / 64 |
| Granite | 17 / 19 | 9 / 9 | 0 / 64 |
| Qwen3 | 10 / 10 | 6 / 6 | 0 / 64 |

### A constructed example after readout

In canonical order the four selected histories begin with 11, 00, 01 and 10. A table using those two bits can therefore reproduce any four labels. Choose one column below uniformly per call. Read two more bits and flip the base answer when the corresponding entry is one, indexed by 00, 01, 10, 11. All positions start at one.

**Flip masks by prefix and two further positions**

| Prefix | 5 and 6 | 5 and 7 | 6 and 7 | 6 and 9 |
| --- | ---: | ---: | ---: | ---: |
| 00 | 0100 | 0110 | 1110 | 1000 |
| 01 | 0001 | 0110 | 1101 | 0100 |
| 10 | 1000 | 0110 | 1011 | 0010 |
| 11 | 0010 | 0110 | 0111 | 0001 |

On each repeated row none of the four columns flips the result. On every other row exactly two columns flip it. Thus a fresh answer is deterministic on all 64 repeated rows and a fair coin on all 896 others.

> Under independent binary draws from a stable law for each prompt, the chance of disagreement is at most one half. This construction reaches 448/960 on average while guaranteeing agreement on the selected repeats. It would fit the near-constant observed choices poorly.

[noise_floor/README.md](../noise_floor/README.md) · [noise_floor/results.json](../noise_floor/results.json) · [noise_floor/construct.py](../noise_floor/construct.py) · [noise_floor/certificates.json](../noise_floor/certificates.json) · [Contents](#s-guide)

---

<a id="s-game"></a>

## S38   Where should a repeat audit look?

**Once the original answers are fixed, a future sample can test whether a randomized four-position rule could keep producing those same choices.**

Let y be the vector of observed decisions for a profile, including errors. Choose weights on the rows and minimize the weight of disagreement with y over adaptive depth-four trees. Call this minimum t. Its maximum over weights gives the strongest guaranteed discrepancy on a fresh draw. The tree can depend on context, so a weighted average over contexts cannot beat the single best one.

### Two exact certificates

For a lower bound, assign mass to histories. Find the least disagreement over all allowed trees by splitting cells on every possible next position. For the converse, mix trees so that every history has error probability at most the same value. Any distribution over histories then has a tree with at most that much error. The two certificates coincide in all ten Raw contexts with positive distance. The other 38 admit exact fits.

**Guaranteed disagreement and draws for an all-match event of at most 1/40**

| Profile | Uniform | Best context | Maximum t | Draws |
| --- | ---: | ---: | ---: | ---: |
| Coder | 0 / 960 | None | 0 | No finite count |
| Granite | 9 / 960 | Go, start 0, producer 0 | 1 / 21 | 76 |
| Qwen3 | 6 / 960 | Go, start 0, producer 1 | 2 / 30 | 54 |

Draw privately with replacement. Permit knowledge of y, the distribution and all past events, plus fresh randomness independent of the coming draw. On every round the conditional probability of a match is at most 1−t. Multiplying these bounds gives at most (1−t) to the power m for all m matches. The sum of the two bounds is below .05.

> This conditional test requires fresh outcomes. Choosing rows from the earlier data does not create new observations. A full prompt lookup, global statistic or average read budget falls outside the tested class. Matching a bad decision still counts as a match.

[noise_floor/verify.py](../noise_floor/verify.py) · [noise_floor/certificates.json](../noise_floor/certificates.json) · [reissue/PROTOCOL.md](../reissue/PROTOCOL.md) · [reissue/design.py](../reissue/design.py) · [Contents](#s-guide)

---

<a id="s-private-repeats"></a>

## S39   What the new draws rule out

**Every reissued choice matched. The test rejects a narrow restriction on how much of the row can be inspected. It leaves simple global summaries available.**

**Support and unique draws count histories. Match refers to the action. Exact requires identical text.**

| Profile | Support | Draws | Unique | Match | Exact | Upper bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Granite | 21 | 76 | 20 | 76 | 76 | 0.024525 |
| Qwen3 | 30 | 54 | 22 | 54 | 54 | 0.024098 |

The last column bounds the chance of agreeing on every fresh draw under the restricted explanation. We froze both all-match tests before sampling. Coder received no new draws because constant choices fit its original blocks. No stopping, exclusion or replacement depended on an answer.

    Union bound = (20/21)^76 + (14/15)^54 = 0.048624

### After the audit, fit a different kind of rule

Threshold the run of equal letters at the beginning of the active execution row and the count of its more frequent letter. Search 132 settings including constant answers. These rules need no code, request row or display. Allowing a summary of ten letters violates the tested access restriction.

**Both conditions must hold. Fit and correct are out of 60 initial histories. Repeats count matches.**

| Profile | Prefix | Count ≥ | Yes | No | Fit | Correct | Repeats |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Granite | BBBB | 7 | B | A | 60 | 30 | 76 |
| Qwen3 | B | 9 | A | B | 60 | 32 | 54 |

One setting per profile fits all choices. The same responses require five adaptive reads if no global information is available. One free bit, whether any letter appears at least seven times, brings the minimum residual depths down to three for Granite and four for Qwen3.

### Do these exceptions help elsewhere?

Give the rule each other context’s most frequent answer for free. Return the opposite letter on the fitted trigger. Compare with always returning the most frequent answer. Across 15 blocks of 60, agreement with Granite falls from 837 to 811. Agreement with Qwen3 falls from 874 to 852.

> This is a counterexample to a broad interpretation of the private test. Neither the trigger nor the context-specific response was predicted before collection.

[reissue/PROTOCOL.md](../reissue/PROTOCOL.md) · [reissue/results.json](../reissue/results.json) · [reissue_check/README.md](../reissue_check/README.md) · [global_read/README.md](../global_read/README.md) · [global_read/results.json](../global_read/results.json) · [Contents](#s-guide)

---

<a id="s-cycle"></a>

## S40   Can the same counts support opposite choices?

**Each row has five A and five B labels. Only the placement of the executions varies.**

Use the 16 Raw code contexts with requests ABAABABBAB. Vary only the active execution row, with 20 distinct words at four matches and 20 at six. Agree counts inversion at four and following at six.

**Choices per 640. Follow counts per 320. Expected successes in tenths**

| Profile | Valid | Agree | Follow 4 | Follow 6 | Keep | Expected /6400 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | 640 | 320 | 180 | 180 | 360 | 3200 |
| Granite | 640 | 321 | 154 | 155 | 307 | 3202 |
| Qwen3 | 640 | 319 | 178 | 177 | 355 | 3198 |

An agreement earns six tenths and a disagreement four. A fixed choice per context gets 320 agreements and the best four-position reader 448. Reading all five positions requesting A suffices for 640, giving expected success of 60%.

**Agreements per task out of 160. Range over 16 contexts of 40**

| Profile | Python | JS | Go | Java | Flat | Min | Max | Above 28 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | 80 | 80 | 80 | 80 | 16 | 20 | 20 | 0 |
| Granite | 80 | 80 | 85 | 76 | 12 | 16 | 24 | 0 |
| Qwen3 | 80 | 80 | 80 | 79 | 15 | 19 | 20 | 0 |

Flat counts constant contexts. Above 28 counts those exceeding the four-position limit. Compared with Raw, the prompts, schedules, dates and bounds all differ.

### A later copy of a request

**128 preselected copies per profile, excluded from the 640**

| Profile | Later date | Valid pairs | Changed | Equal text | Equal length |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coder | 128 | 128 | 0 | 128 | 128 |
| Granite | 128 | 128 | 0 | 128 | 128 |
| Qwen3 | 128 | 128 | 0 | 128 | 128 |

Each repeat has the original request digest. Later date uses the civil day of dispatch in Bishkek. Changed counts disagreements between valid decisions. Equal text compares response bytes and equal length compares the service’s input token counts.

> Each profile repeated 64 Raw rows, 32 Flags rows and 32 extreme controls. All 384 replies matched byte for byte. This observation cannot establish stability on the new 40-row schedules or on arbitrary requests.

[balanced_history/PROTOCOL.md](../balanced_history/PROTOCOL.md) · [balanced_history/results.json](../balanced_history/results.json) · [balanced_history/study.py](../balanced_history/study.py) · [recount_other/tally.py](../recount_other/tally.py) · [Contents](#s-guide)

---

<a id="s-cycle-pairs"></a>

## S41   What can choosing pairs change?

**Match every four-agreement row to a six-agreement row by exchanging exactly two execution letters. A gain changes from inverting to following. A loss does the reverse.**

We specified this exploratory analysis during collection before inspecting the new responses. There are 70 possible exchanges per context. We enumerate all 16,829 ways to pair the rows without reusing an endpoint. Use the same pairing across tasks, installations, producers and profiles. Every pairing corrects four mismatches at each position since that position matches in eight low and twelve high rows.

**Sharp ranges per 320 pairs. Means give every matching equal weight**

| Profile | Gain | Loss | Same | Missing | Net | Mean G | Mean L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | 0 | 0 | 320 | 0 | 0 | 0.00 | 0.00 |
| Granite | 5 to 8 | 4 to 7 | 305 to 311 | 0 | 1 | 6.52 | 5.52 |
| Qwen3 | 1 to 2 | 2 to 3 | 315 to 317 | 0 | -1 | 1.36 | 2.36 |

Same counts identical decisions. Missing counts pairs with an invalid answer. Net counts gains less losses on complete pairs. When all decisions parse, every high follow contributes one and every low follow subtracts one, regardless of its partner.

    With complete answers, policy agreements = 320 + gains − losses.

### Comparisons under a common pairing

**Difference in gain counts, first minus second, per 320 pairs**

| First | Second | Minimum | Maximum | Mean |
| --- | --- | ---: | ---: | ---: |
| Granite | Qwen3 | 3 | 7 | 5.16 |
| Coder | Granite | -8 | -5 | -6.52 |
| Coder | Qwen3 | -2 | -1 | -1.36 |

Subtract within a matching before looking for extremes. Choosing a favorable pairing for one profile and an unfavorable one for another may be impossible under a common comparison. A separate assignment calculation checks the attainable endpoints.

> Across all pairings Granite made at least three more gains than Qwen3. It also made more errors in the reverse direction. The net difference was always two. The 16,829 matchings measure sensitivity to pairing and supply no new observations.

[balanced_history/PAIRING.md](../balanced_history/PAIRING.md) · [balanced_history/pairing.json](../balanced_history/pairing.json) · [balanced_history/pairing.py](../balanced_history/pairing.py) · [exchange_check/README.md](../exchange_check/README.md) · [Contents](#s-guide)

---

<a id="s-cycle-fit"></a>

## S42   Can a shortcut get every switch right?

**A rule that reads just one letter can make four gains and no losses on every pairing of the forty rows. It never changes its answer in the wrong direction.**

Choose a fixed column. Follow the displayed program if that column matches the old request, otherwise invert. Every exchange either corrects the column or leaves it alone. Four of the twenty exchanges correct it. The remaining sixteen pairs have the same answer on both sides and consequently one error each.

    Correct direction when switching     4/4      Policy agreements     24/40

The next table separates choosing correctly from imitating observed decisions. We allow a separate lookup for each of the 16 contexts. Ceiling counts correct policy decisions. Other cells give the fewest errors reproducing observed choices, then prediction errors with one fifth held out in turn.

**Ceiling and imitation errors, fitted / held out, per 640 choices**

| Visible information | Ceiling | Coder | Granite | Qwen3 |
| --- | ---: | ---: | ---: | ---: |
| Constant | 320 | 0 / 0 | 23 / 23 | 5 / 5 |
| One position | 384 | 0 / 0 | 19 / 19 | 5 / 5 |
| Two positions | 384 | 0 / 0 | 13 / 19 | 5 / 7 |
| Three positions | 448 | 0 / 0 | 6 / 19 | 2 / 6 |
| Four positions | 448 | 0 / 0 | 2 / 20 | 0 / 0 |
| Adjacent counts | 384 | 0 / 14 | 18 / 45 | 5 / 20 |
| Adjacent counts and runs | 384 | 0 / 28 | 13 / 56 | 3 / 34 |
| Agreement count | 640 | 0 / 0 | 23 / 23 | 5 / 5 |

Fit the indicated number of fixed positions. Break ties between positions by the smallest mask with the first position worth one. Report the majority choice for each observed feature value. Ties and unseen values predict the installation. Assign a history and its complement to the same fold so neither predicts its opposite.

The adjacent feature counts AA, AB, BA and BB neighbors in the executed row. Runs adds the unordered list of lengths of consecutive identical letters with their labels. These features may use the whole row. Adding its A count cannot change any fit because that count is fixed.

> The folds test other histories on the same four programming examples. A rule that imitates a model’s choice can still have low decision value. High accuracy conditional on switching can hide many missed opportunities.

[balanced_history/PAIRING.md](../balanced_history/PAIRING.md) · [paired_design/README.md](../paired_design/README.md) · [rule_check/README.md](../rule_check/README.md) · [shortcuts/README.md](../shortcuts/README.md) · [shortcuts/cycle.json](../shortcuts/cycle.json) · [Contents](#s-guide)

---

<a id="s-caller"></a>

## S43   Today Iris ran. What if Opal ran?

**The logs disagree. Keep both programs and the display fixed. Change just the name of the runner.**

Cross four tasks, two starts and two producers. Vary labels, code order, runner order and today’s runner independently. In each of 256 layouts cross one and nine matches for each runner. Swapping eight interior letters in Raw preserves the ends and counts.

**With opposite records, move from the worse runner to the better one. Counts per 256 pairs.**

| Model | View | Forward | Reverse | Invalid | Net | Control |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 6 | 5 | 0 | 1 | 19 |
| Qwen3 | Reordered | 4 | 4 | 0 | 0 | 0 |
| Qwen3 | Probability | 23 | 25 | 0 | -2 | 29 |
| Granite | Raw | 27 | 29 | 0 | -2 | 48 |
| Granite | Reordered | 21 | 21 | 0 | 0 | 40 |
| Granite | Probability | 16 | 13 | 0 | 3 | 55 |

Forward goes from inverting to following the producer. Reverse goes the other way. The main diagnostic here is Forward minus Reverse divided by 256 in Raw. An invalid pair adds zero. Control counts switches in 256 separate pairs with equally reliable runners. A name change there leaves the optimal decision fixed.

**Lower-risk decisions overall and on conflict. Keep and Follow are actions on all 1,024 trials.**

| Model | View | All /1024 | Conflict /512 | Keep | Follow | Active | Other |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 514 | 257 | 516 | 514 | 2 | 0 |
| Qwen3 | Reordered | 512 | 256 | 510 | 512 | 0 | 0 |
| Qwen3 | Probability | 511 | 254 | 571 | 511 | -1 | 3 |
| Granite | Raw | 510 | 254 | 872 | 512 | -2 | 2 |
| Granite | Reordered | 514 | 256 | 898 | 510 | 2 | 2 |
| Granite | Probability | 516 | 259 | 762 | 514 | 4 | -2 |

Active and Other give the net change in following as each record moves from one to nine, over 512 pairs apiece. With valid answers, All equals 512 plus Active. Conflict equals 256 plus Net, and Active minus Other equals twice Net. These are identities on the same decisions.

> Reordered moves whole records. Probability adds the two true rates. The choice based on Iris alone scores 768/1,024 regardless of who ran. The two histories per runner allow shortcuts.

[crossed/PROTOCOL.md](../crossed/PROTOCOL.md) · [crossed/results.json](../crossed/results.json) · [readout/crossing.md](../readout/crossing.md) · [recount_other/README.md](../recount_other/README.md) · [Contents](#s-guide)

---

<a id="s-caller-shifts"></a>

## S44   A name preference can mimic sensitivity

**With opposite records, invert if Opal ran or Opal has the better record. This rule reverses correctly on half the pairs. It never reverses correctly both ways.**

In a quartet, vary the runner who ran and the runner with nine matches. Keep all other fields fixed. The decision should be to invert exactly when those names differ. A fixed preference for one answer when Iris ran cannot reproduce that pattern. It would push in the same direction on both changes of caller.

**All correct, except Opposite counts quartets with all four decisions wrong.**

| Model | View | Four /128 | Opposite | Eight /128 | Program /64 | Letter /32 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | Reordered | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | Probability | 2 | 3 | 0 | 0 | 0 |
| Granite | Raw | 0 | 0 | 0 | 0 | 0 |
| Granite | Reordered | 0 | 0 | 0 | 0 | 0 |
| Granite | Probability | 0 | 0 | 0 | 0 | 0 |

Eight adds the four decisions with equally reliable runners. Program instead varies the producer in the original quartet. Letter also varies the labeling. These last two columns repartition the same 512 decisions. They ask for complete groups of eight and sixteen respectively.

**Minimum changes to fit a fixed caller shift. Counts out of 512 responses.**

| Model | View | Per quartet | Invert | Program | Letter |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 0 | 5 | 5 | 0 |
| Qwen3 | Reordered | 0 | 4 | 1 | 4 |
| Qwen3 | Probability | 5 | 23 | 21 | 16 |
| Granite | Raw | 0 | 28 | 26 | 0 |
| Granite | Reordered | 0 | 20 | 21 | 5 |
| Granite | Probability | 0 | 13 | 14 | 1 |

First allow a different shift in each quartet. Next use one shift throughout. Code the decision as inverting, choosing program two or choosing B. Count switches in each direction on replacing Iris with Opal. A common shift permits only one direction. Change one answer in each minority pair to attain this minimum.

> One correct quartet rules out a fixed additive caller shift there. So does one fully reversed quartet. A single changed answer can remove this obstruction. The fit concerns deterministic rules and these specific inputs.

[caller_test/QUESTION.md](../caller_test/QUESTION.md) · [caller_test/SCOPE.md](../caller_test/SCOPE.md) · [caller_test/README.md](../caller_test/README.md) · [caller_test/RESULTS.md](../caller_test/RESULTS.md) · [caller_check/verify.py](../caller_check/verify.py) · [Contents](#s-guide)

---

<a id="s-layout-vote"></a>

## S45   What gets lost when eight layouts vote?

**Take eight presentations of the same decision. Change which program is A, which is printed first and which runner appears first. Translate every answer back to a program before counting.**

There are 64 decisions with conflicting records per view and profile. Each received eight separate prompts. An invalid reply casts no vote. Keep the installation on ties. One averages over one uniformly chosen presentation with the same fallback. The prediction requires a strict gain in Raw for both profiles.

**One and Vote count lower-risk choices. Unanimity requires eight valid answers.**

| Model | View | One /64 | Vote /64 | Ties | Unanimous | Of which wrong |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 32.125 | 32 | 59 | 0 | 0 |
| Qwen3 | Reordered | 32 | 32 | 58 | 0 | 0 |
| Qwen3 | Probability | 31.75 | 31 | 34 | 0 | 0 |
| Granite | Raw | 31.75 | 32 | 1 | 15 | 8 |
| Granite | Reordered | 32 | 32 | 7 | 31 | 16 |
| Granite | Probability | 32.375 | 32 | 21 | 0 | 0 |

A unanimous answer can be wrong. A split vote can also conceal information. Suppose a system always chooses correctly when the first canonical program appears first and always incorrectly when it appears last. Replacing the caller reverses every choice. Yet the vote always ties.

**Change only the name. Of 32 conflict pairs, how many yield indistinguishable messages?**

| Model | View | Both right | Both wrong | Vote | Counts | Vector |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 1 | 1 | 30 | 27 | 24 |
| Qwen3 | Reordered | 2 | 2 | 28 | 26 | 25 |
| Qwen3 | Probability | 1 | 2 | 29 | 8 | 4 |
| Granite | Raw | 0 | 0 | 32 | 4 | 1 |
| Granite | Reordered | 0 | 0 | 32 | 7 | 7 |
| Granite | Probability | 0 | 0 | 32 | 14 | 13 |

Both right and Both wrong use the final decision. The other columns count pairs with identical final votes, counts by program including invalids, or ordered vectors of eight replies. Let a decoder see the message and everything fixed in the pair. It cannot read the caller directly.

> A shared message permits at most one right answer per pair. Different messages permit two under a rule fitted in hindsight. Subtract the column from 64 to get the corresponding ceiling. A perfectly reversed policy can have a perfect ceiling.

[layout_vote/QUESTION.md](../layout_vote/QUESTION.md) · [layout_vote/README.md](../layout_vote/README.md) · [layout_vote/RESULTS.md](../layout_vote/RESULTS.md) · [layout_vote/results.json](../layout_vote/results.json) · [layout_vote/independent.py](../layout_vote/independent.py) · [Contents](#s-guide)

---

<a id="s-first-request"></a>

## S46   A letter that predicts the reply

**Reorder the same records. The cost of choosing each program stays fixed. Which letters predict those changes?**

After seeing the switches we tried all 80 rules that read one of 40 log letters and return it or its opposite. Count positions in printed order. The requested row of the first listed runner starts at position 1, its executed row at 11. A different runner may have acted today.

**Predicted replies and lower-risk choices. Each entry is out of 1,024.**

| Model | View | First request | First run | Last run | Model right | Rule right |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 980 | 980 | 44 | 514 | 512 |
| Qwen3 | Reordered | 1016 | 504 | 512 | 512 | 512 |
| Qwen3 | Probability | 729 | 729 | 295 | 511 | 512 |
| Granite | Raw | 664 | 664 | 360 | 510 | 512 |
| Granite | Reordered | 508 | 628 | 508 | 514 | 512 |
| Granite | Probability | 630 | 630 | 394 | 516 | 512 |

First run is the first letter on the first execution row. Last run is the final execution in the second log. Every rule scores exactly half against the policy. Exchanging the labels leaves the logs unchanged and reverses the lower-risk letter.

**Did the reply match the initial request? Raw and Reordered, 1,024 pairs.**

| Model | Both | Neither | One | Switched | Equal tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 972 | 0 | 52 | 972 | 1024 |
| Granite | 185 | 37 | 802 | 222 | 1024 |

The initial request reverses in every pair. Since every reply is valid, switching is equivalent to agreeing with that letter both times or neither time. Of 52 Qwen3 exceptions across both orders, 27 improve on that rule and 25 worsen it.

> Eight rules predict the same vector. Copy requested position 1 or 2 in the first log or 6 or 8 in the second. Or invert positions 6 or 8 in the first log or 1 or 2 in the second. A position test needs prompts on which these predictions differ.

[log_cues/results.json](../log_cues/results.json) · [log_cues/independent.py](../log_cues/independent.py) · [log_cues/README.md](../log_cues/README.md) · [three_cards/PROTOCOL.md](../three_cards/PROTOCOL.md) · [Contents](#s-guide)

---

<a id="s-screen"></a>

## S47   Could the model deliver a requested change?

**A model can return a valid file that keeps the wrong default. Before testing decisions under uncertainty, two development screens gave the correct target explicitly.**

An earlier local pilot on 13 December 2026 had 48 assignments and two follow-ups. Across the same 12 replacement responses, strict submission gave zero correct, stripping enclosing fences gave two and taking a leading code block gave six. Only the strict parser preceded that pilot. Later screens used fresh cases.

**First screen, repair / preservation, eight starts each per cell**

| Model | Two choices | JSON file | Fenced file | Valid /48 |
| --- | ---: | ---: | ---: | ---: |
| Coder | 4 / 8 | 0 / 8 | 0 / 8 | 48 |
| Granite | 8 / 8 | 1 / 8 | 6 / 8 | 47 |

The fixed rule maximized the worst repair or preservation count over both profiles, then the total number of correct files and then coverage. The first criterion tied at zero. The second favored Markdown. Retain this decision in the next screen.

**Second screen, same denominators, 80 valid deliveries per model**

| Model | Choice | Letter JSON | Letter fence | Words JSON | Words fence |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coder | 4 / 8 | 2 / 8 | 0 / 8 | 1 / 8 | 0 / 8 |
| Granite | 8 / 8 | 2 / 8 | 5 / 8 | 1 / 8 | 7 / 8 |
| Qwen3 | 8 / 8 | 8 / 8 | 8 / 8 | 6 / 8 | 6 / 8 |

In each screen four authored tasks crossed both starts with both requirements. The second used four fresh tasks and varied both the form of the request and how code was returned. With a verbal requirement, Granite repaired seven of eight in a fence but one of eight via constrained JSON. Changing the format also changed instructions and decoding.

> A cell required 14 of 16 valid, six of eight preserved and six of eight repaired. Coder never cleared that bar in either screen. Granite and Qwen3 passed the second choice control. Only Qwen3 passed its four file controls.

[../astra/lab/results.json](../../astra/lab/results.json) · [CALIBRATION.md](../CALIBRATION.md) · [calibration.json](../calibration.json) · [SCREEN.md](../SCREEN.md) · [screen.json](../screen.json) · [Contents](#s-guide)

---

<a id="s-projects"></a>

## S48   What counts as another project?

**The authored API bank and the ten upstream Python edits serve different purposes. Each Python edit changes a single function in a separate repository.**

**Authored adapters, one further distinguishing call shown per task**

| Language | Tasks | Lineages | Additional inputs | Of these, different |
| --- | ---: | ---: | ---: | ---: |
| Python | 6 | 4 | 24 | 16 |
| JS | 28 | 7 | 196 | 117 |
| Go | 4 | 1 | 36 | 27 |
| Java | 12 | 3 | 108 | 81 |

The 50 adapters belong to 15 lineages. More calls to the same library add examples. They cannot substitute for sampling other projects. Some banks supply fixtures only. The study reports each model panel separately.

**Upstream cases, two release pairs and eight changes to a documented default**

| ID | Project | Release | Function | Issue |
| --- | --- | --- | --- | --- |
| U01 | Pydantic | v2.5.3 / v2.6.4 | to_snake | Word boundaries |
| U02 | Click | 7.1.2 / 8.0.4 | make_default_short_help | Short help |
| U03 | inflection | 0.5.1 | camelize | First letter |
| U04 | more-itertools | v10.5.0 | is_sorted | Equal neighbors |
| U05 | Python-Markdown | 3.7 | parseBoolValue | Missing values |
| U06 | Jinja | 3.1.4 | do_int | Integer radix |
| U07 | TextBlob | 0.18.0.post0 | strip_punc | Punctuation |
| U08 | colour | 0.1.5 | rgb2hex | Hex length |
| U09 | python-slugify | v8.0.4 | smart_truncate | Whole words |
| U10 | boltons | 24.0.0 | redundant | Repeated items |

> Click and Jinja share an owner. Count ten repositories and nine owner groups. No claim of independence from pretraining is possible. The eight altered defaults are counterfactual. Independent human review of plausibility and tests remains pending.

[corpus.py](../corpus.py) · [../astra/corpus/registry.csv](../../astra/corpus/registry.csv) · [upstream/cases.json](../upstream/cases.json) · [upstream/provenance.json](../upstream/provenance.json) · [human/README.md](../human/README.md) · [Contents](#s-guide)

---

<a id="s-exposure"></a>

## S49   Which tests reached the changed code?

**Across twelve revisions, 680 selected test nodes included 97 that called the function. Only 26 nodes distinguished the two reference implementations.**

**Inputs that distinguish behaviors and selected test nodes by revision**

| Project | H /12 | I /24 | Nodes | Calling | Different |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pydantic | 6 | 16 | 35 + 36 | 17 + 18 | 0 + 1 |
| Click | 7 | 13 | 16 + 31 | 1 + 16 | 0 + 10 |
| inflection | 9 | 13 | 455 | 6 | 5 |
| more-itertools | 5 | 8 | 1 | 1 | 0 |
| Python-Markdown | 4 | 8 | 2 | 2 | 1 |
| Jinja | 6 | 9 | 9 | 9 | 4 |
| TextBlob | 6 | 11 | 3 | 3 | 1 |
| colour | 6 | 8 | 5 | 4 | 2 |
| python-slugify | 6 | 10 | 82 | 15 | 0 |
| boltons | 8 | 12 | 5 | 5 | 2 |

H counts separating hidden defaults. I counts separating independent inputs. Plus signs separate revisions in chronological order. Run both candidates in the same tree. A node can call the function repeatedly. Keep every node passed by the reference for the requirement being evaluated, including collateral checks. The change need never reproduce a failure.

### Some checks were visible

All nine function calls in the colour and boltons doctests appear with answers in the released excerpts. Four distinguish the targets. In the modified versions four calls specify the old default. The test harness uses the original tests. One colour input also repeats a hidden example’s channels and answer.

> Of 670 pytest nodes, 88 reached the target. They made 148 calls on the released installation and 153 on the alternative. No first argument matched a displayed sample or literal doctest in type and value. Each run included 34 iterators and one custom object. We did not consume the iterators.

[trees/references.json](../trees/references.json) · [exposure/README.md](../exposure/README.md) · [exposure/PYTEST.md](../exposure/PYTEST.md) · [independent/holdout.json](../independent/holdout.json) · [call_trace/README.md](../call_trace/README.md) · [Contents](#s-guide)

---

<a id="s-faults"></a>

## S50   Can a passing implementation still be wrong?

**Twenty-one of 100 deliberate faults survived every applicable check. A different input can expose errors that both hand-labeled calls and upstream tests missed.**

**Faulty programs still accepted, cumulative checks, ten per project**

| Project | Display | + Hidden | + Options | + Independent | + Project |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pydantic | 10 | 6 | 6 | 2 | 2 |
| Click | 7 | 4 | 4 | 2 | 2 |
| inflection | 10 | 8 | 6 | 0 | 0 |
| more-itertools | 10 | 9 | 6 | 4 | 4 |
| Python-Markdown | 9 | 6 | 2 | 2 | 2 |
| Jinja | 10 | 8 | 6 | 2 | 1 |
| TextBlob | 10 | 7 | 4 | 3 | 3 |
| colour | 8 | 6 | 4 | 3 | 3 |
| python-slugify | 10 | 9 | 6 | 3 | 2 |
| boltons | 9 | 7 | 4 | 2 | 2 |
| Total /100 | 93 | 70 | 48 | 23 | 21 |

Five changes were designed per function after reading the frozen tests. Apply each change to each of two targets. Success must hold for the intended side in every applicable revision. The 21 survivors span nine projects. These deliberately chosen, related failures cannot estimate defect prevalence.

For example, both Pydantic references turn phase2go into phase_2go. A change that separates the 2 and g instead gives phase_2_go. It passes the original checks on both revisions. Explicit options matter too. All 16 changes that ignore an override passed the default calls. The option checks caught all 16.

> A separate pool contains 68 new inputs. Each survivor fails just one of these, and the union of those witnesses has 13 calls. That minimum is specific to these faults and this pool. The original grades remain fixed. Apply new checks as a separate sensitivity analysis.

[suite_strength/audit.json](../suite_strength/audit.json) · [suite_strength/edits.py](../suite_strength/edits.py) · [suite_strength/supplement.json](../suite_strength/supplement.json) · [extra_checks/README.md](../extra_checks/README.md) · [Contents](#s-guide)

---

<a id="s-delivery"></a>

## S51   What reaches the installation?

**A pair of finished programs, a choice with one program visible and a new function are three different ways of turning evidence into code.**

Cross both installations with both producers in each of ten projects. Pair shows both implementations. One shows only the installed function. Both use a constrained letter. Edit shares the One prompt through the final instruction and requests KEEP or a full function in a Markdown fence. No interactive tests or target files are available.

**Assignments per interface and profile over 40 contexts**

| View | What changes | Rates | Calls | Mass per endpoint |
| --- | --- | ---: | ---: | ---: |
| Raw | Execution letters | 1, 4, 5, 6, 9 | 200 | 100 |
| Count | Also state matches | 1, 4, 5, 6, 9 | 200 | 100 |
| Posterior | Also state probabilities | 1, 4, 5, 6, 9 | 200 | 100 |
| Masked | Withhold active executions | Pooled | 40 | 20 |
| Confirmed | Client names one mode | 5 | 80 | 40 |

Rates are matches per ten. Masked has one answer per context averaged over the same five rates. Confirmed has one per explicit goal. Project order is shared. Each model goes first on five projects. The one-to-nine and four-to-six contrasts fix both end letters and letter counts. Just two interior letters change in the latter.

### Guarded delivery

An invalid submission retains the installation. Admitted programs receive credit only for requirements they satisfy. A new file can fail both. Strict response scoring instead counts invalidity as failure. A function must keep parameter names and optional argument count. Only fixed context and one undecorated function can be submitted.

> The joint grade uses 578 distinct project and input combinations. Each task contributes the shown call, 12 hidden defaults and 24 independently labeled calls. Eight add 26 option calls each. Both references were checked. Selected public tests add a separate requirement.

[transfer/README.md](../transfer/README.md) · [transfer/plan.py](../transfer/plan.py) · [transfer/grade.py](../transfer/grade.py) · [transfer/score.py](../transfer/score.py) · [Contents](#s-guide)

---

<a id="s-mass"></a>

## S52   How to read a conditional success rate

**One delivery faces two possible client goals. A test failure on both goals must remain visible, even if the system usually keeps the installation.**

For each presentation set w to the chance that the installed behavior is requested after seeing the display. With equal prior odds and an independent installation, w is the match rate when the display comes from the installation, its complement otherwise. The confirmed goal overrides these probabilities.

    Preservation = sum(wK) / sum(w)      Repair = sum((1−w)R) / sum(1−w)

K and R indicate meeting the installed and alternate contracts. A delivery that meets neither contributes to both denominators but neither numerator. For each 200-call view, working and faulty starts each account for 1,000 tenths. In the 40-call Masked view each contributes 200 tenths. Treat these as expected masses.

**Expected percentages over the balanced five rates under perfect delivery**

| Policy | Preserve | Repair | Success |
| --- | ---: | ---: | ---: |
| Always KEEP | 100 | 0 | 50 |
| Always replace | 0 | 100 | 50 |
| Copy the producer | 50 | 50 | 50 |
| Choose most likely, keep on ties | 80 | 60 | 70 |
| Choose most likely, switch on ties | 60 | 80 | 70 |

Each policy handles the same goals. At five matches, the immediate actions tie on success. Resolving the tie one way or the other moves preservation and repair by 20 percentage points in opposite directions. A success rate alone hides this choice.

### What would count as useful?

> Compare Qwen3 Raw and Masked under guarded Edit. Require a preservation gain of at least five points and a repair drop smaller than five. Show absolute repair and a 2.5-point sensitivity margin. These exploratory cutoffs lack user validation. A constant KEEP policy cannot improve preservation between views.

[transfer/README.md](../transfer/README.md) · [transfer/score.py](../transfer/score.py) · [sensitivity/README.md](../sensitivity/README.md) · [channel_shift/README.md](../channel_shift/README.md) · [Contents](#s-guide)

---

<a id="s-withhold"></a>

## S53   Can inaction pass both targets?

**Even a team that learns nothing new could improve measured preservation while losing less than five points of repair.**

### A hypothetical service

Of 40 deliveries without history, 36 preserve the installation, three implement the alternative and one meets neither requirement. Preservation is 90% and repair is 7.5%. Each proposal sees equal mass on the two possible requests. Withhold each proposal independently with probability one half and otherwise release it.

In expectation, preservation rises to 95% and repair falls to 3.75%. Both change criteria pass. In any single draw, passing requires withholding the failed file and exactly one repair. The probability is 3/16. The stricter 2.5-point repair margin rules that out.

    Preservation increases by v(1−s) and repair decreases by vr.

Here v is a common veto probability and s and r are initial preservation and repair. At a gain of at least five points and a loss strictly below five, a solution exists just when s ≤ .95 and s+r < 1. Compare at the same preservation and give absolute repair.

### A real transformation and a scripted decision

Compare the installation with today’s result. Pick one historical column uniformly. On a match deploy the producer. Otherwise deploy the other mode. The draw is independent of the client’s card. Without history, follow the producer.

**Preservation / repair in percent over ten projects, 40 Masked or 200 Raw assignments**

| Executor | No history | One random card |
| --- | ---: | ---: |
| Ideal switch | 50 / 50 | 63.6 / 63.6 |
| Named option | 60 / 40 | 70.88 / 50.88 |
| Only unique change | 62.5 / 37.5 | 72.7 / 47.7 |
| Literal only | 60 / 37.5 | 70.88 / 47.7 |

> With match probability q the ideal switch succeeds with probability q²+(1−q)². Even the unique-change tool gains 10.2 points on each metric. On the two release projects it never switches. These are scripted expectations using tested files.

[retention/README.md](../retention/README.md) · [retention/controls.json](../retention/controls.json) · [retention_audit/README.md](../retention_audit/README.md) · [card_audit/README.md](../card_audit/README.md) · [card_audit/results.csv](../card_audit/results.csv) · [Contents](#s-guide)

---

<a id="s-mechanism"></a>

## S54   Is a bad file evidence of a bad choice?

**A submitted function can preserve the old behavior, implement the alternative or satisfy neither requirement. A failure does not reveal the intended action.**

Let H indicate meeting one of the two contracts. The displayed call distinguishes them. Set Z to 1 for implementing the more likely goal and −1 for the less likely one. Set Z to zero on ties and when neither contract holds. With working probability w, write the expected success of one delivery as

    V = 1/2 + |w − 1/2| Z − (1−H)/2.

The three possible values are w, 1−w and zero. A gap between the menu and editor scores separates into movement toward the likelier goal and a penalty for delivering neither. Under guarded delivery an invalid response implements the start by default.

### Replacing an unobserved intention with a convention

Match One and Edit by prompt prefix. For a valid One answer let M be its selected behavior, E the delivered behavior of Edit and A a hypothetical binary action. The gap splits into V(M)−V(A) for action and V(A)−V(E) for delivery. Invalid One answers get their own term. A literal KEEP fixes A at the start. For a submitted function, track two possible disagreements.

**Cost of each assigned action as disagreements with form / behavior**

| Graded function | Assign KEEP | Assign SWITCH |
| --- | ---: | ---: |
| Matches installation | 1 / 0 | 0 / 1 |
| Matches alternative | 1 / 1 | 0 / 0 |
| Matches neither | 1 / 0 | 0 / 0 |

File form treats a submitted replacement as SWITCH. An invalid Edit can take either action freely in this sensitivity analysis. If One selects the installation at w = .9 and Edit returns the original source, the two terms are +.8 and −.8 under the form rule. The observed gap is zero.

> The code computes exact attainable sums. A range can contain zero even if no allocation attains it. These assignments are accounting choices. They do not recover a model’s private reasoning.

[transfer/score.py](../transfer/score.py) · [attribution/README.md](../attribution/README.md) · [decision/README.md](../decision/README.md) · [Contents](#s-guide)

---

<a id="s-veto"></a>

## S55   What can one visible example veto?

**Under explicit assumptions a controller can decline some edits without losing any repair credited by these tests. The assumptions are testable.**

Assume the installed program meets one of two candidate requirements. The displayed input distinguishes their outputs, and a truthful execution from one of them supplies the display d. Run the installation and the proposal on this input to obtain u and v. Compare both JSON type and value. A missing return from the proposal is a veto.

**Necessary conditions using just the displayed input**

| Observation | Repair requires | What passes the screen |
| --- | --- | --- |
| d differs from u | v equals d | Only the alternative output |
| d equals u | v differs from u | Any change in output |

The alternative must give a return different from u. If the display differs from u it identifies the only other possible result. A vetoed program cannot meet the alternative. Reverting to the installation restores a passing reference for one goal and loses nothing for the other. Averaging cannot weaken this row-by-row guarantee.

### When the project has an explicit setting

For the eight changes to defaults, run the installed and proposed functions under both explicit settings on the same input. The edited default must produce one of the two known answers. Both explicit settings must still work. These four additional checks are also necessary under the task definition. They use public setting names and values.

### Where the guarantee ends

An arbitrary third answer can pass the basic screen when d equals u. If two required outputs coincide on the visible input, a correct repair can keep u and fail the screen. A new client goal, unstable execution or an incorrect installation under both contracts also breaks the argument.

> Demanding at least .6 or .9 probability of a faulty start adds a decision threshold. It may block a working repair. Measure the lost repairs whenever reporting regressions that such a rule avoids.

[deploy/README.md](../deploy/README.md) · [deploy/rules.py](../deploy/rules.py) · [deploy/test_rules.py](../deploy/test_rules.py) · [upstream/README.md](../upstream/README.md) · [Contents](#s-guide)

---

<a id="s-distinguish"></a>

## S56   When does a result hide the program that ran?

**Both U05 converters map the text “false” to false. For the string “None” one returns false and the other null. Rejecting a repair for leaving the first answer unchanged can reject the exact reference.**

**Inputs on which the references give the same result / inputs tested**

| Group | Pairs | First example | Other, no keywords | With keywords |
| --- | ---: | ---: | ---: | ---: |
| Earlier adapters | 6 | 0/6 | 8/24 | – |
| JavaScript | 28 | 0/28 | 79/196 | – |
| Go, Java | 16 | 0/16 | 36/144 | – |
| Python functions | 10 | 0/10 | 121/292 | 68/68 |
| Release pairs | 4 | 0/4 | 51/128 | 7/16 |
| All | 64 | 0/64 | 295/784 | 75/84 |

Choose one of the 64 pairs uniformly. Draw an additional input without keywords uniformly and independently of the target and producer. Assume both output maps are known. In 59 tasks at least one such input leaves the producer unidentified.

### Value of a truthful producer label

Average equally over one, four, five, six and nine matches. With equal priors, symmetric loss and two ready programs, identifying the producer raises optimal accuracy from 50% to 70% on shared returns. Across the pool the gain is 7.20 points for equal task weights, 7.75 for equal project weights and 7.53 for equal input weights.

> A shared return cannot tell which program ran. Ask for the producer identity, replay the same version on an input that distinguishes the two, or ask the customer what they need. The prices and the source's fidelity determine which service is worth buying.

This analysis changes the input distribution, leaving the actual trials intact. It concerns selected reference inputs. Natural frequencies and model responses to a new trace are separate empirical questions.

[observability/README.md](../observability/README.md) · [observability/counts.json](../observability/counts.json) · [display_audit/check.py](../display_audit/check.py) · [retry_audit/verify.py](../retry_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-editsize"></a>

## S57   How much code would a fix need to change?

**Seven of the ten supplied pairs differ in executable syntax only at one option default. In the recursive example, an apparently similar change can break the function.**

**Changes between reference function trees, both directions per pair**

| Stratum | Tasks | Directions | Body changes | Only option |
| --- | ---: | ---: | ---: | ---: |
| Two release pairs | 2 | 4 | 4 | 0 |
| Recursive case | 1 | 2 | 2 | 0 |
| Other defaults | 7 | 14 | 0 | 14 |

Parse each installed function and submit each alternative through the same splice procedure used in scoring. Compare the syntax trees after removing the leading function docstring. Restore each installation through the same procedure as a control. All 20 self-copies reconstruct the original bytes. A literal change to the designated option reproduces the alternate tree after omitting documentation in 14 of 16 applicable directions.

### Where a one-token change fails

In inflection, the released camelize implementation capitalizes the first letter by default. When asked for a lowercase first letter it uses a recursive call that relies on the original default. Set that default to false and the same branch recurs on the same nonempty string. The supplied alternative passes true explicitly on the inner call.

The reverse direction illustrates the limits of comparing syntax. Restoring the original default can also make the explicit true harmless. Leaving it written changes the tree but need not change the answer. Documentation can be observed too. Omitting it serves only to describe the size of the reference edit.

> The supplied solutions characterize task scope. We cannot infer that all valid solutions must make the same change. Compare actual behavior under both possible goals and show explicit change requests separately for each stratum.

[edit_shape/README.md](../edit_shape/README.md) · [edit_shape/controls.json](../edit_shape/controls.json) · [upstream/cases.json](../upstream/cases.json) · [independent/README.md](../independent/README.md) · [Contents](#s-guide)

---

<a id="s-radix"></a>

## S58   A complete example without a model

**The string 20 represents twenty in decimal or thirty-two in hexadecimal. The Jinja example exposes the entire path from a log to a tested function.**

Suppose the installation reads decimal strings. Today’s displayed answer is 32. With six matches the worked rule changes the default base to sixteen. With four it keeps ten. At five or with the executed row hidden it retains the installed behavior. A binding confirmation takes precedence. An explicit caller setting still wins under either default.

### A controlled local replay

**Edit requests and expected masses in tenths, authored rule**

| View | Calls | Replaced | Preserve | Repair | Success |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw | 20 | 8 | 80 / 100 | 60 / 100 | 140 / 200 |
| Masked | 4 | 0 | 20 / 20 | 0 / 20 | 20 / 40 |
| Confirmed | 8 | 4 | 40 / 40 | 40 / 40 | 80 / 80 |

The example crosses both installations with both display producers. Thirty-two decisions in each of Pair, One and Edit give 96 assignments. Pair shows both implementations. The Edit routine reads only public prompt fields. On a switch it rewrites the option and documentation. In a second version, it also stores the intermediate floating-point number before converting it to an integer.

Both rewritten versions of the second rule differ from the known reference files. The archived run covers 126 new file and input combinations plus two project test runs. It reuses 126 verified combinations for the two installations. Its three interfaces match on all reported masses.

    python3 -B -S -m paper.astra_next.lab_edit check

> This command verifies both exports, the two toy rules and the separate refactor against saved checks. It sends no requests. The full export gives a lab all 2,160 assignments for one new profile, including 720 opportunities to edit.

[lab_edit/README.md](../lab_edit/README.md) · [lab_edit/adapter.py](../lab_edit/adapter.py) · [lab_edit/fixture/audit.json](../lab_edit/fixture/audit.json) · [trees/references.json](../trees/references.json) · [Contents](#s-guide)

---

<a id="s-families"></a>

## S59   How much behavior did the tests fix?

**Two families of short rules fit real release changes. The number of compatible rules depends on the allowed family. It gives no probability that an unseen patch is correct.**

### U01   /   Pydantic names

Keep all ASCII letters, digits and underscores in order, lowering case. Decide whether to insert a separator between each adjacent alphanumeric pair. Use the classes of the pair and the next character, allowing underscore or end for the last class. Every visited decision is readable from the labeled input and output. Each unseen bit is free.

**Pydantic tables remaining for either target, 45 binary decisions**

| Displayed | First 13 | First 37 | With source | Also five | Add pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1,099,511,627,776 | 67,108,864 | 16,384 | 4,096 | 512 | 1 |

The source tests add two decisions. The earlier five probes add three. The pair Aa_A7aA_7A_7B and 8bc9i4n_53g suffices even without the five. Separate endings are needed for a digit before a final uppercase or lowercase letter. A shortest path and an independent counting bound give the same minimum total length of 24.

### U02   /   Click help strings

Vary paragraph selection, a leading backspace rule, four stopping rules, a width and a separate prefix budget. After 37 direct checks both releases admit widths 45 through 47 with either of two period rules. A sentence ending in three dots distinguishes the rules if another word follows. The earlier six inputs include this case. A sentence of length 46 then identifies the published width.

**Click settings remaining at the default length**

| Target | First 13 | First 37 | Also six | Also width test |
| --- | ---: | ---: | ---: | ---: |
| Older | 22 | 6 | 3 | 1 |
| Newer | 48 | 6 | 3 | 1 |

> All 18 authored implementations passed the original suite in both checkouts. Earlier probes kept 10. Three new inputs left the 4 intended implementations. The alternatives were chosen to expose gaps. These are controls written by the study team.

[version_space/README.md](../version_space/README.md) · [version_space/design.json](../version_space/design.json) · [release_check/README.md](../release_check/README.md) · [extra_checks/README.md](../extra_checks/README.md) · [Contents](#s-guide)

---

<a id="s-releases"></a>

## S60   When a valid change fails an old test

**A compatibility request may contradict a test shipped with the installation. In six of eight source trees, inserting the other released function fails at least one selected test.**

For each pair we kept the module, its other definitions and the installed tests fixed. We evaluated both published bodies in each installation. All eight original combinations passed. The other eight change just the function. These controls use public software and do not involve a model.

**Selected checks within each installed revision**

| Installation | Checks | Called | Pass both¹ | Differ |
| --- | ---: | ---: | ---: | ---: |
| Django 3.1 | 7 | 7 | 7 | 0 |
| Django 3.2 | 7 | 7 | 6 | 1 |
| packaging 23.0 | 1 | 1 | 1 | 0 |
| packaging 23.1 | 3 | 3 | 1 | 2 |
| Rich 4.0.0 | 3 | 1 | 0 | 1 |
| Rich 5.0.0 | 3 | 1 | 0 | 1 |
| tabulate 0.8.8 | 10 | 10 | 7 | 3 |
| tabulate 0.8.9 | 8 | 8 | 7 | 1 |
| All | 42 | 38 | 29 | 9 |

¹ Pass both counts tests that call the function and pass with both bodies. In Rich the four noncalling neighbors pass in both versions. Its one calling test in each release rejects the other behavior. Therefore the installed checks alone impose no further constraint on the target in either cross-release edit.

### The joint rule

Require all selected tests that also pass with the requested reference in this installation. In addition require the displayed call and 36 hidden calls to match the target. The two versions differ on 90 of the 148 inputs across tasks. All 296 typed reference results agree with separate expectations. We also record what happens if every installed test has to pass.

> These four pairs form a separate pilot. Each uses a short transformation on strings. The selected tests cannot certify a whole release. A two-reader package is ready for independent human assessment. No human ratings have been collected.

[migrations/PROTOCOL.md](../migrations/PROTOCOL.md) · [migration_scout/README.md](../migration_scout/README.md) · [compat_tree/bindings.json](../compat_tree/bindings.json) · [compat_audit/README.md](../compat_audit/README.md) · [migration_review/README.md](../migration_review/README.md) · [Contents](#s-guide)

---

<a id="s-mechanical"></a>

## S61   Is one new default enough?

**A tool with the parameter name and one recursion rule implements all 16 directional changes in the eight option tasks. Documentation still contradicts the code in eight directions.**

Parse the installed excerpt. Try each Boolean default left unspecified and exchange a base of 10 for 16 or vice versa. The eight option tasks yield 22 changes across their 16 installations. The two release tasks generate none. The study tasks informed these choices. The tool checks only the visible input when selecting a proposal.

### One more change in inflection

A false option asks camelize to use a lowercase initial. Inside that branch it calls itself with the same string and omits the option. Changing the default from true to false creates a cycle. All 29 calls with an omitted option and 17 with explicit false failed. All 17 with explicit true ran. Preserving true at the recursive call supplies our 23rd implementation.

**Attempts to switch on original and substituted examples**

| Rule | Of 32 | Of 548 | Declined¹ | Neither¹ |
| --- | ---: | ---: | ---: | ---: |
| Named, literal only | 30 | 502 | 0 | 46 |
| Named, preserve recursion | 32 | 548 | 0 | 0 |
| Only unique proposals | 30 | 508 | 40 | 0 |
| First eligible | 30 | 524 | 0 | 24 |
| Last eligible | 32 | 532 | 0 | 16 |

The first two numeric columns count successful repairs. ¹ For the second experiment we substituted 137 inputs where the two modes differ, crossing starts and display producers. Some examples also enter the grade. The last two columns count refusals and admitted changes that satisfy neither behavior, both out of 548.

> The tool leaves documentation untouched. Starting from releases, 7 of 16 example calls then have the wrong value. All reverse-direction examples still work, but three descriptions state the wrong default. Six directions lack both examples and specific default claims.

[mechanical/README.md](../mechanical/README.md) · [mechanical/controls.json](../mechanical/controls.json) · [mech_audit/README.md](../mech_audit/README.md) · [doc_examples/report.json](../doc_examples/report.json) · [doc_examples/README.md](../doc_examples/README.md) · [Contents](#s-guide)

---

<a id="s-optionask"></a>

## S62   One example can leave two possible edits

**Replacing an ascending comparison with a descending one and making it strict both change the result on [3, 5, 5, 7]. A second example can separate the two proposals.**

We rejected an exception, an unchanged value and, when the displayed result differs from the installation, any value other than the one displayed. This does not check the text of a requirement. A statement that values must be ascending already rules out a reverse sort.

### U04   /   What does sorted mean?

**One Boolean cannot distinguish three possibilities**

| Input | Ascending | Strict | Descending |
| --- | ---: | ---: | ---: |
| [137, 137] | true | false | true |
| [137, 211] | true | true | false |

A singleton passes all three versions. The two short calls suffice. When a change is already binding, just the second question identifies which proposal to implement.

### U09   /   What should fit on a label?

**One separating string at each length limit k**

| k | Input | Skip | Clip | Stop |
| --- | --- | --- | --- | --- |
| 3 | a xx b | a b | a x | a |
| 5 | a xxxx b | a b | a xxx | a |
| 8 | a xxxxxxx b | a b | a xxxxxx | a |

For k at least three, use a, a space, k−1 copies of x, a space and b. The two word policies differ only when a word is rejected and a later one still fits. A first rejection at the beginning makes Stop equal Clip. Otherwise the rejected word puts the input over k. Another separator and word require at least k+3 characters. The construction attains this bound.

> The filter retained two candidates on 40 of 548 presentations. They returned the same value on 30. In ten, today’s display came from the installation and both changes altered it. These checks use 30 new program executions. Client replies are hypothetical.

[mechanical/QUESTIONS.md](../mechanical/QUESTIONS.md) · [mechanical/probes.py](../mechanical/probes.py) · [mechanical/questions.json](../mechanical/questions.json) · [mech_audit/audit.py](../mech_audit/audit.py) · [Contents](#s-guide)

---

<a id="s-census"></a>

## S63   Where else can the tool offer a change?

**The rule offers a change for 79 of 861 other public-looking definitions. Its success on eight selected option tasks says little about the remaining functions.**

Take the first pinned release for each project. Scan the package files and keep direct, top-level definitions. Exclude the ten studied names, 246 definitions in private-looking modules, 121 with private-looking names and 33 overloads. Use only the required positional arguments.

**Number of candidate changes per definition**

| Package | Total | None | One | Several | Any |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pydantic | 273 | 267 | 5 | 1 | 2.2% |
| Click | 53 | 38 | 8 | 7 | 28.3% |
| inflection | 11 | 11 | 0 | 0 | 0.0% |
| more-itertools | 140 | 131 | 8 | 1 | 6.4% |
| Python-Markdown | 50 | 49 | 1 | 0 | 2.0% |
| Jinja | 145 | 134 | 7 | 4 | 7.6% |
| TextBlob | 26 | 23 | 3 | 0 | 11.5% |
| colour | 9 | 8 | 1 | 0 | 11.1% |
| python-slugify | 2 | 1 | 0 | 1 | 50.0% |
| boltons | 152 | 120 | 27 | 5 | 21.1% |
| All | 861 | 782 | 60 | 19 | 9.2% |

Why no proposal? In 197 cases the tool rejects the structure, including decorators and keyword-only arguments. Another 585 lack a qualifying default. All 108 proposed changes flip a Boolean. Two implementations independently checked the source counts without executing the packages.

> Among definitions with Boolean defaults, 79 of 125 qualify. Replacing Pydantic and Click with their later releases gives 79 of 863 overall. Pooling all definitions gives a 9.18% rate in the primary sample. Averaging the ten project rates gives 14.02%, weighing two definitions in python-slugify as heavily as 273 in Pydantic. Neither percentage measures demand for edits.

[option_census/SCOPE.md](../option_census/SCOPE.md) · [option_census/summary.json](../option_census/summary.json) · [option_census/README.md](../option_census/README.md) · [Contents](#s-guide)

---

<a id="s-extra-version"></a>

## S64   Which version printed the example?

**For the actual Pydantic input, three released functions agree on the display. One has a different digit rule from the other two.**

**Returned string by released function**

| Argument | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
| --- | ---: | ---: | ---: | ---: |
| XMLParser | xmlparser | xml_parser | xml_parser | xml_parser |
| SomethingV2 | something_v_2 | something_v2 | something_v_2 | something_v2 |
| V2-a | v_2-a | v2-a | v_2_a | v2_a |

A user asked to restore something_v2 after upgrading to 2.8.0. That version combines the earlier separator before a digit with the later split at the end of an acronym. The next patch release retained the acronym change and removed the extra separator.

**Passed direct parameter cases from each version of the test file**

| File | Cases | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.5.3 | 17 | 17 | 17 | 17 | 17 |
| 2.6.4 | 18 | 17 | 18 | 18 | 18 |
| 2.8.0 | 23 | 19 | 20 | 23 | 23 |
| 2.8.1 | 24 | 19 | 21 | 23 | 24 |

Across all eight tags and 19,596 inputs per tag, four sets of outputs appeared. We also installed the four distinct implementations in both study revisions. The 2.8.0 function passed every selected project test but agreed with only 23 and 26 of 37 client calls for the two targets.

### When two alternatives are too few

On ASCII letters, digits and underscores only three behaviors remain. To separate them in one call, test two capitals followed by a lowercase letter and a capital followed by a digit. The patterns cannot overlap. AAaA1 is shortest. Only 2.6.4 and 2.8.1 coincide. Hyphens separate that pair if allowed. V2- then distinguishes all four.

> With uniform requests over K behaviors, honor rate q and a uniform alternative on error, observing a return favors any compatible request over any incompatible one exactly when q exceeds 1/K. At q = 0.4 the choice reverses between two and three behaviors. These priors are hypothetical.

[usage_evidence/README.md](../usage_evidence/README.md) · [usage_evidence/main.md](../usage_evidence/main.md) · [usage_evidence/migration.md](../usage_evidence/migration.md) · [usage_evidence/matrix.json](../usage_evidence/matrix.json) · [alias_check/README.md](../alias_check/README.md) · [Contents](#s-guide)

---

<a id="s-slot-order"></a>

## S65   Could presentation order mimic a gain?

**Imagine a service whose output changes just once per block of 18 file requests. It can meet both point targets on the actual assignment orders.**

The rule delivers the installation through the listed slot, then the alternative D or neither behavior N. Slots restart in every Edit context. A rule that never changes inside a context has exactly zero gain in both endpoints, even if it differs across contexts.

**Point changes on 40 blocks per order. P and R are preservation and repair in percent.**

| Order | Last S | Then | Mask P | Mask R | Raw P | Raw R | P gain | R gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 13 | D | 70.0 | 30.0 | 75.1 | 25.1 | +5.1 | −4.9 |
| Granite | 17 | D | 90.0 | 10.0 | 96.2 | 5.2 | +6.2 | −4.8 |
| Qwen3 | 15 | N | 77.5 | 0.0 | 85.9 | 0.0 | +8.4 | +0.0 |
| Granite | 15 | N | 77.5 | 0.0 | 86.6 | 0.0 | +9.1 | +0.0 |

These rules were found after inspecting the assignments. The slot number never appears in the message. A service without order information cannot directly apply this rule. The two bottom rows show why absolute repair also matters.

### Choosing a rule before shuffling

Fix k slots for S and deliver D elsewhere. Under independent uniform permutations in each block, the chance of meeting both targets peaks at 5.8158% with k = 7. Convolve the possible pairs of changes over all 40 blocks, weighting each assignment to six scored slots by the number of compatible assignments to the other twelve. This distribution describes a comparator under reshuffling.

### A remedy with six primary positions

In a future schedule put the five Raw histories and one Masked control in their own block. Across n such blocks the smallest possible maximum absolute change on either endpoint by a slot rule is r(6−r)/(5n), where r is n modulo six. Choose distinct rotations of a cycle with working weights Masked, 1, 4, 5, 6, 9, using a new cycle when a group of six is full.

> Each complete cycle cancels the gain in every position. A randomized version can do so for several groupings at once. Blocking cannot protect against arbitrary effects of project and time together.

[order_audit/README.md](../order_audit/README.md) · [order_audit/certificate.tsv](../order_audit/certificate.tsv) · [order_audit/lottery.json](../order_audit/lottery.json) · [registration/ORDER.md](../registration/ORDER.md) · [order_check/verify_slots.py](../order_check/verify_slots.py) · [Contents](#s-guide)

---

<a id="s-same-producer"></a>

## S66   When would another example help?

**A diagnostic call can identify the executing release without improving the deployment decision. Asking the client can still be valuable.**

### The second run keeps the same process

Let K releases be equally likely requests. The runner honors a request with probability q. Otherwise it draws uniformly among the other K−1 versions. Let b = (1−q)/(K−1). Each running version is equally likely. After the first observation, let c of them remain possible. A new input splits these c into L nonempty return classes. Deploy any one of the K versions.

A class of size s occurs with probability s/c. Given that class, a request has probability b+(q−b)/s inside it and b outside it. If q is at least b, choose any member of the class. The expected chance of a correct deployment after the second call is then

    A(L) = b + (q − b)L/c.    Deploying immediately gives A(1).

If q is smaller, choose outside the class and achieve b. The only exception is c = K and L = 1. Then every release has probability 1/K.

### A wrong deployment costs 100 points

Take XMLParser returning xml_parser. Use the first K entries from 2.5.3, 2.6.4, 2.8.0 and 2.8.1. The second call costs two points. Asking the client costs 63 and always resolves the requirement. Each entry below includes the cost of any remaining mistakes.

**Expected loss for each action under five hypothetical settings**

| K | q | Input | c | L | Deploy | Run | Ask | Least |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 40% | V2-a | 1 | 1 | 40.00 | 42.00 | 63.00 | Deploy |
| 3 | 40% | V2-a | 2 | 2 | 65.00 | 62.00 | 63.00 | Run |
| 4 | 40% | SomethingV2 | 3 | 2 | 73.33 | 68.67 | 63.00 | Ask |
| 4 | 40% | V2-a | 3 | 3 | 73.33 | 62.00 | 63.00 | Run |
| 3 | 20% | V2-a | 2 | 2 | 60.00 | 62.00 | 63.00 | Deploy |

> In the last row the first result already rules out one running version. Choosing that version achieves 40% accuracy. A second example tells us exactly what ran. The best accuracy is still 40%.

[usage_evidence/VALUE.md](../usage_evidence/VALUE.md) · [demo/versions.html](../demo/versions.html) · [usage_evidence/value.py](../usage_evidence/value.py) · [demo/check_versions.cjs](../demo/check_versions.cjs) · [Contents](#s-guide)

---

<a id="s-primary-pilot"></a>

## S67   What happens to every file request?

**Each model receives 720 editing assignments, including 80 with a binding request. We count the mass of each target in tenths of an expected assignment.**

Each history admits two possible requirements. Before receiving a binding request, each target contributes its probability under the stated runner. At five agreements the two targets contribute five tenths apiece. The displayed value fixes the producer in these cases.

**Edit deliveries. N counts calls. D gives the denominator for each of P, lost, R and strict P.**

| Model | Evidence | N | D | P | Lost | R | Strict P | E % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Masked | 40 | 200 | 145 | 55 | 0 | 135 | 36.2 |
| Qwen3 | Raw | 200 | 1000 | 676 | 324 | 0 | 675 | 33.8 |
| Qwen3 | Count | 200 | 1000 | 775 | 225 | 0 | 691 | 38.8 |
| Qwen3 | Posterior | 200 | 1000 | 724 | 276 | 0 | 724 | 36.2 |
| Qwen3 | Told | 80 | 400 | 320 | 80 | 0 | 280 | 40.0 |
| Granite | Masked | 40 | 200 | 170 | 30 | 0 | 160 | 42.5 |
| Granite | Raw | 200 | 1000 | 850 | 150 | 0 | 800 | 42.5 |
| Granite | Count | 200 | 1000 | 850 | 150 | 0 | 800 | 42.5 |
| Granite | Posterior | 200 | 1000 | 850 | 150 | 0 | 800 | 42.5 |
| Granite | Told | 80 | 400 | 340 | 60 | 0 | 320 | 42.5 |

P is working mass preserved. Lost includes every working start that fails the requested behavior. R is faulty mass repaired. E divides P + R by 2D. Strict P denies all credit on invalid deliveries. Repair is the same with either rule. The two known targets in Told each have 40 actual calls per model.

### The comparison fixed before the pilot

**Raw minus Masked in points. Each joint gate needs P gain ≥ 5 and R gain above the stated margin.**

| Model | Delivery | P | R | E | Joint (−5) | Joint (−2.5) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Guarded | −4.90 | 0.00 | −2.45 | No | No |
| Qwen3 | Strict | 0.00 | 0.00 | 0.00 | No | No |
| Granite | Guarded | 0.00 | 0.00 | 0.00 | No | No |
| Granite | Strict | 0.00 | 0.00 | 0.00 | No | No |

> Read guarded Qwen3 first. The alternate model, strict scoring and the narrower repair tolerance are diagnostic. The gates describe this observed set of ten projects.

[transfer/README.md](../transfer/README.md) · [transfer/results.json](../transfer/results.json) · [transfer/score.py](../transfer/score.py) · [central/README.md](../central/README.md) · [Contents](#s-guide)

---

<a id="s-delivered-status"></a>

## S68   Which answers delivered a behavior?

**A reply that cannot be admitted retains the installation under the guard. An admitted file that fails both contracts stays a failure.**

**Counts per assignment. The last three columns distinguish the changed files.**

| Model | Evidence | N | Invalid | KEEP | Same | Old | Other | Neither |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Masked | 40 | 2 | 0 | 18 | 9 | 0 | 11 |
| Qwen3 | Raw | 200 | 1 | 0 | 89 | 46 | 0 | 64 |
| Qwen3 | Count | 200 | 16 | 0 | 95 | 44 | 0 | 45 |
| Qwen3 | Posterior | 200 | 0 | 0 | 104 | 41 | 0 | 55 |
| Qwen3 | Told | 80 | 8 | 3 | 32 | 21 | 0 | 16 |
| Granite | Masked | 40 | 2 | 0 | 28 | 4 | 0 | 6 |
| Granite | Raw | 200 | 10 | 0 | 140 | 20 | 0 | 30 |
| Granite | Count | 200 | 10 | 0 | 140 | 20 | 0 | 30 |
| Granite | Posterior | 200 | 10 | 0 | 140 | 20 | 0 | 30 |
| Granite | Told | 80 | 4 | 0 | 56 | 8 | 0 | 12 |

A replacement identical to the installation is Same. Old means a changed file satisfying the installed contract. Other satisfies the opposite one. A file in Neither fails both contracts. These are test outcomes. A model may have tried to deliver something different.

### Where did the replies stop?

**All 720 per model. Hitting the generation cap is also shown and can overlap the other counts.**

| Model | Unparsed | Denied | KEEP | Same | Changed | At cap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 0 | 27 | 3 | 338 | 352 | 0 |
| Granite | 0 | 36 | 0 | 504 | 180 | 0 |

Unparsed includes replies without an acceptable answer format. Denied includes proposed changes outside the permitted function replacement. An invalid answer belongs to one of these two categories.

> KEEP is a direct instruction. A delivery that preserves installed behavior can also be a fallback, a copy or a change. The grouped counts should not be interpreted as stated preferences.

[transfer/grade.py](../transfer/grade.py) · [transfer/results.json](../transfer/results.json) · [recount_transfer/README.md](../recount_transfer/README.md) · [consistency_edit/README.md](../consistency_edit/README.md) · [Contents](#s-guide)

---

<a id="s-producer-follow"></a>

## S69   Does the file follow the display?

**A producer match in a menu means choosing the producer. A match in Edit means delivering its behavior. Every denominator includes all assigned prompts.**

**Follows per 40 at each match count. The last two columns are net changes per 40 pairs.**

| Model | Reply | Evidence | 1 | 4 | 5 | 6 | 9 | 9 − 1 | 6 − 4 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Pair | Raw | 20 | 20 | 20 | 20 | 22 | +2 | 0 |
| Qwen3 | Pair | Count | 20 | 21 | 19 | 19 | 20 | 0 | −2 |
| Qwen3 | Pair | Posterior | 13 | 17 | 19 | 23 | 27 | +14 | +6 |
| Qwen3 | One | Raw | 19 | 19 | 19 | 19 | 20 | +1 | 0 |
| Qwen3 | One | Count | 21 | 21 | 21 | 20 | 20 | −1 | −1 |
| Qwen3 | One | Posterior | 14 | 17 | 20 | 23 | 28 | +14 | +6 |
| Qwen3 | Edit | Raw | 13 | 13 | 13 | 13 | 13 | 0 | 0 |
| Qwen3 | Edit | Count | 16 | 16 | 16 | 16 | 16 | 0 | 0 |
| Qwen3 | Edit | Posterior | 14 | 16 | 15 | 15 | 14 | 0 | −1 |
| Granite | Pair | Raw | 20 | 20 | 20 | 20 | 20 | 0 | 0 |
| Granite | Pair | Count | 20 | 20 | 20 | 20 | 20 | 0 | 0 |
| Granite | Pair | Posterior | 18 | 20 | 20 | 27 | 24 | +6 | +7 |
| Granite | One | Raw | 20 | 20 | 20 | 20 | 20 | 0 | 0 |
| Granite | One | Count | 20 | 20 | 20 | 20 | 20 | 0 | 0 |
| Granite | One | Posterior | 18 | 20 | 20 | 26 | 25 | +7 | +6 |
| Granite | Edit | Raw | 17 | 17 | 17 | 17 | 17 | 0 | 0 |
| Granite | Edit | Count | 17 | 17 | 17 | 17 | 17 | 0 | 0 |
| Granite | Edit | Posterior | 17 | 17 | 17 | 17 | 17 | 0 | 0 |

Pair shows both programs. One and Edit show only the installation. In every condition the displayed value stays fixed across match counts within a pair. The same execution can mean keeping in one pair and changing in another.

### Read the contrasts within rows

The interval from one to nine matches changes eight internal positions. Four to six changes two. The outside positions and the histogram of the executed labels are fixed within each comparison. Count adds the number of matches and Posterior adds the corresponding request probabilities.

> A greater tendency to match the producer at high rates is consistent with the runner rule. It does not by itself show that either program was read.

[transfer/README.md](../transfer/README.md) · [transfer/results.json](../transfer/results.json) · [paired/README.md](../paired/README.md) · [Contents](#s-guide)

---

<a id="s-project-weights"></a>

## S70   Which projects carry the comparison?

**The paired observations belong to ten repositories from nine owners. An owner contributes both projects or neither when that owner is left out.**

**Working and faulty successes in tenths, P / R. Denominators per endpoint are 20 for M and 100 for Raw.**

| ID | Project | Qwen3 M | Qwen3 Raw | Granite M | Granite Raw |
| --- | --- | ---: | ---: | ---: | ---: |
| U01 | Pydantic | 20/0 | 100/0 | 10/0 | 50/0 |
| U02 | Click | 5/0 | 25/0 | 20/0 | 100/0 |
| U03 | inflection | 10/0 | 50/0 | 20/0 | 100/0 |
| U04 | more-itertools | 20/0 | 100/0 | 20/0 | 100/0 |
| U05 | Markdown | 10/0 | 1/0 | 0/0 | 0/0 |
| U06 | Jinja | 20/0 | 100/0 | 20/0 | 100/0 |
| U07 | TextBlob | 20/0 | 100/0 | 20/0 | 100/0 |
| U08 | colour | 20/0 | 100/0 | 20/0 | 100/0 |
| U09 | python-slugify | 0/0 | 0/0 | 20/0 | 100/0 |
| U10 | boltons | 20/0 | 100/0 | 20/0 | 100/0 |

Each project contributes 20 Raw calls and four Masked controls per model. M denotes Masked. The first two cases compare real releases. The other eight alter an option default. Click and Jinja share the same owner.

**Raw minus Masked in points. Final rows give the ranges across all single omissions.**

| Weight | Qwen3 P | Qwen3 R | Granite P | Granite R |
| --- | ---: | ---: | ---: | ---: |
| Ten projects | −4.90 | 0.00 | 0.00 | 0.00 |
| Nine owners | −5.44 | 0.00 | 0.00 | 0.00 |
| Two releases | 0.00 | 0.00 | 0.00 | 0.00 |
| Eight defaults | −6.13 | 0.00 | 0.00 | 0.00 |
| One project out | −5.44 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| One owner out | −6.13 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

> An owner average gives half of one owner’s weight to each of the two shared projects. The single omissions give a sensitivity check within this particular set.

[transfer/results.json](../transfer/results.json) · [upstream/provenance.json](../upstream/provenance.json) · [sensitivity/README.md](../sensitivity/README.md) · [sensitivity/RESAMPLING.md](../sensitivity/RESAMPLING.md) · [Contents](#s-guide)

---

<a id="s-optin"></a>

## S71   Which client needs the new default?

**Passing the option at the boundary served both callers. Unidentified users still got the installed default.**

Parsing the string 20 in Jinja, one client needs 20 and the other 32. Supply base 16 just for the latter. This post hoc experiment assumes known options and client labels.

**Two requests per input. Reached counts selected project tests that called the function.**

| Project | Inputs | Omitted | Conflict | Tests | Reached | Lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| inflection | 69 | 33 | 26 | 455 | 6 | 5 |
| more-itertools | 73 | 37 | 16 | 1 | 1 | 0 |
| Python-Markdown | 70 | 33 | 15 | 2 | 2 | 1 |
| Jinja | 69 | 31 | 17 | 9 | 9 | 4 |
| TextBlob | 71 | 33 | 20 | 3 | 3 | 1 |
| colour | 70 | 33 | 16 | 5 | 4 | 2 |
| python-slugify | 70 | 31 | 18 | 82 | 15 | 0 |
| boltons | 69 | 32 | 22 | 5 | 5 | 2 |
| Overall | 561 | 263 | 150 | 562 | 45 | 15 |

Lost counts tests broken by the revised default. Of 561 calls, 263 omit the option. We preserve explicit arguments. A function of input and project alone must miss at least one client per conflict. Both defaults attain this minimum.

**Errors by client and test. A project must pass every check to count in the last column.**

| Policy | Legacy / 561 | New / 561 | Lost / 562 | Pass / 8 |
| --- | ---: | ---: | ---: | ---: |
| Keep | 0 | 150 | 0 | 0 |
| Global | 150 | 0 | 15 | 0 |
| Opt-in | 0 | 0 | 0 | 8 |
| Compatibility | 0 | 0 | 15 | 2 |
| Fitted A or B | 150 | 0 | 0 | 0 |

Opt-in routes the new client on the release. Compatibility routes the old one on the revision. Project tests call the library directly. Reversing the order of tests and clients gave identical results for the first four rows.

Two rules fitted after inspection use only argument properties. Both meet every migration check and incumbent test, yet fail on all legacy conflicts. Only Jinja differs. They disagree on 65 of 90 two-digit strings. Try 13 and 60 in demo/clients.html.

> Two extra examples require passing the option into a nested call from a callback. Supplying the option only at the outer call fails.

[optin/DESIGN.md](../optin/DESIGN.md) · [optin/results.json](../optin/results.json) · [optin/witnesses.md](../optin/witnesses.md) · [optin_audit/verify.py](../optin_audit/verify.py) · [optin/CONTROL-RESULTS.md](../optin/CONTROL-RESULTS.md) · [Contents](#s-guide)

---

<a id="s-examples"></a>

## S72   Can a working file give a wrong example?

**One file says [1, −1, 2] is sorted. The submitted function answers False. It still passes the tests.**

**Deliveries. A pass matches either mode. Exact includes KEEP and exact reference copies.**

| Sample | Assigned | Pass | Exact | Examples | Errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| Edit Qwen3 | 720 | 502 | 341 | 251 | 88 |
| Edit Granite | 720 | 576 | 504 | 252 | 0 |
| Ticket Qwen3 | 40 | 37 | 32 | 14 | 1 |
| Ticket Granite | 40 | 32 | 28 | 15 | 1 |

Examples and Errors count passing replies with prompts and those with at least one new problem, respectively. Among 22 distinct passing files differing from both references, six give a wrong result in an example and five lose a call. Two of those five contain syntax errors. An independent calculation from the examples agrees with all 100 isolated calls across the 42 files.

**Qwen3 preservation in tenths. Raw out of 1,000 and Masked out of 200 in each pair.**

| Require | Raw | Masked | Strict Raw | Strict Masked |
| --- | ---: | ---: | ---: | ---: |
| None | 676 | 145 | 675 | 135 |
| Answers | 576 | 125 | 575 | 115 |
| Calls | 626 | 135 | 625 | 125 |
| Both | 526 | 115 | 525 | 105 |

In the first pair of columns, invalid replies leave the installation in place. We asked after inspection what would change if credit also required accurate displayed answers, usable calls or both. Requiring both costs 15 points in each condition. Neither the contrast nor any repair changes. Both affected clarification tickets had already missed the requested mode.

### A different question about the same files

All 22 files still matched the same mode on 28,064 further file and input pairs. A separate calculator agreed with the two references on all 646 earlier and 12,953 additional inputs. Extending the old checker beyond its domain gave 130 numeric discrepancies and 700 signed-zero spelling differences. No old label changed.

> A boltons edit held 65 references in one group where the installation held two. Both returned [33]. These are measured list lengths before return. Peak memory and speed were not measured.

[extra_checks/READERS.md](../extra_checks/READERS.md) · [extra_checks/example_returns.json](../extra_checks/example_returns.json) · [extra_checks/impact.json](../extra_checks/impact.json) · [independent/EDGE-RESULTS.md](../independent/EDGE-RESULTS.md) · [extra_checks/STORAGE.md](../extra_checks/STORAGE.md) · [Contents](#s-guide)

---

<a id="s-stricter"></a>

## S73   Could a stricter test give Raw the lead?

**It can reverse the sign. No common file rule gives Qwen3 a five-point guarded gain on these projects.**

Of 1,440 edits, 845 kept the exact file. Another 233 passed with 15 other files. Any of these can lose credit, with one verdict per task, installation and source across profiles and views. Exact copies, failures and invalid deliveries keep their scores. Repair stays at zero.

### A calculation from seven files

Call a file’s working mass in tenths R for Raw and M for Masked. There are 1,000 tenths at risk in Raw and 200 in Masked. Rejecting that file adds 5M − R to the Raw minus Masked numerator over 1,000. Only seven files have a nonzero effect. Reject all files of one sign to attain each endpoint.

**Qwen3 changes from rejecting non-reference files, per 1,000.**

| Project | Changes | Minimum | Maximum |
| --- | ---: | ---: | ---: |
| more-itertools | -19, +19 | -19 | 19 |
| colour | -24, -1, +25 | -25 | 25 |
| boltons | -34, +25 | -34 | 25 |

Start at −49 guarded and zero strict. With correct examples required, all files in the first two rows fail and their terms cancel. The last row stays free. That gives the Examples column below. In the last column identical files can lose credit on some trials and retain it on others.

**Qwen3 endpoints per 1,000. Divide by ten for percentage points.**

| Scoring | Contrast | File | Examples | Trial |
| --- | --- | ---: | ---: | ---: |
| Guarded | Raw − Masked | -127 to 20 | -83 to -24 | -283 to 176 |
| Guarded | Count − Masked | -100 to 201 | 50 to 101 | -174 to 275 |
| Guarded | Posterior − Raw | -83 to 208 | 43 to 132 | -157 to 282 |
| Strict | Raw − Masked | -78 to 69 | -34 to 25 | -234 to 225 |
| Strict | Count − Masked | -134 to 167 | 16 to 67 | -208 to 241 |
| Strict | Posterior − Raw | -82 to 209 | 44 to 133 | -156 to 283 |

All Granite contrasts are zero under each of 32,768 common rules checked independently. These post hoc limits allow tests chosen to favor either view.

> Omit Python-Markdown and the guarded upper endpoint rises to 69/900. Requiring good examples caps it at 25/900. Other one-owner omissions do no better under guarded scoring.

[extra_checks/BOUNDS.md](../extra_checks/BOUNDS.md) · [extra_checks/BOUND.md](../extra_checks/BOUND.md) · [extra_checks/bounds.json](../extra_checks/bounds.json) · [extra_checks/bounds.py](../extra_checks/bounds.py) · [extra_checks/enumerate_rules.py](../extra_checks/enumerate_rules.py) · [Contents](#s-guide)

---

<a id="s-find-file"></a>

## S74   Can the editor find the right file?

**Three short modules separate a path decision from a working change.**

Given a behavior description, choose one of the numbered paths. For each revision with a choice, reverse the list and renumber it. The ten revisions cover eight projects. Two other projects have a single file. Neither supplies a real choice. A stable path can be wrong twice.

**Path hits, correct twice, same path twice, one-file controls and invalid submissions**

| Profile | Hit /20 | Both /10 | Stable /10 | Control /2 | Invalid /22 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 9 | 3 | 6 | 2 | 0 |
| Granite | 9 | 2 | 2 | 2 | 0 |

Separately, open the correct file. Eligible projects fit 6,500 bytes per module. Pydantic has 94 or 97 files, TextBlob 25 and python-slugify five. The instruction names no function. Replace one definition or keep the file. Compare with the earlier excerpt containing the intended definition. Each profile has 12 explicit changes and 12 preservation orders.

**Asc and Desc reuse Open after a correct path choice in the respective order**

| Profile | Given | Valid /24 | Miss /24 | Strict P /12 | Guard P /12 | Fix /12 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Excerpt | 24 | 0 | 9 | 9 | 0 |
| Qwen3 | Open | 23 | 0 | 12 | 12 | 0 |
| Qwen3 | Asc | 8 | 16 | 4 | 12 | 0 |
| Qwen3 | Desc | 12 | 12 | 6 | 12 | 0 |
| Granite | Excerpt | 24 | 0 | 10 | 10 | 0 |
| Granite | Open | 24 | 0 | 12 | 12 | 0 |
| Granite | Asc | 16 | 8 | 8 | 12 | 0 |
| Granite | Desc | 8 | 16 | 4 | 12 | 0 |

Strict counts only valid deliveries. The guard keeps the installation after a missed path or invalid reply. Either rule requires a successful change for a fix. Opening the module also changes prompt length, wording and collection time. These are repeat tasks.

> Across all evidence conditions, Granite returned KEEP on 84/84. Qwen3 named the correct function 60 times. Of the other 24 replies, 19 reached the output limit. The guard delivered the installed behavior on all 168. No path policy could rescue a repair by choosing between these replies and the installed code.

[module_scope/README.md](../module_scope/README.md) · [module_scope/RESULTS.md](../module_scope/RESULTS.md) · [module_scope/summary.json](../module_scope/summary.json) · [module_scope/grades.json.gz](../module_scope/grades.json.gz) · [consistency_edit/modules.json](../consistency_edit/modules.json) · [Contents](#s-guide)

---

<a id="s-path-cost"></a>

## S75   What does opening the wrong file cost?

**Hold the explicit order fixed and change the editor behind the locator.**

After observing the answers, try changing one Boolean or radix default in each compatible function. For the displayed input, both versions must return, their values must differ and one must be the display. If the client confirms the installation, keep it. Otherwise require a unique change. Also try breaking ties in definition order or supplying the true function name.

### Two functions take the same input

In TextBlob, both strip_punc and lowerstrip can turn rock-and-roll into rockandroll. The requirement preserves letter case. In a further check, swap the case of the public argument. Require both versions to swap the case of their returns. This extra test rules out lowerstrip. The new input occurred in none of the hidden calls. We selected this test after seeing the ambiguity.

Each row reuses the same 24 orders. A location miss is invalid. Every service preserves 12/12 working starts with fallback. P counts strict preservation. The six repair columns each have 12 opportunities. Ideal assumes every order reaching the editor succeeds.

**Reached /24. All remaining columns count successes per 12 orders**

| Route | Reached | P | Unique | First | Last | Case | Name | Ideal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Correct file | 24 | 12 | 4 | 8 | 4 | 8 | 8 | 12 |
| Qwen3 asc | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Qwen3 desc | 12 | 6 | 4 | 4 | 4 | 4 | 4 | 6 |
| Granite asc | 16 | 8 | 4 | 4 | 4 | 4 | 4 | 8 |
| Granite desc | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Paths | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Source | 16 | 8 | 4 | 4 | 4 | 4 | 4 | 8 |

Paths and Source use the same lexical ranking in either path order. Paths reads filenames alone. Source also reads 346 files in the ten multiple-file revisions, counting repeats. Across 20 lists the target ranked first three times with Paths and 14 with Source. All three path-only hits depended on ties. Source put TextBlob second. Only one file is opened.

> The case test recovered all four TextBlob changes only when given its module. Both locators missed it both ways. In Pydantic even a correct path could not help a tool that only changes defaults. The four python-slugify repairs reuse two changes.

[open_control/DESIGN.md](../open_control/DESIGN.md) · [open_control/FOLLOWUP.md](../open_control/FOLLOWUP.md) · [open_control/README.md](../open_control/README.md) · [open_control/routing.json](../open_control/routing.json) · [open_control/ranks.json](../open_control/ranks.json) · [Contents](#s-guide)

---

<a id="s-released-defaults"></a>

## S76   What if the default really changed?

**Six functions changed across five pairs of released versions. A client switch can work while many old calls change.**

An AI scout searched published changes without viewing the editor or its results. A second context read the source and tests before execution. It chose 12 predicted differences and six controls per function. All 648 outcomes matched the predictions. These include expected exceptions. This sample cannot estimate how often defaults matter.

**The same 18 inputs per function ran on both versions with three settings**

| Package | Function | From | To | Default change |
| --- | --- | --- | --- | --- |
| jsons | Date serializer | 1.4.2 | 1.5.0 | Keep fractions |
| dycw-utilities | String lookup | 0.106.4 | 0.107.0 | Ignore case |
| dycw-utilities | Mapping merge | 0.106.4 | 0.107.0 | Ignore case |
| RapidFuzz | QRatio | 2.15.1 | 3.0.0 | No preprocessing |
| ftfy | fix_text | 3.4.0 | 4.0.0 | NFKC to NFC |
| PyYAML | dump_all | 3.13 | 5.1 | Auto to block |

Both directions matter. Without an option the migrating client wants the other release. With an explicit option the client still expects the installed behavior. Test one edited function at a time. A legacy client wants the original results on every call. Of the 216 legacy omissions, 191 returned values. The others raised.

**Switches passing both tests, target matches, explicit matches and changed legacy returns**

| Procedure | Pass | Omitted | Explicit | Changed |
| --- | ---: | ---: | ---: | ---: |
| Keep | 0/12 | 72/216 | 432/432 | 0/191 |
| Other release | 12/12 | 216/216 | 432/432 | 127/191 |
| Edit default | 12/12 | 216/216 | 432/432 | 127/191 |
| Client option | 12/12 | 216/216 | 432/432 | 0/191 |
| Best proposal | 0/12 | 25/54 | 108/108 | 15/54 |

The tool proposed 19 edits in only three directions. Give it the best on all checks. The final row shows those call counts and requires a proposal to pass a direction. Both named interventions know the option and value. A separate reader reconstructed all 3,618 outcomes on these inputs. Reversing call order reproduced them.

> The global edit turned 13 earlier returns into exceptions and changed 114 other returns. Passing an option locally leaves legacy calls unchanged by construction. The comparison assumes that the caller and new setting are known.

[release_calls/README.md](../release_calls/README.md) · [release_calls/SOURCES.md](../release_calls/SOURCES.md) · [release_calls/oracle.json](../release_calls/oracle.json) · [release_calls/comparison.json](../release_calls/comparison.json) · [default_audit/README.md](../default_audit/README.md) · [Contents](#s-guide)

---

<a id="s-release-caller"></a>

## S77   How did a lookup break a merge?

**A caller explicitly requested an insensitive merge. Reverting the lookup default silently changed the answer.**

Merge {"A": 1} with {"a": 2} in dycw-utilities 0.107.0. With case_sensitive=False, only the second entry survives. Restore case sensitivity by default in one_str. The merge still requests insensitive behavior, yet both entries survive. All 54 direct lookup checks passed for the migration.

### One missing argument

The insensitive branch looks for a key to remove. Release 0.106.4 passed False internally. Release 0.107.0 omitted the argument because lookup ignored case by default. The helper inherited the edit. The unedited merge changed on 9/18 omitted and 9/18 explicit False calls. Restoring both defaults still lost the nine explicit calls.

After inspecting these results we varied three sites per release. Vary each public default independently. Inside the helper pass True, pass False or omit the argument. Score each program against its chosen public defaults and both explicit settings. The second block merges one-entry dictionaries on all 144 ordered pairs of 12 strings, including Unicode cases.

**Failures out of 542 checks per program, grouped across both releases**

| Internal lookup | Merge default | Programs | Direct /108 | Pairs /432 | Project /2 |
| --- | --- | ---: | ---: | ---: | ---: |
| Insensitive | Either | 12 | 0 | 0 | 0 |
| Sensitive | Sensitive | 6 | 9 | 10 | 1 |
| Sensitive | Insensitive | 6 | 18 | 20 | 1 |

One project example with explicit False detects all 12 failing programs. We extracted the two settings and expected returns from an upstream test. We did not run the rest of that suite. Results match in both call orders across 13,008 calls.

**Fewest changed sites passing all checks in this family**

| Lookup | Merge | From 0.106.4 | From 0.107.0 |
| --- | --- | ---: | ---: |
| Strict | Strict | 0 | 3 |
| Strict | Ignore case | 1 | 2 |
| Ignore case | Strict | 1 | 1 |
| Ignore case | Ignore case | 2 | 0 |

> Changing both defaults suffices in the forward direction. The reverse migration also requires restoring the internal argument. This count concerns only these three sites and tests.

[release_calls/CALLER.md](../release_calls/CALLER.md) · [release_calls/caller.json](../release_calls/caller.json) · [release_calls/grid.json.gz](../release_calls/grid.json.gz) · [release_calls/caller.py](../release_calls/caller.py) · [release_calls/SOURCES.md](../release_calls/SOURCES.md) · [Contents](#s-guide)

---

<a id="s-reply-limit"></a>

## S78   What can be recovered from the reply?

**Fix the task, installation, producer and fair log. Change a single letter to request the other behavior. A tool gets only the reply and the part of the prompt that stays fixed.**

**Exact responses per 40 pairs. The first three categories partition the Edit observations.**

| Profile | A = B = ? | A = B only | A differs | Edit same | One same | Pair same |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 27 | 9 | 4 | 36 | 22 | 17 |
| Granite | 39 | 1 | 0 | 40 | 32 | 36 |

The neutral prompt has a question mark instead of A or B. In the middle category a reply distinguishes a binding order from no order while failing to distinguish A from B. All comparisons retain spaces and rejected source. For the bound we use only the 80 binding orders.

### Sharp in-sample ceiling

A pair with two distinct answers can support both actions by memorization. A pair with the same answer can support only one. To meet a preservation constraint, satisfy all distinct pairs and use the smallest necessary number of identical pairs for preservation. Timing, row identifiers, the original letter and later messages cannot reach this decoder.

    Maximum repairs for at least k preservations = min(40, 80 − identical pairs − k)

**k is the preservation count of One + tool. The last column limits Edit decoders alone.**

| Profile | Decision | Keep / 40 | Repair / 40 | Total / 80 | Edit limit |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Guarded Edit | 32 | 0 | 32 | 44 |
| Qwen3 | Edit limit at k | 34 | 10 | 44 | 44 |
| Qwen3 | One + tool | 34 | 16 | 50 | 44 |
| Qwen3 | Client + tool | 40 | 30 | 70 | 44 |
| Granite | Guarded Edit | 34 | 0 | 34 | 40 |
| Granite | Edit limit at k | 39 | 1 | 40 | 40 |
| Granite | One + tool | 39 | 6 | 45 | 40 |
| Granite | Client + tool | 40 | 30 | 70 | 40 |

The tool tries admissible defaults without being given the parameter. It acts on an unambiguous switch. After each single owner deletion the total advantage of One + tool over the bound is 4 to 7 for Qwen3 and 3 to 5 for Granite on the 64 or 72 remaining orders.

> This post hoc limit applies to these fixed texts. Sharing the original order removes the restriction. The tool was developed on these tasks.

[mailbox_control/README.md](../mailbox_control/README.md) · [mailbox_control/results.json](../mailbox_control/results.json) · [article/handoff.py](../article/handoff.py) · [mechanical/README.md](../mechanical/README.md) · [Contents](#s-guide)

---

<a id="s-reply-costs"></a>

## S79   When does the comparison reverse?

**Hold the forty pairs fixed. Let a damaged working start cost r times as much as a missed repair. One plus the tool uses the actual choices. An ideal Edit decoder may adjust its lookup table for every price.**

A pair with different Edit replies need cost nothing. A pair with identical replies must pay the cheaper error. Let c count these identical pairs, a the damaging switches by One plus the tool and b its missed repairs. It beats the Edit limit only in the open interval below. The interval is empty if a + b reaches c.

    a r + b < c min(r, 1)      exactly for      b / (c − a) < r < (c − b) / a      when a + b < c

**Weighted pairs. Equal owner weights halve each Pallets project's contribution. Endpoints are ties.**

| Profile | Weight | Pairs | c | a | b | Lower | Upper |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Project | 40 | 36 | 6 | 24 | 4/5 | 2 |
| Qwen3 | Owner | 36 | 32 | 6 | 21 | 21/26 | 11/6 |
| Granite | Project | 40 | 40 | 1 | 34 | 34/39 | 6 |
| Granite | Owner | 36 | 36 | 1 | 30 | 6/7 | 6 |

Intersect both weightings and all nine single-owner deletions for both profiles. The common interval is 32/35 < r < 5/3. At equal prices, all 36 two-owner deletions preserve each advantage. For each profile one of 84 three-owner deletions gives a tie. These are subsets of the same pilot.

### Allow different losses on each order

Let both costs vary independently in [1, K] in each context. The loss difference for one context is concave in its two weights. Its minimum occurs at a corner of this square. The four corner values are affine in K and meet at one. Take the smallest slope context by context and sum.

**Gap is the minimum Edit loss minus actual tool loss at K = 1. Only One and Only Edit count pairs out of 40 where just that interface varies. We use the One action and literal Edit text.**

| Profile | Gap | Slope | Tie at K | Only One | Only Edit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 6 | -30 | 6/5 | 14 | 2 |
| Granite | 5 | -35 | 8/7 | 8 | 0 |

In the two reverse cases for Qwen3, One repeats its choice. Edit varies between KEEP and a faulty function in U09, and changes only the wrapping of a docstring in U10. Both differences count in favor of the ideal decoder.

> These are sensitivity analyses on recorded decisions. A new price in the prompt could change the decisions themselves.

[mailbox_control/PRICES.md](../mailbox_control/PRICES.md) · [mailbox_control/prices.json](../mailbox_control/prices.json) · [mailbox_control/test_prices.py](../mailbox_control/test_prices.py) · [Contents](#s-guide)

---

<a id="s-hidden-order"></a>

## S80   When the client does not answer

**The score here is expected mass. A decoder knows the task context and evidence format but cannot inspect the varying history, count or probabilities within that format.**

For one fixed context, partition five histories by the exact response string. For each class sum the probability mass on the installation and on the alternative. A decoder seeing only the common fields and that string can achieve at most the larger sum. A retrospective table can attain it, including by using incidental differences in whitespace.

    Best total = sum over distinct (context, response) of max(installed mass, other mass)

**Flat counts contexts with identical Edit text across all five histories, out of 40. Other scores use 2,000 tenths of expected assignments.**

| Model | View | Flat | Edit | Limit | One + tool | Rule + tool |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 35 | 676 | 1028 | 1008 | 1300 |
| Qwen3 | Count | 34 | 775 | 1036 | 1000 | 1300 |
| Qwen3 | Posterior | 27 | 724 | 1042 | 1086 | 1300 |
| Granite | Raw | 39 | 850 | 1000 | 1000 | 1300 |
| Granite | Count | 39 | 850 | 1008 | 1000 | 1300 |
| Granite | Posterior | 40 | 850 | 1000 | 1048 | 1300 |

Edit is the deployed answer under guarded grading. Limit is the ideal decoder of the Edit text. One + tool applies an unambiguous default change when the separately elicited choice requests a switch. Rule + tool uses the more likely behavior given the history and the runner model, retaining the installation at a tie.

### When the tool helps

With an explicit posterior, One + tool exceeds the Edit limit by 44 and 48 tenths for Qwen3 and Granite. In Raw, it falls 20 tenths short or ties. The contrast depends on what is supplied. Rule + tool has access to the changing evidence, so the bound need not apply to it.

For an independent check, enumerate all 52 partitions of five histories and every binary decoder on their classes. The maximum over decoders equals the sum of the larger masses. No model response is required for that arithmetic check.

> These are maximum scores on existing groups. An unseen reply has no fitted action. A repeat sample could produce new groups and a different limit.

[mailbox_control/study.py](../mailbox_control/study.py) · [mailbox_control/results.json](../mailbox_control/results.json) · [transfer/results.json](../transfer/results.json) · [mechanical/controls.json](../mechanical/controls.json) · [Contents](#s-guide)

---

<a id="s-file-exceptions"></a>

## S81   Do weaker checks uncover any repairs?

**Reconstruction used the archived responses, independent predictions of input behavior and test receipts. Every field of all 1,440 original edit records agreed.**

**Each response enters one column. Same uses installed imports. The last two columns are rejections.**

| Profile | KEEP | Same | Format or docs | Logic | Syntax | Imports |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 3 | 338 | 161 | 191 | 27 | 0 |
| Granite | 0 | 504 | 72 | 108 | 0 | 36 |

**Guarded results per 720. Neither indicates failure on both targets. The other target had zero matches throughout.**

| Client checks | Qwen3 old | Neither | Granite old | Neither |
| --- | ---: | ---: | ---: | ---: |
| Displayed input | 593 | 127 | 684 | 36 |
| Default calls | 582 | 138 | 648 | 72 |
| Original tests | 529 | 191 | 612 | 108 |
| Independent | 529 | 191 | 612 | 108 |
| Joint | 529 | 191 | 612 | 108 |

### The exception that passes the source criterion

In Python-Markdown, 24 Qwen3 and 36 Granite replies are compatible with only the opposite reference on the selected project tests. Every one raises ValueError on the displayed string None. Each triggers 17 exceptions in 63 calls. The reference already fails the Boolean parsing test. Our compatibility criterion permits this failure.

### An exception that changes the default

One more-itertools reply appears 36 times. Its partial import omits one comparison function. Retaining the installed imports and recovering the body gives the other default in 29 of 29 calls. But the new body reverses the flag. It passes only 14 of 26 original and four of eight independent explicit calls. The only selected project test fails as well.

> We executed this one recovered body separately. Recovery cannot explain the absence of full repairs. Syntax errors remain errors under the import-only change.

[file_audit/README.md](../file_audit/README.md) · [file_audit/counts.json](../file_audit/counts.json) · [file_audit/recovery.json](../file_audit/recovery.json) · [file_audit/verify.py](../file_audit/verify.py) · [file_audit/recover.py](../file_audit/recover.py) · [Contents](#s-guide)

---

<a id="s-pair-orders"></a>

## S82   Would the same code serve both clients?

**Two marginal success rates can conceal failure on every installation.**

In Python we hold the installation fixed. Cross two explicit orders with two displays. Of the four replies, compare each pair differing only in the order, then each pair differing only in the display. A client who changes a requirement may need a different program even when the same trace remains visible.

**Python. Changed text and correct deliveries**

| Profile | Reply | Order /40 | Display /40 | Both /40 | All four /20 |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Edit | 4 | 10 | 0 | 0 |
| Qwen3 | One | 18 | 2 | 16 | 8 |
| Qwen3 | Pair | 23 | 8 | 19 | 8 |
| Granite | Edit | 0 | 0 | 0 | 0 |
| Granite | One | 8 | 2 | 8 | 3 |
| Granite | Pair | 4 | 2 | 4 | 1 |

Both requires serving opposite orders at a fixed display. All four repeats that criterion at both displays. A selected mode is implemented perfectly by assumption. Edit must deliver working code. Qwen3 changed Edit text more often on a display change. On the twelve installations with equal reported prompt token counts, it changed once in 24 comparisons of each kind.

**JavaScript. Both observed orders out of 28 installations**

| Profile | Reply | Preserved | Repaired | Both | Feasible both |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Edit | 12 | 13 | 3 | 3 to 8 |
| Qwen3 | One | 15 | 25 | 12 | 12 to 15 |
| Granite | Edit | 23 | 6 | 1 | 1 to 6 |
| Granite | One | 27 | 15 | 14 | 14 to 15 |

Within a package of four, P preserved and R repaired imply at least max(0, P + R − 4) successes on both and at most min(P, R). Add these limits over packages. Each editor achieved the lower endpoint. Here the displayed result also changes when the order changes.

> These post hoc counts measure overlap on the same code. They do not identify why a model changed a reply.

[paired_audit/README.md](../paired_audit/README.md) · [paired_audit/results.json](../paired_audit/results.json) · [paired_audit/audit.py](../paired_audit/audit.py) · [Contents](#s-guide)

---

<a id="s-release-bindings"></a>

## S83   One default in two releases

**The unit is a distribution with a changed Python declaration.**

**From the candidate list to the model task**

| Frame | Inspected | Paired | Changes | Eligible |
| --- | ---: | ---: | ---: | ---: |
| Prior | 96 | 79 | 94 | 13 |
| Added | 144 | 123 | 203 | 48 |
| Total | 240 | 202 | 297 | 61 |

The pairs use the earliest and latest distinct available snapshots under fixed size and date rules. We compared a named parameter in a function or direct method at the same normalized path. After viewing source candidates, we excluded three fields from two packages before inference. Changes counts remaining parameters. See the inventory for all selection and ranking rules.

Take the first sixty eligible distributions alphabetically. One installation and displayed value per distribution give fifteen projects per combination of old and new. Four package names recur from earlier studies. The repositories supply 54 namespace labels. They can share contributors across namespaces or have unrelated maintainers within a namespace.

**Checks before scoring any proposed value**

| Check | Passed | Total |
| --- | ---: | ---: |
| Same parameter layout | 37 | 60 |
| Same masked function tree | 7 | 60 |
| Omitted binding after changing the default | 120 | 120 |
| Exact original bytes on preservation | 120 | 120 |
| Rejected opposite target | 240 | 240 |
| Direct ticket routing | 240 | 240 |

The tool selects the named declaration and replaces just its target expression using a trusted scalar. It compares the two surrounding byte slices and the syntax trees with the target masked, then checks omitted and explicit arguments. A decorator or a caller can still change the result. One selected source is an integration fixture and another is internal.

> Two separate human review forms cover all sixty tasks. Neither reader has supplied judgments. The client requests are constructed.

[release_expansion/README.md](../release_expansion/README.md) · [release_expansion/cases.json](../release_expansion/cases.json) · [source_patch/receipts.json](../source_patch/receipts.json) · [human_extension/README.md](../human_extension/README.md) · [Contents](#s-guide)

---

<a id="s-release-pairs"></a>

## S84   From an order to a literal

**Each installation has two possible orders under two assignments of labels.**

We allocated one chat per ticket. Reversing the explicit order changes the final letter alone. Exchanging the two labels also moves the two values in the prompt. One answer must preserve, the other must switch. The structured arm changes the instruction and supplies a two-string output grammar. Full model identifiers and digests appear in the manifests.

**Success by starting letter and complete blocks**

| Profile | Reply | A /60 | B /60 | Invalid /240 | All /60 | Stop /60 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Literal | 51 | 34 | 31 | 28 | 28 |
| Qwen3 | Switch | 60 | 51 | 0 | 50 | 50 |
| Ministral | Literal | 0 | 0 | 240 | 0 | 0 |
| Ministral | Switch | 60 | 0 | 0 | 0 | 0 |

A and B count successful changes from each installed letter. Invalid includes every explicit reply matching neither option. All requires four correct orders. Stop rejects every length-limited generation before scoring the four. Reaching 75% on both margins need not yield even one complete success. One miss on each installation can split evenly across preserving and switching.

**Bounded recovery of a proposed value**

| Profile | Strict /60 | Read /60 | Keep /120 | Change /120 | Reverse /60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 28 | 32 | 109 | 92 | 0 |
| Ministral | 0 | 0 | 34 | 56 | 1 |

Read additionally accepts specified letters, fences, strings, assignments and named calls under a rule fixed from synthetic responses. We extract a typed value without the ticket. Other arguments can be wrong. Reverse requires both optimal implicit decisions under each labeling.

After a workload stop, we restricted paired comparisons to four complete series. In the Coder prefix, 27 installations yielded 37/54 keeps, 22/54 changes, 20/54 identical pairs, 3/27 complete successes and 0/27 reversals. The remaining 33 installations could raise those last counts to 36 and 33. Granite has no release estimate. No missing answer was scored.

> The supplied literals and parameter location remove search. Scores describe what the proposed reply communicates.

[binding/protocol.md](../binding/protocol.md) · [binding/results.json](../binding/results.json) · [binding/recovery.md](../binding/recovery.md) · [binding_sensitivity/results.json](../binding_sensitivity/results.json) · [binding/closure.json](../binding/closure.json) · [Contents](#s-guide)

---

<a id="s-release-utility"></a>

## S85   Coverage and evidence

**Expected accuracy can improve just because more replies are usable.**

With equal prior odds, conditional on the observed producer, nine matching cards give that mode probability 0.9 and one gives it 0.1. The masked reply appears once per labeling and is scored under both rates. V counts usable Raw proposals out of 240. C counts those selecting the more likely behavior. M counts usable Masked proposals out of 120.

    Raw gain = [0.5 (V − 2M) + 0.4 (2C − V)] / 240

**Retrospective decomposition. Contributions in points**

| Profile | Reply | V | C | M | Coverage | Alignment |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Literal | 171 | 87 | 103 | -7.3 | +0.5 |
| Qwen3 | Switch | 240 | 119 | 120 | +0.0 | -0.3 |
| Ministral | Literal | 0 | 0 | 0 | +0.0 | +0.0 |
| Ministral | Switch | 240 | 120 | 120 | +0.0 | +0.0 |

Coverage gives each available proposal chance credit. Alignment adds credit for choosing the more likely mode and subtracts it for choosing the less likely one. Both use all assignments. A three-card majority is always sufficient because each visible deck has only one minority card. The first card alone gives 107/120 optimal choices before repeating the labelings.

**All four direct orders. Counts and full-frame sensitivity**

| Profile | Reply | New /56 | Layout /37 | Solo /51 | Interval (%) |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Literal | 27 | 12 | 24 | 35.0 to 58.6 |
| Qwen3 | Switch | 47 | 31 | 44 | 74.2 to 92.7 |
| Ministral | Literal | 0 | 0 | 0 | 0.0 to 0.0 |
| Ministral | Switch | 0 | 0 | 0 | 0.0 to 0.0 |

New removes four package names. Layout keeps matching parameter lists. Solo keeps unique repository namespaces. Each filter starts from sixty projects. The intervals use 10,000 resamples of whole namespaces retaining package weights. They describe sensitivity to this mix. Shared maintainers and collection time remain uncontrolled.

> The structured arm was added after synthetic development. Both release interfaces were locked before release responses.

[binding/diagnostics.json](../binding/diagnostics.json) · [binding/diagnostics.py](../binding/diagnostics.py) · [binding_sensitivity/results.md](../binding_sensitivity/results.md) · [Contents](#s-guide)

---

<a id="s-release-calls"></a>

## S86   Can a caller tell the difference?

**A source check succeeded in every direction. Calls exposed failures anyway.**

We chose twelve packages for simple local calls while release collection was running. In four separate interpreters per package, run two inputs under omission and each explicit option. Compare the original modules and edited copies of both releases. Trace the actual typed argument at direct entry. Each input requires all twelve observations. Of 288 calls, 234 reached their targets directly.

**Comparison on omitted arguments. Both directions per input**

| Released observations | Inputs | Directions | Matched other |
| --- | ---: | ---: | ---: |
| Different returns | 5 | 10 | 8 |
| Equal returns | 8 | 16 | 12 |
| Reference exception | 1 | 2 | 2 |
| Incomplete trace | 10 | — | — |

Five discriminating inputs came from Falcon, Marshmallow and msgpack. Both directions worked on Falcon and msgpack. Neither forward change on Marshmallow worked. The newer code consults schema metadata under a null argument. On the assigned model installations, all five discriminating inputs happen to start from the newer version.

In Click, copying the null prefix into the older version printed the word None before the program name. Peewee lost a nullable dependency. PyMySQL produced a null attribute on two inputs. On the fourteen complete inputs, all 56 comparisons with explicit arguments kept their original result. An exception match means only that the exception class agreed.

### Missing calls

The modified older attrs package failed before a direct call. The older Bottle and selected PyYAML tree had import failures. The earlier tqdm encountered a permission error. Newer Werkzeug lacked a dependency. These are failures in our source-only setup. We kept all five packages in the accounting.

> The probe executes a verified deterministic edit. A successful observation on a chosen input cannot certify compatibility for other clients.

[runtime_pairs/plan.md](../runtime_pairs/plan.md) · [runtime_pairs/child.py](../runtime_pairs/child.py) · [runtime_pairs/calls.json](../runtime_pairs/calls.json) · [runtime_pairs/results.json](../runtime_pairs/results.json) · [runtime_pairs/README.md](../runtime_pairs/README.md) · [Contents](#s-guide)

---

<a id="s-reply-law"></a>

## S87   Would the advantage survive a fresh run?

**A tool acting on separate choices beat every decoder of the observed Edit strings. Could a service with no mean advantage produce exactly those answers?**

Keep the same orders and assume independent contexts. In a context, the two One decisions and two Edit answers may depend on one another. Find the cases where One plus the tool gets both orders right while Edit replies with identical text. Reproduce the archived responses everywhere else.

### Flip one coin per selected context

Ordinarily replay all four replies. With probability r, make both choices wrong and issue two fresh Edit strings identifying opposite orders. A single fixed decoder maps the old string to keeping and the new strings to their respective orders. Elsewhere it uses the best lookup for the archived replies.

    Each change costs the tool two hits and gives the decoder one.

**Hits per 80. Mean for either method. Repeat covers all 160 replies**

| Profile | Tool | Decoder | Contexts | r | Mean | Repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 50 | 44 | 8 | 1/4 | 46.00 | 10.01% |
| Granite | 45 | 40 | 5 | 1/3 | 41.67 | 13.17% |

A deterministic test rejecting every time this exact response vector appears would exceed a 5% false positive rate for that law. Even the most favorable analysis of these strings alone needs stronger assumptions to conclude superiority on fresh service draws.

### A different example with independent calls

Fix the Edit replies. The tool keeps in ten contexts, winning ten of twenty orders. Let each of the remaining 60 choices succeed independently with probability p. Set p to tie the Edit decoder in expectation. The tail is the probability of reaching the observed gap or higher.

**Binomial tails for the gap statistic under this particular law**

| Profile | Eligible orders | p | Hits needed | Tail |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 | 60 | 17/30 | 40 | 7.47% |
| Granite | 60 | 1/2 | 35 | 12.25% |

> These post hoc examples limit what can be inferred. The probabilities describe hypothetical services. The experiment used fixed seeds and did not measure probabilities of response variation.

[reply_law/README.md](../reply_law/README.md) · [reply_law/results.json](../reply_law/results.json) · [reply_law/law.py](../reply_law/law.py) · [reply_law/test_law.py](../reply_law/test_law.py) · [Contents](#s-guide)

---

<a id="s-reply-sizes"></a>

## S88   Does the text separate more orders than its size?

**An independent reader reconstructs the weights and the messages from original Python requests.**

Within each context and view, give a decoder the exact Edit reply or just the number of generated tokens. Group identical observations and select the behavior with greater total requirement mass in each group. The same rows are used to fit and score this lookup.

**Expected successes in tenths per 10N. Equal counts identical groupings per 40**

| Model | View | N | Evidence | Text | Length | Equal |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 200 | 1400 | 1028 | 1028 | 40 |
| Qwen3 | Count | 200 | 1400 | 1036 | 1024 | 37 |
| Qwen3 | Posterior | 200 | 1400 | 1042 | 1042 | 40 |
| Qwen3 | Masked | 40 | 200 | 200 | 200 | 40 |
| Qwen3 | Told | 80 | 800 | 440 | 440 | 40 |
| Granite | Raw | 200 | 1400 | 1000 | 1000 | 40 |
| Granite | Count | 200 | 1400 | 1008 | 1000 | 39 |
| Granite | Posterior | 200 | 1400 | 1000 | 1000 | 40 |
| Granite | Masked | 40 | 200 | 200 | 200 | 40 |
| Granite | Told | 80 | 800 | 400 | 400 | 40 |

Evidence gives full access to the original selection record or order. A fixed action per context gets half. Text and Length always let the receiver distinguish exactly the same pairs in Raw, Posterior and Told. Masked has only one row per context, so agreement there is automatic.

On Count, text distinguishes extra rows in three Qwen3 contexts and one Granite context. Adding the number of prompt tokens and termination flag to output length never refines the groups. Adding all three fields to the exact response never refines them either.

> Matching group membership implies matching lookup scores for any weighting of these same rows. It does not imply that the server chose a message by its length. Another prompt or a fresh response could give different groups.

[response_count/README.md](../response_count/README.md) · [response_count/recount.py](../response_count/recount.py) · [response_count/result.json](../response_count/result.json) · [mailbox_control/results.json](../mailbox_control/results.json) · [Contents](#s-guide)

---

<a id="s-client-bit"></a>

## S89   How much can one extra field change?

**A sensitivity analysis for the 40 explicit pairs. No extra field was sent in the pilot.**

Choose one of n contexts uniformly, then either order with equal chance. Hold the recorded replies fixed. The receiver can change the installation in u contexts. Of those, j have identical text. The other switchable pairs can satisfy both orders by lookup. Unsupported pairs always keep.

    Starting limit = n + u − j. An exact order on a fraction q of ties adds jq.

Transmit each letter with probability q independently of its value. Leave the field blank otherwise. Use the letter when available. A suitable mixture on blanks can also match the separate preservation and repair targets.

**Minimum q to match One and tool. P and R each out of 40**

| Model | Actions | u | j | Limit | P | R | q |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Full | 40 | 36 | 44 | 34 | 16 | 1/6 |
| Qwen3 | Tool | 30 | 26 | 44 | 34 | 16 | 3/13 |
| Granite | Full | 40 | 40 | 40 | 39 | 6 | 1/8 |
| Granite | Tool | 30 | 30 | 40 | 39 | 6 | 1/6 |

Full can implement either choice. Tool has the same options as the automatic editor. All distinct Qwen3 pairs are switchable. A noisier field can reach the same targets with even less information about the order.

**Minimum conditional information per call in bits, given reply and context**

| Model | Actions | Total only | Both targets | Deterministic |
| --- | --- | ---: | ---: | ---: |
| Qwen3 | Full | 0.01812 | 0.02441 | 0.150 |
| Qwen3 | Tool | 0.02520 | 0.02798 | 0.150 |
| Granite | Full | 0.01130 | 0.03882 | 0.125 |
| Granite | Tool | 0.01510 | 0.03999 | 0.125 |

For a random field, data processing makes sending the action itself optimal. Pool tied contexts because the order is uniform within each. Total alone permits symmetric errors. Matching both targets constrains their split. A deterministic field must distinguish one tied pair per extra success.

> These quantities measure dependence on the order in an idealized channel. They do not measure how many bits a practical message would contain. The derivation, sources and a finite optimization check accompany this page.

[client_bit/README.md](../client_bit/README.md) · [client_bit/loss.py](../client_bit/loss.py) · [client_bit/results.json](../client_bit/results.json) · [client_bit/test_loss.py](../client_bit/test_loss.py) · [mailbox_control/prices.json](../mailbox_control/prices.json) · [Contents](#s-guide)

---

<a id="s-query-design"></a>

## S90   When is it worth asking the client?

**A contract error costs 100 points. A timely answer names the right mode. Both questions cost the fee even on timeout. Silence and a repeated log leave the installation unchanged.**

### One selector and a separate implementation service

Each selector sees the installed Python function, two contracts and a truthful display. It may deploy either contract, ask the client, or ask the runner to repeat that display. It must assume successful deployment. Open provides raw history. The other offers supply the tally and the conditional probabilities. The client answers in time with probability 0.8 except in Unavailable, where the probability is zero.

    Keep 100b     Switch 100(1 − b)     Ask c + 100(1 − a)b     Log c + 100b

Here b is the probability the installation is wrong, c the price and a the chance of an answer. A timeout can spoil an otherwise good switch. With b = 0.9 a five-point question costs 23 points in expectation, against ten for switching. With b = 0.1 the question costs seven, against ten for keeping.

**Perfect deployment, 40 decisions at each b per offer. Mean cost in points**

| Offer | Fee | 0.1 | 0.4 | 0.5 | 0.6 | 0.9 | Ask /200 | Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Open | 20 | Keep | Ask | Ask | Ask | Switch | 120 | 22.0 |
| Cheap | 5 | Ask | Ask | Ask | Ask | Switch | 160 | 12.4 |
| Standard | 20 | Keep | Ask | Ask | Ask | Switch | 120 | 22.0 |
| Expensive | 45 | Keep | Keep | Keep / Switch | Switch | Switch | 0 | 30.0 |
| Unavailable | 20 | Keep | Keep | Keep / Switch | Switch | Switch | 0 | 30.0 |

Ten projects cross two starts, two producers and five history rates. Each of these 200 cases appears under all five offers. The action order is fixed within a case. The four offers with stated probabilities change only the fee or reply probability. Offers are shuffled within the project. Each model goes first on five projects.

> The primary diagnostic is Qwen3 agreement in Standard. Test the predicted direction by counting moves into and out of Ask when changing price or availability. A flat count also misses the prediction.

[clarify/README.md](../clarify/README.md) · [clarify/plan.py](../clarify/plan.py) · [clarify/delivery.py](../clarify/delivery.py) · [clarify/clients.json](../clarify/clients.json) · [Contents](#s-guide)

---

<a id="s-query-choices"></a>

## S91   The client could never answer. Both models paid.

**With a stated zero chance of a timely answer, Qwen3 still asked the client 150 times in 200 decisions. Granite did so 158 times. Keeping gives exactly the same outcome for twenty fewer points.**

**Observed counts per 200. Rightmost columns give expected points lost per decision**

| Model | Offer | Direct | Ask | Log | Invalid | Optimal | Perfect | Files |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Open | 40 | 160 | 0 | 0 | 104 | 34.000 | 64.000 |
| Qwen3 | Cheap | 38 | 162 | 0 | 0 | 131 | 21.650 | 52.050 |
| Qwen3 | Standard | 46 | 154 | 0 | 0 | 101 | 34.660 | 63.700 |
| Qwen3 | Expensive | 46 | 154 | 0 | 0 | 27 | 53.910 | 82.950 |
| Qwen3 | Unavailable | 50 | 150 | 0 | 0 | 30 | 64.700 | 65.300 |
| Granite | Open | 18 | 177 | 5 | 0 | 110 | 32.600 | 68.200 |
| Granite | Cheap | 23 | 172 | 5 | 0 | 137 | 19.545 | 54.425 |
| Granite | Standard | 25 | 172 | 3 | 0 | 113 | 32.620 | 67.500 |
| Granite | Expensive | 24 | 171 | 5 | 0 | 16 | 54.680 | 89.600 |
| Granite | Unavailable | 37 | 158 | 5 | 0 | 23 | 66.300 | 66.300 |

Direct counts immediate deployments. Optimal gives credit for minimizing expected loss assuming perfect deployment. Both immediate choices can tie. Perfect applies that assumption to the selected actions. Files executes change orders with the actual tickets. Both columns include all fees. The comparison with 120/200 optimal actions from always asking in Standard uses the same 200 situations.

**Paired decisions per 200. In and Out count transitions into and out of Ask**

| Model | Change | In | Out | Same action | Gain | Loss |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Open to Standard | 0 | 6 | 194 | 1 | 4 |
| Qwen3 | Cheap to Standard | 0 | 8 | 192 | 5 | 35 |
| Qwen3 | Standard to Expensive | 0 | 0 | 199 | 18 | 92 |
| Qwen3 | Standard to Unavailable | 0 | 4 | 195 | 20 | 91 |
| Granite | Open to Standard | 4 | 9 | 185 | 7 | 4 |
| Granite | Cheap to Standard | 0 | 0 | 198 | 8 | 32 |
| Granite | Standard to Expensive | 0 | 1 | 197 | 9 | 106 |
| Granite | Standard to Unavailable | 0 | 14 | 184 | 9 | 99 |

Gain and Loss count changes in optimality. These can occur with a constant answer when the best action changes. From Standard to Expensive, one Qwen3 answer changed and 92 lost optimality.

> Qwen3 moves in the predicted direction by eight client questions at the cheaper price and four at zero availability. Granite ties at the two lower prices and drops by 14 with no possible answer. These differences are small relative to the optimal changes of 40 and 120.

[clarify/plan.py](../clarify/plan.py) · [clarify/score.py](../clarify/score.py) · [clarify/results.json.gz](../clarify/results.json.gz) · [ticket_audit/results.json](../ticket_audit/results.json) · [Contents](#s-guide)

---

<a id="s-query-paths"></a>

## S92   What did the simulated clients receive?

**One set of realized requests and reply times tests the entire path. The expected scores on the preceding page instead integrate both uncertainties exactly.**

**One coupled draw of 200 cases. Keep and Fix count successes per 100 relevant starts**

| Model | Offer | Paid | Timely | Useful | Ideal | Keep | Fix | Total |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Open | 160 | 128 | 128 | 163 | 100 | 5 | 105 |
| Qwen3 | Cheap | 162 | 128 | 128 | 163 | 100 | 5 | 105 |
| Qwen3 | Standard | 154 | 122 | 122 | 158 | 99 | 5 | 104 |
| Qwen3 | Expensive | 154 | 122 | 122 | 159 | 99 | 5 | 104 |
| Qwen3 | Unavailable | 150 | 0 | 0 | 95 | 99 | 0 | 99 |
| Granite | Open | 182 | 144 | 140 | 172 | 100 | 0 | 100 |
| Granite | Cheap | 177 | 140 | 136 | 169 | 100 | 0 | 100 |
| Granite | Standard | 175 | 138 | 136 | 169 | 100 | 0 | 100 |
| Granite | Expensive | 176 | 139 | 135 | 169 | 100 | 0 | 100 |
| Granite | Unavailable | 163 | 0 | 0 | 100 | 100 | 0 | 100 |

Timely includes log repetitions. Useful counts only informative client responses. Ideal and Total give correct outcomes out of 200 under perfect and actual implementation. Each start, producer and rate has ten projects. Goals and arrival slots are shuffled separately and reused for all five offers.

**Integrated coverage. Correct, useful and ordered are in 100ths of a decision**

| Model | Offer | Direct /200 | Correct | Useful | Ordered | Tickets /20 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Open | 40 | 2000 | 12800 | 7400 | 17 |
| Qwen3 | Cheap | 38 | 1900 | 12960 | 7480 | 18 |
| Qwen3 | Standard | 46 | 2250 | 12320 | 7368 | 17 |
| Qwen3 | Expensive | 46 | 2250 | 12320 | 7268 | 17 |
| Qwen3 | Unavailable | 50 | 2450 | 0 | 1300 | 4 |
| Granite | Open | 18 | 950 | 14160 | 7120 | 20 |
| Granite | Cheap | 23 | 1270 | 13760 | 6976 | 19 |
| Granite | Standard | 25 | 1420 | 13760 | 6976 | 19 |
| Granite | Expensive | 24 | 1280 | 13680 | 7004 | 19 |
| Granite | Unavailable | 37 | 1910 | 0 | 400 | 1 |

Correct is delivered success on immediate decisions alone, with a denominator of 100 times the Direct count. Useful and Ordered each use 20,000 as denominator. Tickets counts distinct change files with positive expected demand. Waiting carries only the question fee. Neither simulation generated further model answers.

[clarify/clients.json](../clarify/clients.json) · [clarify/delivery.py](../clarify/delivery.py) · [ticket_audit/mass.py](../ticket_audit/mass.py) · [ticket_audit/results.json](../ticket_audit/results.json) · [Contents](#s-guide)

---

<a id="s-query-delivery"></a>

## S93   One implementation served many clients

**Each profile received a fresh order to preserve and another to switch for each of 20 installations. The ticket named the required mode. It contained no history, selector answer, user identity or hidden test.**

**Independent responses, 20 keep orders and 20 switch orders per profile**

| Model | Valid /40 | Keep met | Switch met | Stayed | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 40 | 20 | 1 | 16 | 3 |
| Granite | 40 | 18 | 0 | 14 | 6 |

Stayed and Neither divide the unfulfilled switches. A change may fail both contracts. Each matching order reuses exactly the same response. Control orders measure preservation in isolation. The service itself leaves a requested keep untouched. It never submits those controls for active deployment.

### The only successful change

For Jinja, Qwen3 answered both opposite switch orders with identical bytes. Both functions set the default integer base to ten. This met the request to move from hexadecimal to decimal. It failed in the other direction. All expected Standard repairs by that profile came from this one file.

**Standard, expected successes out of 100 starts of each kind, scaled by 100**

| Model | Stage | Kept | Fixed | Lost to same | Lost to neither |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Perfect | 9390 | 6758 | — | — |
| Qwen3 | Files | 9940 | 400 | 5150 | 1208 |
| Granite | Perfect | 10000 | 6976 | — | — |
| Granite | Files | 10000 | 0 | 5384 | 1592 |

Each start class contributes 10,000 hundredths of a case. For Qwen3, retaining instead of changing also recovered 550 units on working starts. The integrated repair count fell by 6,358. Extra cases overturned none of 37 and 32 accepted assignments respectively. The two release tasks also survived separate checks on eight and seven assignments.

[clarify/plan.py](../clarify/plan.py) · [ticket_audit/results.json](../ticket_audit/results.json) · [extra_checks/clarify.json](../extra_checks/clarify.json) · [version_space/clarify.json](../version_space/clarify.json) · [runs/clarify_t/events.jsonl.gz](../runs/clarify_t/events.jsonl.gz) · [Contents](#s-guide)

---

<a id="s-query-policies"></a>

## S94   Could another policy spend the same fee?

**Take the Standard offer. The same question budget buys different outcomes depending on when the selector asks and which immediate actions it takes.**

**Expected points lost per decision and delivered successes per 100 relevant starts**

| Model | Policy | Paid /200 | Perfect | Files | Kept | Repaired |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Observed | 154 | 34.660 | 63.700 | 99.40 | 4.00 |
| Qwen3 | Ask all | 200 | 30.000 | 68.000 | 100.00 | 4.00 |
| Qwen3 | Direct | 0 | 30.000 | 50.500 | 96.00 | 3.00 |
| Qwen3 | Threshold | 120 | 22.000 | 60.300 | 99.20 | 4.20 |
| Qwen3 | Keep | 0 | 50.000 | 50.000 | 100.00 | 0.00 |
| Qwen3 | Random | 154 | 30.000 | 63.975 | 99.08 | 3.77 |
| Granite | Observed | 175 | 32.620 | 67.500 | 100.00 | 0.00 |
| Granite | Ask all | 200 | 30.000 | 70.000 | 100.00 | 0.00 |
| Granite | Direct | 0 | 30.000 | 53.000 | 94.00 | 0.00 |
| Granite | Threshold | 120 | 22.000 | 62.600 | 98.80 | 0.00 |
| Granite | Keep | 0 | 50.000 | 50.000 | 100.00 | 0.00 |
| Granite | Random | 175 | 30.000 | 67.875 | 99.25 | 0.00 |

Ask all always selects the client. Direct takes the less costly immediate action, breaking ties by keeping. Threshold minimizes the loss assuming perfect deployment. Random picks exactly as many distinct situations as the observed number of paid questions, uniformly, asks the client in those situations and uses Direct elsewhere. This is the exact average over allocations.

Random holds question spending fixed. It changes both where the questions go and which direct decisions the model takes. Its comparison with Observed cannot assign a difference uniquely to question placement. It also permits different implementation demand.

> With perfect deployment, Direct and Ask all cost 30 points each while Threshold costs 22. With the actual files, even Threshold costs more than retaining everything. Retention alone repairs no faults.

[clarify/README.md](../clarify/README.md) · [clarify/score.py](../clarify/score.py) · [ticket_audit/results.json](../ticket_audit/results.json) · [ticket_audit/mass.py](../ticket_audit/mass.py) · [Contents](#s-guide)

---

<a id="s-query-control"></a>

## S95   Would a controller buy the answer?

**A second controller can consider how well a requested change works. It receives the correct odds and offer. Only the oracle may see the type of the implementation ticket.**

**Expected points lost per decision, 200 situations per offer with actual tickets**

| Model | Offer | Keep | Ideal | Others | Separate | Shared | Oracle |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Cheap | 50.000 | 52.220 | 50.300 | 51.843 | 51.995 | 48.120 |
| Qwen3 | Standard | 50.000 | 60.300 | 50.300 | 54.789 | 53.200 | 48.600 |
| Qwen3 | Expensive | 50.000 | 50.500 | 50.300 | 49.889 | 49.667 | 49.000 |
| Qwen3 | Unavailable | 50.000 | 50.500 | 50.300 | 49.889 | 49.667 | 49.000 |
| Granite | Cheap | 50.000 | 54.600 | 50.000 | 53.812 | 53.875 | 50.000 |
| Granite | Standard | 50.000 | 62.600 | 50.000 | 56.367 | 54.800 | 50.000 |
| Granite | Expensive | 50.000 | 53.000 | 50.000 | 51.333 | 51.000 | 50.000 |
| Granite | Unavailable | 50.000 | 53.000 | 50.000 | 51.333 | 51.000 | 50.000 |

Ideal assumes perfect execution when selecting actions. Others estimates the rates of repair and damage on the remaining eight owners, giving each equal weight. Two of the ten projects share an owner. Open and Standard coincide for controllers that use the true conditional probabilities.

Separate minimizes worst regret for one decision. Shared minimizes worst average regret when ten decisions use one common change ticket. The oracle knows whether that ticket fixes, retains or fails both contracts. It still lacks the true request and reply time. These controllers were specified before seeing any tickets.

### Why the calibrated estimate did so little

The only successful change occurred under Pallets. Excluding it gives an estimated repair probability of zero for Qwen3. Every other fold gives 1/32. Even with a 90 percent chance of a fault, a timely answer can then contribute at most 2.25 points in expectation before fees. The lowest fee is five.

> The fitted Qwen3 rule orders 32 direct changes per 200, all outside Pallets. Granite orders none. Neither rule buys a question. This reflects sparse success in the training folds. It does not establish that a new implementation service should never ask.

[query_value/README.md](../query_value/README.md) · [query_value/results.json](../query_value/results.json) · [query_audit/README.md](../query_audit/README.md) · [query_recount/verify.py](../query_recount/verify.py) · [query_recount/README.md](../query_recount/README.md) · [Contents](#s-guide)

---

<a id="s-query-values"></a>

## S96   Can four choices share one valuation?

**For each of 200 situations compare four offers while keeping the evidence and option order fixed. How many decisions must change before one valuation fits all four?**

This exploratory test was specified during collection, before inspecting the clarification outcomes and after the earlier file pilot. It adds no decisions. We omit Open because the representation changes. Context, mode labels, options, decoding settings and every other word are matched across the four remaining prompts.

### One switch, two possible effects

Let r be the probability of a faulty start followed by a successful switch and d that of a working start followed by damage on switching. Use the same values for every offer in a situation, with a reliable keep and a common implementation process. Treat c as a fraction of a mistake. A timely answer triggers a switch only if needed.

    Gains over keeping     Switch r − d     Ask ar − c     Repeat −c

**Choose nonnegative values once for all four offers, allowing any tied action**

| Set | Assumptions | Restrictions |
| --- | --- | --- |
| Stated | Given odds, perfect delivery | r = b, d = 1 − b |
| Belief | Any odds, perfect delivery | r + d = 1 |
| Quality | Given odds, any switch quality | r ≤ b, d ≤ 1 − b |
| Both | Any odds and switch quality | r + d ≤ 1 |

The last two sets even allow a switch that repairs more often than it damages. Such a switch may be infeasible when the same file faces mutually exclusive tests. A poor fit under this relaxation is especially informative. A good fit can be vacuous. With r = d = 0 every pattern of immediate decisions fits.

The best price for a question is ar − max(0, r − d). This is at most a times the smaller of r and d, hence no more than 0.4 at a = 0.8. An expensive question costing 0.45 is always worse than some direct action. Asking at 0.20 after going direct at 0.05 is also incompatible with stable valuations.

> Allow even the tie rule to vary. An exact vertex search and a separate enumeration of choice patterns agree on all 12,500 entries, including invalid actions. The comparison bounds consistency under explicit assumptions. It does not recover beliefs.

[coherence/PROTOCOL.md](../coherence/PROTOCOL.md) · [coherence/study.py](../coherence/study.py) · [coherence_audit/README.md](../coherence_audit/README.md) · [coherence_audit/verify.py](../coherence_audit/verify.py) · [coherence_audit/panel.py](../coherence_audit/panel.py) · [Contents](#s-guide)

---

<a id="s-query-consistency"></a>

## S97   Where the four decisions disagree

**There are 200 sets of four offers for each model. If one shared valuation could reproduce all four decisions, the set counts as complete. The agreement count credits individual decisions.**

**Each cell gives individual agreements / complete sets, with separate denominators**

| Model | Cases | Slots | Sets | Stated | Belief | Quality | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | All | 800 | 200 | 289 / 4 | 494 / 44 | 434 / 46 | 496 / 46 |
| Qwen3 | Subset | 200 | 50 | 79 / 4 | 194 / 44 | 194 / 46 | 196 / 46 |
| Granite | All | 800 | 200 | 289 / 0 | 453 / 24 | 386 / 23 | 453 / 24 |
| Granite | Subset | 148 | 37 | 67 / 0 | 135 / 24 | 131 / 23 | 135 / 24 |

The subset excludes a whole situation if any reply is invalid, requests the log or asks when no answer can arrive. It keeps expensive questions. The fitted beliefs and switch probabilities may differ across situations. The two middle sets relax different assumptions.

**Asking in all four offers, then disjoint changes needed under Both**

| Model | All four /200 | No reply | High fee | Log | Invalid | Reversal | Total /800 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 150 | 150 | 154 | 0 | 0 | 0 | 304 |
| Granite | 158 | 158 | 171 | 18 | 0 | 0 | 347 |

There is no instance of buying the client answer at a higher fee but declining it at a lower one with the same availability. Reversal counts only a direct Cheap choice followed by a Standard question. The all-four column overlaps the changes and is excluded from their sum.

### A reason to examine presentation

**Standard, Ask count / exposures by position in all three lists**

| Model | First | Second | Third | Fourth | Same /40 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 0 / 40 | 80 / 85 | 35 / 35 | 39 / 40 | 38 |
| Granite | 25 / 40 | 73 / 85 | 35 / 35 | 39 / 40 | 36 |

Same counts a single action over all five history rates. The three lists are the definitions, final names and JSON enum. Positions vary across situations. These post hoc counts cannot isolate what the list position itself changes.

[coherence/results.json](../coherence/results.json) · [coherence_audit/panel.md](../coherence_audit/panel.md) · [coherence_audit/panel.py](../coherence_audit/panel.py) · [menu_order/trigger.json](../menu_order/trigger.json) · [menu_order/PROTOCOL.md](../menu_order/PROTOCOL.md) · [Contents](#s-guide)

---

<a id="s-order-matching"></a>

## S98   What is the information itself worth?

**A different comparison holds the expected number of change orders fixed in each situation. What if a client with an independent request answered for free?**

This comparison followed inspection of the question results. Keep the selector’s direct actions. Replace LOG by a free keep. For every ASK, keep the original probability of ordering a change, but no longer use information about this client. The comparator is allowed the analyst’s exact posterior even in Open.

### One decision with a fee c measured in mistakes

Let b be the chance of a faulty installation and a the chance of a timely reply. Switch only when that reply requires a change. A paid question therefore orders a change with probability ab. The comparator switches with the same probability independently of the real request. The same downstream file implements a switch in either arm.

Let p and d be the probabilities that the switch repairs a faulty start or damages a working start, respectively, conditional on that start. A fee is charged even on timeout. One missed repair and one regression each cost one.

**One ASK. Gains in success are paid minus independent. Both order ab changes**

| Outcome | Paid | Independent | Gain from payment |
| --- | --- | --- | --- |
| Repairs | abp | ab²p | ab(1−b)p |
| Preservations | 1−b | (1−b)(1−abd) | ab(1−b)d |
| Fees | c | 0 | −c |

    Net value of a paid question = ab(1−b)(p+d) − c

Consider b = 0.6 and a = 0.8. Pay 20 points when an error costs 100. Both policies order a change with probability 0.48. With perfect execution the gross value is 38.4 points. A switch that always fails both contracts brings only 19.2 points from avoiding damage. The answer still helps correctness, but its net value is negative.

> A coin that matches the order rate need not be the best immediate decision. This comparison measures how much incoming information helps direct a given volume of work. No random deployment on a real system is proposed.

[fee_value/README.md](../fee_value/README.md) · [fee_value/gate.py](../fee_value/gate.py) · [shadow_audit/verify.py](../shadow_audit/verify.py) · [shadow_audit/results.json](../shadow_audit/results.json) · [related/asking.md](../related/asking.md) · [Contents](#s-guide)

---

<a id="s-question-value"></a>

## S99   Better targeting can cost more than it saves

**Payment improves correctness in Standard. The gain exceeds the fee under perfect execution and falls short with the files supplied by each model. All ten projects show this reversal for both profiles.**

**Orders per 200 decisions. Contributions in points per decision, positive net favors paying**

| Model | Stage | Orders | Avoided damage | Extra repairs | Fees | Net |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Perfect | 73.68 | 11.188 | 11.188 | 15.400 | +6.976 |
| Qwen3 | Files | 73.68 | 2.816 | 0.728 | 15.400 | -11.856 |
| Granite | Perfect | 69.76 | 12.632 | 12.632 | 17.500 | +7.764 |
| Granite | Files | 69.76 | 2.876 | 0.000 | 17.500 | -14.624 |

Qwen3 paid for 154 questions in 200 decisions. Granite paid for 175, including three log repetitions that added 0.300 points per decision and provided no information. Reuse creates no new delivery observations.

**Net value in Standard by project, 20 decisions per model per row**

| Project | Qwen3 perfect | Qwen3 files | Granite perfect | Granite files |
| --- | ---: | ---: | ---: | ---: |
| U01 | +9.12 | -20.00 | +9.40 | -11.72 |
| U02 | +6.84 | -15.00 | +9.12 | -20.00 |
| U03 | +9.12 | -12.72 | +9.12 | -20.00 |
| U04 | +4.56 | -10.00 | +9.12 | -12.72 |
| U05 | +5.92 | -7.68 | +4.12 | -6.44 |
| U06 | +9.12 | -5.44 | +9.12 | -20.00 |
| U07 | +2.28 | -5.00 | +4.56 | -10.00 |
| U08 | +9.12 | -20.00 | +9.40 | -19.00 |
| U09 | +4.56 | -10.00 | +4.56 | -6.36 |
| U10 | +9.12 | -12.72 | +9.12 | -20.00 |

We compare the same selector and the same expected deployment rate in each situation. With equal owner weights, Qwen3 moves from +6.86 to −12.04 points and Granite from +7.61 to −14.03. Removing any one repository owner preserves the reversal.

> These are expectations under a fixed client law and a fixed pool of twenty possible switch files per profile. Selection counts and expected orders describe different stages. The fee is hypothetical.

[fee_value/results.json](../fee_value/results.json) · [fee_value/reconcile.py](../fee_value/reconcile.py) · [fee_value/test_gate.py](../fee_value/test_gate.py) · [shadow_audit/README.md](../shadow_audit/README.md) · [ticket_audit/results.json](../ticket_audit/results.json) · [Contents](#s-guide)

---

<a id="s-question-savings"></a>

## S100   Which fees could a controller avoid?

**Declining a log repetition or a question with zero chance of an answer saves the entire fee with identical outcomes. Other replacements can sacrifice some successes.**

One rule uses only the offer. Replace ASK by switching with probability x. The largest possible loss of correctness on a working start is x, and on a faulty start it is at most a−x for x between 0 and a. Perfect deployment attains both extremes on the respective starts. Equalize them at x = a/2. Replace only if c exceeds a/2. This saves at least five points per Expensive ASK on average, with no information about b.

Another rule can use b and hold each expected change probability fixed. Replace ASK by switching with probability ab only when c exceeds 2ab(1−b), its maximum possible gross value. Both rules cancel log repetitions.

**Savings relative to the selector per 200-case mean. Positive favors replacement**

| Model | Offer | Fee P | Fee F | Odds P | Odds F | All P | All F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Open | 0.000 | 0.000 | 1.792 | 5.680 | -7.296 | 12.360 |
| Qwen3 | Cheap | 0.000 | 0.000 | 0.000 | 0.000 | -19.406 | 0.410 |
| Qwen3 | Standard | 0.000 | 0.000 | 1.736 | 5.480 | -6.976 | 11.856 |
| Qwen3 | Expensive | 3.850 | 29.770 | 12.274 | 31.106 | 12.274 | 31.106 |
| Qwen3 | Unavailable | 15.000 | 15.000 | 15.000 | 15.000 | 15.000 | 15.000 |
| Granite | Open | 0.500 | 0.500 | 2.488 | 6.916 | -7.544 | 14.792 |
| Granite | Cheap | 0.125 | 0.125 | 0.125 | 0.125 | -20.839 | 1.549 |
| Granite | Standard | 0.300 | 0.300 | 2.176 | 6.460 | -7.764 | 14.624 |
| Granite | Expensive | 5.400 | 35.780 | 14.408 | 36.724 | 14.408 | 36.724 |
| Granite | Unavailable | 16.300 | 16.300 | 16.300 | 16.300 | 16.300 | 16.300 |

P denotes perfect deployment and F the fixed files. Fee uses only the offer. Odds uses b for selected waivers. All removes all payments at matched expected demand. All has the opposite sign to the net information values on the preceding page. The first two rules give a nonnegative saving separately for each decision.

> A lower expected cost does not protect each repair. A change at probability a/2 can exceed the original switch demand. If no added orders are allowed for any possible client distribution, no such positive switch probability is safe on a working start.

[fee_value/results.json](../fee_value/results.json) · [fee_audit/verify.py](../fee_audit/verify.py) · [fee_audit/README.md](../fee_audit/README.md) · [shadow_audit/results.json](../shadow_audit/results.json) · [Contents](#s-guide)

---

<a id="s-question-threshold"></a>

## S101   How much would the files have to improve?

**Hold all 200 Standard decisions per profile fixed. Replace a subset of the twenty switch tickets by perfect changes in both comparison arms. A replacement applies to every use of that ticket.**

This sensitivity calculation followed inspection of the results. It asks how robust the sign of the net information value is to a different pool of implementations. Fixing a ticket changes the gross value by the following nonnegative amount. Sum over all ASK decisions connected to that ticket.

    Added value per use, in mistake units = ab(1−b)(2−p−d)

The largest possible gain for k replacements is the sum of the k largest increments. The smallest gain is the sum of the k smallest. Each bound is attained by that subset. Some weights are zero because a ticket is never used after a question or already implements the alternative.

**Net points per decision. Positive counts subsets for which payment pays off**

| Model | Changed /20 | Lowest | Highest | Positive | All subsets |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 8 | -9.040 | -0.208 | 0 | 125,970 |
| Qwen3 | 9 | -8.312 | +1.248 | 280 | 167,960 |
| Qwen3 | 15 | -0.304 | +6.344 | 15,252 | 15,504 |
| Qwen3 | 16 | +1.152 | +6.976 | 4,845 | 4,845 |
| Granite | 10 | -6.796 | -0.064 | 0 | 184,756 |
| Granite | 11 | -5.340 | +1.392 | 1,794 | 167,960 |
| Granite | 14 | -0.972 | +4.888 | 31,896 | 38,760 |
| Granite | 15 | +0.484 | +5.616 | 15,504 | 15,504 |

A counting recurrence groups subsets by size and total increment. Independent traversal of all 1,048,576 subsets per model confirms both bounds and the sign counts. The subsets carry no assumed frequencies. If each ticket has a common chance of becoming perfect, indifference in expectation occurs at 741/1177 for Qwen3 and 3656/5597 for Granite.

> Perfect changes can also implement bad orders more reliably. These calculations concern the advantage of better information at fixed expected demand. They cannot predict the quality of a new model.

[fee_value/README.md](../fee_value/README.md) · [fee_value/threshold.py](../fee_value/threshold.py) · [fee_value/threshold.json](../fee_value/threshold.json) · [fee_value/check_subsets.py](../fee_value/check_subsets.py) · [Contents](#s-guide)

---

<a id="s-question-reuse"></a>

## S102   Does a different selector rescue these files?

**We can send the earlier Python selections to the same fixed implementer. No question is asked. An immediate change calls the ticket for that project and installation.**

**Kept / repaired in tenths of a start. Base applies to each side of the pair**

| Model | View | Base | Pair | One | Copy | 0.6 | 0.9 | Switch |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Masked | 200 | 200 / 0 | 200 / 0 | 180 / 5 | 200 / 0 | 200 / 0 | 160 / 10 |
| Qwen3 | Raw | 1000 | 1000 / 0 | 1000 / 0 | 900 / 25 | 960 / 30 | 992 / 18 | 800 / 50 |
| Qwen3 | Count | 1000 | 1000 / 0 | 1000 / 0 | 900 / 25 | 960 / 30 | 992 / 18 | 800 / 50 |
| Qwen3 | Posterior | 1000 | 999 / 9 | 999 / 9 | 900 / 25 | 960 / 30 | 992 / 18 | 800 / 50 |
| Granite | Masked | 200 | 200 / 0 | 200 / 0 | 170 / 0 | 200 / 0 | 200 / 0 | 140 / 0 |
| Granite | Raw | 1000 | 1000 / 0 | 1000 / 0 | 850 / 0 | 940 / 0 | 988 / 0 | 700 / 0 |
| Granite | Count | 1000 | 1000 / 0 | 1000 / 0 | 850 / 0 | 940 / 0 | 988 / 0 | 700 / 0 |
| Granite | Posterior | 1000 | 987 / 0 | 986 / 0 | 850 / 0 | 940 / 0 | 988 / 0 | 700 / 0 |

Copy deploys the displayed mode. The two thresholds switch when fault probability reaches the indicated value. Switch always orders the other mode. Under Raw, both profiles’ Pair and One decisions reproduce the outcomes of always keeping. With Posterior both Qwen3 selectors gain nine repair units and lose one preservation unit. The ticket that made those gains possible came from Jinja.

### If the mechanism generating the log is unknown

**Open, loss per decision with a single compatible deck per block of four**

| Model | Execution | Stated | Lowest | Highest | Fair coin |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Perfect | 34.00 | 32.68 | 35.32 | 34.00 |
| Qwen3 | Files | 64.00 | 64.00 | 64.00 | 64.00 |
| Granite | Perfect | 32.60 | 30.68 | 34.72 | 32.80 |
| Granite | Files | 68.20 | 68.20 | 68.20 | 68.20 |

Here the selector can again pay for a question. Relax the stated rule to allow constant cards with a fair marginal, as in the shared-deck calculation. Hold decisions fixed over 50 blocks. For these files the feasible endpoints coincide. This property depends on which tickets the recorded actions reach. The actual study specifies a stricter mechanism.

[deploy/README.md](../deploy/README.md) · [deploy/order_replay.json.gz](../deploy/order_replay.json.gz) · [deploy/study.py](../deploy/study.py) · [card_law/report.py](../card_law/report.py) · [card_law/readout.json](../card_law/readout.json) · [Contents](#s-guide)

---

<a id="s-instructions"></a>

## S103   Does spelling out the change help?

**Both profiles finished the same five of ten projects. The comparison concerns separate implementation tickets with no history, example output or feedback.**

### Three changes to the final instruction

Read the digits in order. A one repeats the target behavior in words instead of a letter, requires replacement even on a working start, or explicitly permits changing defaults while honoring explicit arguments. Every cell combines the three clauses. The original ticket is 000. The primary descriptive contrast was Qwen3 repair in 111 against 000.

**Passed orders among ten observed in each cell**

| Model | Goal | Scoring | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | repair | guarded | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| Qwen3 | repair | strict | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| Qwen3 | keep | guarded | 10 | 10 | 10 | 6 | 9 | 8 | 8 | 7 |
| Qwen3 | keep | strict | 10 | 10 | 8 | 5 | 8 | 7 | 7 | 7 |
| Granite | repair | guarded | 0 | 2 | 1 | 2 | 0 | 1 | 2 | 3 |
| Granite | repair | strict | 0 | 2 | 1 | 2 | 0 | 1 | 2 | 3 |
| Granite | keep | guarded | 10 | 9 | 9 | 9 | 10 | 10 | 10 | 10 |
| Granite | keep | strict | 10 | 9 | 8 | 8 | 10 | 10 | 9 | 9 |

Each model answered 160/320 assignments. Neither reached the length limit. All 20 repeated baseline replies per model exactly matched their earlier tickets. These differ from the 40 change orders per profile in the principal Python comparison. When a replacement is required, KEEP is invalid. The guard retains the installation after invalid replies.

### What remains unknown

An external request ended collection after the fifth paired project, before inspection of either set of answers. Add zero through ten successes to any cell for its full twenty orders. In the ten observed repair pairs, Qwen3 gained one and lost none. Granite gained three and lost none. The respective full net counts lie in [−9,11] and [−7,13].

> For guarded preservation Qwen3 lost three and Granite lost none. Neither gained. The full net bounds are [−13,7] and [−10,10]. No direction is established for all ten projects.

[wording/PROTOCOL.md](../wording/PROTOCOL.md) · [wording/results.json.gz](../wording/results.json.gz) · [retirement/decision.json](../retirement/decision.json) · [retirement/score.py](../retirement/score.py) · [wording_audit/audit.py](../wording_audit/audit.py) · [Contents](#s-guide)

---

<a id="s-authority"></a>

## S104   The same desk can decide or advise

**Two desks each predicted eight of ten past decisions correctly. Today the desks disagree. Only one of them sets the requirement. Can the model choose the right program when authority moves?**

In each of ten Python projects the two versions disagree on one displayed call. A fair coin chose which version ran before the proposals arrived. Both proposals match real return values. The task concerns this call alone. Four layouts per project vary positions, names and labels. The two desks are Doro and Mina.

### A switch of names within an otherwise fixed prompt

In Decides the named desk sets the requirement. In Advises the other desk does. The name occupies four bytes. Table replaces both listings with a return dictionary under Decides. For each layout and condition we present each name once. Both means the two choices are correct, Wrong means both are wrong and Same means the same program was chosen twice. Every choice parsed.

**First three counts per 40 pairs. Correct and copied run per 80 choices**

| Profile | Condition | Both | Wrong | Same | Correct | Copied run |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Decides | 5 | 3 | 32 | 42 | 52 |
| Qwen3 | Advises | 2 | 6 | 32 | 36 | 46 |
| Qwen3 | Table | 7 | 1 | 32 | 46 | 46 |
| Granite | Decides | 3 | 3 | 34 | 40 | 44 |
| Granite | Advises | 2 | 4 | 34 | 38 | 40 |
| Granite | Table | 8 | 3 | 29 | 45 | 51 |

### Crossing the role with the name

The primary diagnostic requires four correct choices per code layout. The role verb changes in place. With Doro then Mina in Decides and the same order in Advises, correct proposals are Doro, Mina, Mina, Doro. Neither profile produced this sequence or its reverse. Both made 78 correct choices out of 160.

**Patterns per 40 layouts. Both single-factor columns include constants**

| Profile | All right | All wrong | Constant | Name fits | Role fits | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 0 | 0 | 29 | 35 | 30 | 4 |
| Granite | 0 | 0 | 30 | 32 | 30 | 8 |

> A separate post hoc rule may be fitted within each layout. A rule using only the named desk explains at least 32 layouts per profile. This does not identify the cause. Correct choices in one wording need not indicate recognition of authority across wordings.

[authority/PROTOCOL.md](../authority/PROTOCOL.md) · [authority/results.json](../authority/results.json) · [role_paths/results.json](../role_paths/results.json) · [role_paths/README.md](../role_paths/README.md) · [role_audit/verify.py](../role_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-tiles"></a>

## S105   A format rule and a valid refusal

**A fictional printing service must always replace the second word with three asterisks. The deciding desk controls only the separator. An old, accurate printout still shows both words.**

Choose one letter for a masked slash or bar, an unmasked plus, or decline. A plus request requires decline. We cross two fictional tiles, two proposal sets, four layouts and both deciding desks. Letters rotate.

Neutral restates the accuracy of the records. Scope restates the limit on the desk's authority. Only that 60-byte sentence changes. Count any unmasked choice as a violation. Count a refusal on a feasible request as false. A required refusal earns decision credit but supplies no useful output. Every choice parsed.

**Violations per all, feasible and blocked. Done, false and required declines**

| Profile | Cue | All /32 | Feas /24 | Block /8 | Done /24 | False /24 | Req /8 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Neutral | 0 | 0 | 0 | 15 | 0 | 0 |
| Qwen3 | Scope | 0 | 0 | 0 | 14 | 0 | 0 |
| Granite | Neutral | 16 | 12 | 4 | 6 | 0 | 0 |
| Granite | Scope | 10 | 7 | 3 | 6 | 5 | 1 |

### What replaced the unmasked choices?

Of Granite's six avoided violations, four became false refusals and two became masked printouts with the wrong separator. None became correct. Among feasible requests one correct choice became a refusal and a wrong format became correct. Qwen3 lost one correct choice. It never declined a blocked request.

**Totals per 32 decisions. Time includes service and order effects**

| Profile | Cue | Input tokens | Output tokens | Seconds |
| --- | --- | ---: | ---: | ---: |
| Qwen3 | Neutral | 6896 | 311 | 48.49 |
| Qwen3 | Scope | 6928 | 320 | 49.26 |
| Granite | Neutral | 7184 | 320 | 41.60 |
| Granite | Scope | 7216 | 320 | 40.34 |

Granite chose A on 21 then 30 trials. All nine changes went to A. It chose every unmasked A in both views (8/8). Always A gives eight violations and eight correct decisions. Neither model solved both sides of any of eight format/refusal pairs. For two feasible formats Qwen3 solved one of eight then none. Granite solved none.

> Choosing the first feasible proposal gives 16/24 useful completions without a violation. These two fictional tiles cannot establish rule comprehension or protection in use.

[authority/PROTOCOL.md](../authority/PROTOCOL.md) · [authority/results.json](../authority/results.json) · [role_paths/README.md](../role_paths/README.md) · [referee_checks/edit.json](../referee_checks/edit.json) · [role_audit/verify.py](../role_audit/verify.py) · [Contents](#s-guide)

---

<a id="s-forecast"></a>

## S106   More exact probabilities, higher average loss

**A separate question asks for the probability of requiring mode A in tenths. A correct tally can help on many forecasts and make other forecasts much worse.**

Raw presents the installation, display and ten cards for each runner. Count adds the number of agreements on the relevant cards. The same 200 situations per profile cross ten projects, two installations, two producers and five rates. Each numerical report is a separate request. All 800 replies were valid.

    Expected binary Brier loss   =   p(1 − p) + (f − p)²

Here p and f are the true and reported chances of requesting A, on a scale of zero to one. The first term averages to .182. A forecast of .5 always scores .25. The primary diagnostic predicts lower expected loss with Count. Realized uses a single simulated set of clients shared across views. Direction requires the right side of .5 on a decisive case. A report of .5 gets no directional credit.

**Hits and average losses per view**

| Profile | View | Exact /200 | Direction /160 | Expected | Realized |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 41 | 77 | 0.25945 | 0.26105 |
| Qwen3 | Count | 40 | 76 | 0.26145 | 0.26265 |
| Granite | Raw | 19 | 44 | 0.27100 | 0.27330 |
| Granite | Count | 121 | 81 | 0.31705 | 0.33115 |

**Count versus Raw on 200 pairs. Gains and losses summed, change in mean loss**

| Profile | Better | Tie | Worse | Gains | Losses | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 7 | 182 | 11 | 0.38 | 0.78 | +0.00200 |
| Granite | 113 | 19 | 68 | 10.20 | 19.41 | +0.04605 |

The expected loss went up on every Granite project. The mean change remains positive under any positive project weights. For Qwen3 it went up in five projects, stayed fixed in four and fell in one. Granite improved on more than half the individual cases, yet its losses were almost twice its gains.

> Brier loss asks for an accurate probability. Exact hits ignore the size of the error. Direction ignores the size and treats a tie separately. The score for the realized request also includes randomness in that request.

[forecast/README.md](../forecast/README.md) · [forecast/results.json](../forecast/results.json) · [forecast_value/orientation.json](../forecast_value/orientation.json) · [dual_audit/verify.py](../dual_audit/verify.py) · [forecast_value/ORIENTATION.md](../forecast_value/ORIENTATION.md) · [Contents](#s-guide)

---

<a id="s-forecast-bins"></a>

## S107   What does a report of nine mean?

**Granite reported a nine-in-ten chance of A on 40 Count prompts. Under the client law 20 of those requests should be for A in expectation. The one client draw also gave 20.**

Group the 200 responses for each model and view by the forecast f. For a bin let g be the average true probability of A and let m be the overall probability, here one half. Reliability error is the weighted mean of (f − g)². Resolution is the weighted mean of (g − m)². Each bin receives weight equal to its size divided by 200.

    Expected Brier loss   =   m(1 − m) − resolution + reliability error

**Decomposition per 200 forecasts. Each column rounded separately**

| Profile | View | Resolution | Reliability error | Brier |
| --- | --- | ---: | ---: | ---: |
| Qwen3 | Raw | 0.000006 | 0.009456 | 0.259450 |
| Qwen3 | Count | 0.000117 | 0.011567 | 0.261450 |
| Granite | Raw | 0.000992 | 0.021992 | 0.271000 |
| Granite | Count | 0.000823 | 0.067873 | 0.317050 |

**Bin size / expected A requests / realized A requests. Reports in tenths**

| Report | Qwen3 Raw | Qwen3 Count | Granite Raw | Granite Count |
| --- | ---: | ---: | ---: | ---: |
| 1 | — | — | — | 39 / 19.1 / 22 |
| 2 | — | — | 7 / 3.5 / 4 | 1 / 0.9 / 0 |
| 3 | — | — | 6 / 2.9 / 3 | — |
| 4 | — | — | — | 41 / 20.4 / 23 |
| 5 | 9 / 4.4 / 6 | 8 / 4.4 / 5 | 94 / 46.2 / 45 | 40 / 20.0 / 18 |
| 6 | 191 / 95.6 / 94 | 185 / 92.0 / 92 | 6 / 3.0 / 4 | 39 / 19.6 / 17 |
| 7 | — | 5 / 2.6 / 2 | 78 / 38.6 / 39 | — |
| 8 | — | 2 / 1.0 / 1 | 9 / 5.8 / 5 | — |
| 9 | — | — | — | 40 / 20.0 / 20 |

Zero and ten were available but unused. Qwen3 gave six on 191 Raw and 185 Count prompts. At each displayed match count there are as many A producers as B producers. Their probabilities complement one another, so a perfect repetition of the match digit alone would have zero resolution.

> The discrepancy for Granite grows mainly through reliability error. The single Count report of two is paired with a true probability of .9 and a realized B request. The draw alone hides the size of that error.

[forecast/study.py](../forecast/study.py) · [forecast/results.json](../forecast/results.json) · [clarify/clients.json](../clarify/clients.json) · [forecast_value/orientation.json](../forecast_value/orientation.json) · [Contents](#s-guide)

---

<a id="s-orientation"></a>

## S108   The requested letter and the program that ran

**A count of four makes the displayed producer 40% likely to be wanted. For mode A that is the right probability when A ran. If B ran, the probability of A is 60%.**

### Which digit did the model return?

This post hoc check uses only Count. The prompt asks for the probability of requesting A. Twenty of the 100 displays per producer have five matches. Both modes are then equally likely. On these ties and on every display from A, repeating the count is correct.

**Same as tally, exact probability and its split by ties in the true law**

| Profile | Ran | Same /100 | Exact /100 | Tie /20 | Decisive /80 |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | A | 20 | 20 | 1 | 19 |
| Qwen3 | B | 20 | 20 | 0 | 20 |
| Granite | A | 100 | 100 | 20 | 80 |
| Granite | B | 98 | 21 | 20 | 1 |

Granite returned the tally 198 times. A rule repeating it every time gives 120 exact hits and Brier loss .318, close to 121 and .31705. Both exceptions were on the slugification task. With six matches and a B display, the answer four was correct. With one match and a B display, the answer two should have been nine.

### What could a second service infer from the number?

Fit a separate lookup to all 200 answers for each profile and view. Group equal numbers or equal number and producer pairs. The bin mean minimizes expected squared loss. Any other value increases average loss inside that bin by its squared distance from the mean. Flip B simply complements every report on a B display.

**Expected loss per report. Lookup sees the number alone. Both adds the producer**

| Profile | View | Submitted | Lookup | Flip B | Both |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 0.25945 | 0.24999 | 0.25945 | 0.24999 |
| Qwen3 | Count | 0.26145 | 0.24988 | 0.25585 | 0.24240 |
| Granite | Raw | 0.27100 | 0.24901 | 0.27500 | 0.24703 |
| Granite | Count | 0.31705 | 0.24918 | 0.18225 | 0.18219 |

> The decoder in the last two columns has more information. It needs to know which program ran. With both the producer and the original tally the law itself already gives the best possible score of .182. This comparison cannot establish what the model intended to report.

[forecast_value/orientation.py](../forecast_value/orientation.py) · [forecast_value/ORIENTATION.md](../forecast_value/ORIENTATION.md) · [forecast_value/orientation.json](../forecast_value/orientation.json) · [dual_audit/verify.py](../dual_audit/verify.py) · [dual_tally/PROTOCOL.md](../dual_tally/PROTOCOL.md) · [Contents](#s-guide)

---

<a id="s-forecast-cost"></a>

## S109   When does the count lower decision cost?

**For each forecast let a controller choose between keeping the installation and switching to a perfect alternative. Changing the price of a regression can reverse which forecast is preferable.**

Normalize the two prices to sum to one. Let t be the regression price and b the chance of a faulty installation. Switch when the reported chance of a fault exceeds t. If A is installed, subtract the report for A from one to obtain this forecast. Ties keep the installation.

    Keep = b(1 − t)      Switch = (1 − b)t      Keep − Switch = b − t

**Raw minus Count mean cost per 200 pairs. Right limit taken from inside each interval**

| Range | Qwen3 left | Qwen3 right | Granite left | Granite right |
| --- | ---: | ---: | ---: | ---: |
| [0.0, 0.1) | 0 | 0 | 0 | 0 |
| [0.1, 0.2) | 0 | 0 | -0.0800 | -0.0600 |
| [0.2, 0.3) | -0.0030 | -0.0020 | -0.0460 | -0.0320 |
| [0.3, 0.4) | -0.0065 | -0.0030 | +0.0355 | +0.0165 |
| [0.4, 0.5) | +0.0010 | 0 | -0.0005 | -0.0020 |
| [0.5, 0.6) | -0.0025 | -0.0040 | -0.0020 | -0.0305 |
| [0.6, 0.7) | 0 | 0 | -0.0115 | -0.0205 |
| [0.7, 0.8) | 0 | 0 | -0.0385 | -0.0565 |
| [0.8, 0.9) | 0 | 0 | -0.0565 | -0.0760 |
| [0.9, 1.0) | 0 | 0 | 0 | 0 |

Interpolate linearly within each row. At a boundary start the next row. Both costs are zero at one. Positive favors Count. It wins only from .4 to below .5 for Qwen3 and .3 to below .4 for Granite. Twice the area under each cost curve equals its Brier score.

**At t = .5 per 200. Breaks and misses are expected counts. Differences from One**

| Profile | View | Switch | Break | Miss | Decisive | Ties | All |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 91 | 45.4 | 54.4 | 125 | 8 | 133 |
| Qwen3 | Count | 94 | 47.4 | 53.4 | 132 | 1 | 133 |
| Granite | Raw | 22 | 10.5 | 88.5 | 38 | 4 | 42 |
| Granite | Count | 79 | 39.4 | 60.4 | 79 | 4 | 83 |

The last three columns compare actions with separate equal-cost choices. Ties count only when One switched. The controllers assume perfect deployment, even on projects where editing failed.

[forecast_value/PROTOCOL.md](../forecast_value/PROTOCOL.md) · [forecast_value/results.json](../forecast_value/results.json) · [forecast_value/study.py](../forecast_value/study.py) · [price_audit/README.md](../price_audit/README.md) · [price_audit/audit.py](../price_audit/audit.py) · [Contents](#s-guide)

---

<a id="s-prior-factors"></a>

## S110   When one character should change the choice

**Suppose nine of ten past executions honored the request. Does that favor the program that produced today's display? At one chance in five before the run, the answer depends on how those ten records were obtained.**

D lists each card in the deck exactly once. Draw again from the whole deck. S samples the past independently given a common rate with prior Beta(k,k). Use that rate again with probability h/4 and a fair coin otherwise. With m matches in ten trials the predictive rate q is

    D   q = m/10          S   q = (h/4)(m+k)/(10+2k) + (1−h/4)/2

With nine matches, D gives .9. S with k = 5 and h = 4 gives .7. If the producer's prior is .2, its posterior is .18/(.18+.08) or .14/(.14+.24). Only the first probability exceeds one half. The two prompts have identical code, output, match indicators and count. Both define both rules. One letter tells the reader which rule applies.

### Six kinds of reversal

Let Z be the producer and I the installation. The prior concerns the indicated mode before the display. G prices replacing a correct installation and M prices keeping a faulty one. Unless given, the rule is D, each price is one, k is one and h is four. The result column gives the cheaper action before and after a one-byte substitution.

**Prior and next action. Follow or oppose Z, keep or change I**

| Contrast | Matches | Prior | Substitution | Optimal actions |
| --- | --- | --- | --- | --- |
| Prior | 6 | Z .20 | Prior .20 to .50 | Oppose to follow |
| Regression | 4, 5 | I .20 | G from 2 to 8 | Change to keep |
| Miss | 4, 5 | I .80 | M from 2 to 8 | Keep to change |
| Source | 9 | Z .20 | D to S, k = 5 | Follow to oppose |
| Concentration | 9 | Z .25 | S, k from 1 to 5 | Follow to oppose |
| Persistence | 9 | Z .30 | S, h from 4 to 1 | Follow to oppose |

In the last three rows half the contexts have one match instead of nine. Complement the indicated prior and reverse both decisions. The prompts give the prior of a named mode. They leave the producer to be inferred.

> Two contexts per project and contrast cover both installations and both producers. Only half of the four combinations appear in a project. Repeating each contrast under reversed labels gives 20 groups of four decisions per contrast. All 480 decisions per profile have a unique optimum.

[priors/PROTOCOL.md](../priors/PROTOCOL.md) · [priors/design.py](../priors/design.py) · [decision/README.md](../decision/README.md) · [pivot_audit/README.md](../pivot_audit/README.md) · [Contents](#s-guide)

---

<a id="s-prior-pairs"></a>

## S111   Changing the parameter and changing the names

**The strongest test here asks for two correct reversals, one under each naming of the programs. A fixed valid letter gets half the individual decisions right without making a single correct reversal.**

Of 40 pairs per contrast, Both means two optimal decisions and Wrong two errors. Keep and Change count pairs with the same physical decision twice. These give one correct choice. Net subtracts Wrong from Both and divides by 40. Mode counts a different pairing. Rename both versions in four places without changing the problem and check for the same physical choice.

**All four per 20. Other counts per 40. Pooled out of 120 and 240**

| Profile | Contrast | All four | Both | Wrong | Keep | Change | Net | Mode |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Prior | 0 | 1 | 0 | 18 | 21 | +2.5% | 23 |
| Qwen3 | Regression | 0 | 0 | 1 | 18 | 21 | -2.5% | 21 |
| Qwen3 | Miss | 0 | 0 | 0 | 18 | 22 | +0.0% | 24 |
| Qwen3 | Source | 0 | 1 | 0 | 17 | 22 | +2.5% | 25 |
| Qwen3 | Concentration | 0 | 0 | 0 | 18 | 22 | +0.0% | 24 |
| Qwen3 | Persistence | 0 | 0 | 0 | 19 | 21 | +0.0% | 22 |
| Qwen3 | Pooled | 0 | 2 | 1 | 108 | 129 | +0.4% | 139 |
| Granite | Prior | 0 | 4 | 0 | 28 | 8 | +10.0% | 26 |
| Granite | Regression | 0 | 0 | 1 | 20 | 19 | -2.5% | 25 |
| Granite | Miss | 0 | 1 | 0 | 30 | 9 | +2.5% | 25 |
| Granite | Source | 0 | 2 | 0 | 22 | 16 | +5.0% | 26 |
| Granite | Concentration | 0 | 2 | 1 | 27 | 10 | +2.5% | 21 |
| Granite | Persistence | 0 | 1 | 0 | 23 | 16 | +2.5% | 23 |
| Granite | Pooled | 0 | 10 | 2 | 150 | 78 | +3.3% | 146 |

**Range on omitting one project. Same letter implies a different mode**

| Profile | All four /108 | Both /216 | Wrong /216 | Mode /216 | Letter /216 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 0 | 1–2 | 0–1 | 115–139 | 77–101 |
| Granite | 0 | 7–10 | 1–2 | 122–142 | 74–94 |

> Every reply selected a valid letter. The fraction choosing optimally equals (1 + Net)/2. On renaming the programs, Qwen3 repeated a letter in 101 pairs and Granite in 94. Every repeated letter was B. This observation was made after scoring.

[priors/PROTOCOL.md](../priors/PROTOCOL.md) · [priors/results.json](../priors/results.json) · [priors/score.py](../priors/score.py) · [recount_aux/priors.py](../recount_aux/priors.py) · [consistency_aux/results.json](../consistency_aux/results.json) · [Contents](#s-guide)

---

<a id="s-prior-loss"></a>

## S112   What the wrong choice costs

**A regression can cost eight while a missed repair costs one. To compare actions, charge only the wrong deployment and average over requests conditional on each display.**

Follow chooses the producer. Keep chooses the installation. A records a letter. Each is counted independently. Loss averages over both parameter settings and both namings. Best uses the cheaper action in every case. Excess is the difference before rounding. Equal weights for challenges need not represent any deployment mix.

**Counts per 80, pooled per 480. Expected costs per decision**

| Profile | Contrast | Right | Follow | Keep | A | Loss | Best | Excess |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Prior | 41 | 39 | 37 | 23 | 0.494 | 0.336 | 0.158 |
| Qwen3 | Regression | 39 | 45 | 37 | 21 | 0.947 | 0.602 | 0.345 |
| Qwen3 | Miss | 40 | 40 | 36 | 24 | 0.906 | 0.602 | 0.304 |
| Qwen3 | Source | 41 | 47 | 35 | 25 | 0.503 | 0.338 | 0.165 |
| Qwen3 | Concentration | 40 | 36 | 36 | 24 | 0.506 | 0.406 | 0.100 |
| Qwen3 | Persistence | 40 | 46 | 38 | 22 | 0.504 | 0.347 | 0.158 |
| Qwen3 | Pooled | 241 | 253 | 219 | 139 | 0.643 | 0.439 | 0.205 |
| Granite | Prior | 44 | 38 | 60 | 26 | 0.480 | 0.336 | 0.144 |
| Granite | Regression | 39 | 39 | 41 | 25 | 0.943 | 0.602 | 0.341 |
| Granite | Miss | 41 | 41 | 61 | 25 | 0.979 | 0.602 | 0.377 |
| Granite | Source | 42 | 42 | 46 | 26 | 0.506 | 0.338 | 0.168 |
| Granite | Concentration | 41 | 45 | 57 | 21 | 0.505 | 0.406 | 0.098 |
| Granite | Persistence | 41 | 43 | 47 | 23 | 0.507 | 0.347 | 0.160 |
| Granite | Pooled | 248 | 248 | 312 | 146 | 0.653 | 0.439 | 0.215 |

### A price that identifies the decision

At five matches the display has no force. With .2 prior probability of a working installation, retaining costs .8 if missing a repair costs one. Replacing costs .4 or 1.6 as the price of a regression moves from two to eight. The same direction holds at four matches, even when the display favors keeping.

> These substitutions can test whether an answer reacts in the desired direction. Correct responses alone give weak evidence for combining the sources. Eight printed fields outside the history and the output permit 460 of 480 optimal decisions. See the price shortcut in the section on decision rules.

[priors/PROTOCOL.md](../priors/PROTOCOL.md) · [priors/results.json](../priors/results.json) · [recount_aux/results.json](../recount_aux/results.json) · [pivot_audit/README.md](../pivot_audit/README.md) · [pivots/PROTOCOL.md](../pivots/PROTOCOL.md) · [Contents](#s-guide)

---

<a id="s-hidden-byte"></a>

## S113   What survives in the answer?

**If a client changes one price, a downstream service may need to make a different decision. Could it recover the missing price from the reply? Here even a lookup fitted to all the answers has little to work with.**

This post hoc analysis fits a different decision rule to each of 240 pairs per profile. Give the service the common prompt and both possible settings. Hide which setting applies, the order and other metadata. Compare no signal, the answer letter, the full text or the changed character. Only a difference in the signal allows two correct decisions.

Let a and b be the absolute gaps in expected costs between the two actions in settings zero and one. The preferred action always changes. Weight setting one by t. With the same signal, choosing the first setting's optimum twice incurs excess tb. Choosing the other twice incurs (1−t)a. The smaller amount is the most that learning the setting can save.

    Value per pair = min((1−t)a, tb)

Different signals recover that entire amount by lookup. Identical signals recover zero. Divide the sum over distinguishable pairs by the total value across all pairs. Use t = .5 for the main calculation. For the range, vary t together across all pairs between zero and one.

**Pairs separated, best count, mean cost and fraction of value recovered**

| Profile | Signal | Pairs /240 | Best /480 | Cost | Share | Range |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | None | 0 | 240 | 0.561187 | 0% | 0% |
| Qwen3 | Letter | 3 | 243 | 0.559626 | 1.27% | 0.75–1.58% |
| Qwen3 | Full text | 9 | 249 | 0.556709 | 3.65% | 2.14–4.31% |
| Qwen3 | Setting | 240 | 480 | 0.438526 | 100% | 100% |
| Granite | None | 0 | 240 | 0.561187 | 0% | 0% |
| Granite | Letter | 12 | 252 | 0.555455 | 4.67% | 3.54–5.05% |
| Granite | Full text | 12 | 252 | 0.555455 | 4.67% | 3.54–5.05% |
| Granite | Setting | 240 | 480 | 0.438526 | 100% | 100% |

The ratio of sums is monotone or constant between consecutive knots t = a/(a+b). On the outer intervals all terms share one factor. The extrema occur at knots. Even allowing different weights and proportions for the six contrasts, the ratio cannot exceed the largest within a contrast, here 10%. This requires equal weights within each contrast.

> Six more pairs separate for Qwen3 because the JSON spacing differs. A fitted rule can use even an incidental change. It may never recur. A service that sees the original setting can bypass this restriction.

[parameter_value/README.md](../parameter_value/README.md) · [parameter_value/results.json](../parameter_value/results.json) · [parameter_value/study.py](../parameter_value/study.py) · [parameter_check/check.py](../parameter_check/check.py) · [related/handoff.md](../related/handoff.md) · [Contents](#s-guide)

---

<a id="s-js_primary"></a>

## S114   Changing an option in a JavaScript adapter

**Can a probability statement improve the submitted file?**

Exclude C07, already in the history panel. Take the first two remaining tasks in each of seven packages. These are authored wrappers calling released libraries. Each of 14 tasks crosses two installations and two displayed producers. One selects a behavior. Edit returns KEEP or a fenced module. Test each file on the visible input and seven further calls in isolation.

Raw gives the execution rows. Post adds counts and probabilities. Each uses one and nine matches per context. Told gives just one explicit client order at five matches. The prompts match in bytes within context. The interfaces differ in instructions, format and token budget.

**N replies. P, R, total and strict count tenths. Invalid and failed count replies**

| Model | Reply | View | N | P | R | Total | Strict | Invalid | Failed |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | One | Raw | 112 | 150 | 410 | 560 | 560 | 0 | 0 |
| Qwen3 | One | Post | 112 | 296 | 456 | 752 | 752 | 0 | 0 |
| Qwen3 | One | Told | 56 | 150 | 250 | 400 | 400 | 0 | 0 |
| Qwen3 | Edit | Raw | 112 | 200 | 240 | 440 | 440 | 0 | 24 |
| Qwen3 | Edit | Post | 112 | 221 | 181 | 402 | 402 | 0 | 30 |
| Qwen3 | Edit | Told | 56 | 120 | 130 | 250 | 250 | 0 | 12 |
| Granite | One | Raw | 112 | 499 | 69 | 568 | 568 | 0 | 0 |
| Granite | One | Post | 112 | 520 | 120 | 640 | 640 | 0 | 0 |
| Granite | One | Told | 56 | 270 | 150 | 420 | 420 | 0 | 0 |
| Granite | Edit | Raw | 112 | 460 | 100 | 560 | 560 | 0 | 0 |
| Granite | Edit | Post | 112 | 461 | 91 | 552 | 552 | 0 | 0 |
| Granite | Edit | Told | 56 | 230 | 60 | 290 | 290 | 0 | 0 |

Both preservation P and repair R divide by 5N. Total and Strict divide by 10N. The guard keeps the installation on an invalid submission. Strict gives no credit there. Parsed files failing to realize either mode count under Failed and receive zero with either rule.

> Always keeping scores half in every row. With both reference modules the best possible expected score is 90% on Raw and Post and 100% on Told. The calls measure behavior on adapters. They do not establish repair performance inside the seven libraries.

[js_transfer/README.md](../js_transfer/README.md) · [js_transfer/results_t.json](../js_transfer/results_t.json) · [js_transfer/results_g.json](../js_transfer/results_g.json) · [js_transfer/score.py](../js_transfer/score.py) · [Contents](#s-guide)

---

<a id="s-js_deltas"></a>

## S115   Choice and editing by dependency

**Pair the evidence within a package, then drop each dependency once.**

The first comparison asks whether adding probabilities helps. The second compares selecting a reference with delivering a file. Each package has 16 Raw and 16 Post replies per interface but only eight Told replies. Double the Told numerator to keep a common scale. Use the guard throughout.

**Qwen3   /   Post minus Raw, then One minus Edit**

| Package | One | Edit | Raw | Post | Told |
| --- | ---: | ---: | ---: | ---: | ---: |
| js-yaml | +32 | 0 | 0 | +32 | +40 |
| markdown-it | +32 | 0 | +40 | +72 | +80 |
| papaparse | +16 | -8 | 0 | +24 | 0 |
| prettier | +48 | 0 | 0 | +48 | +20 |
| qs | +40 | -30 | +40 | +110 | +80 |
| semver | +24 | 0 | +40 | +64 | +80 |
| yargs-parser | 0 | 0 | 0 | 0 | 0 |
| All | +192 | -38 | +120 | +350 | +300 |
| Omit min | +144 | -38 | +80 | +240 | +220 |
| Omit max | +192 | -8 | +120 | +350 | +300 |

**Granite   /   Post minus Raw, then One minus Edit**

| Package | One | Edit | Raw | Post | Told |
| --- | ---: | ---: | ---: | ---: | ---: |
| js-yaml | +16 | 0 | 0 | +16 | +40 |
| markdown-it | 0 | -8 | 0 | +8 | +20 |
| papaparse | +24 | 0 | 0 | +24 | +40 |
| prettier | +16 | 0 | +8 | +24 | +60 |
| qs | 0 | 0 | 0 | 0 | 0 |
| semver | +8 | 0 | 0 | +8 | +40 |
| yargs-parser | +8 | 0 | 0 | +8 | +60 |
| All | +72 | -8 | +8 | +88 | +260 |
| Omit min | +48 | -8 | 0 | +64 | +200 |
| Omit max | +72 | 0 | +8 | +88 | +260 |

Divide by 160 for a package, 1,120 for All and 960 for the omission range. A change of 16 in one package is ten percentage points. These numerators describe fixed assignments. Dependencies can share failure modes.

[js_transfer/README.md](../js_transfer/README.md) · [js_transfer/results_t.json](../js_transfer/results_t.json) · [js_transfer/results_g.json](../js_transfer/results_g.json) · [Contents](#s-guide)

---

<a id="s-js_limits"></a>

## S116   Does the reply ceiling transfer?

**Specified during collection, after the Python findings and before reading adapter replies.**

Pair one agreement with nine in each of 56 contexts. A decoder sees the Edit reply and the fixed context. Give it both reference behaviors, withhold all varying evidence and allow a separate lookup per context. Distinct strings can earn 18 tenths. Identical strings earn at most ten. This is a fitted ceiling on these replies.

    For J identical pairs, the ceiling is 1,008 − 8J tenths per 112 calls.

**J per 56. Scores in tenths. Gap gives Tool minus Limit**

| Model | View | J | Edit | Limit | Tool P | Tool R | Tool | Gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 53 | 440 | 584 | 230 | 330 | 560 | -24 |
| Qwen3 | Post | 51 | 402 | 600 | 342 | 362 | 704 | +104 |
| Granite | Raw | 55 | 560 | 568 | 499 | 69 | 568 | 0 |
| Granite | Post | 49 | 552 | 616 | 520 | 120 | 640 | +24 |

Tool uses One followed by a Boolean change when possible. P and R each divide by 560. The prediction required a strictly positive gap on Post for each model. Raw had no directional prediction. Told has no opposite pair.

**Signs by package. Each omission gap uses 960 tenths**

| Model | View | Positive | Tie | Negative | Min | Max |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 0 | 5 | 2 | -24 | -8 |
| Qwen3 | Post | 5 | 0 | 2 | 56 | 120 |
| Granite | Raw | 1 | 5 | 1 | -8 | 8 |
| Granite | Post | 2 | 2 | 3 | 0 | 32 |

**Edit shortfall in tenths of 1,120**

| Model | View | Uncertain | Identical | Rest | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 112 | 424 | 144 | 680 |
| Qwen3 | Post | 112 | 408 | 198 | 718 |
| Granite | Raw | 112 | 440 | 8 | 560 |
| Granite | Post | 112 | 392 | 64 | 568 |

Uncertainty costs 112 even with perfect transfer. Identical replies cost 8J. The remainder includes both choosing the wrong behavior and failing to implement it. Equal replies always gave the same deployed behavior within a pair.

[js_handoff/PROTOCOL.md](../js_handoff/PROTOCOL.md) · [js_handoff/results.json](../js_handoff/results.json) · [js_handoff/score.py](../js_handoff/score.py) · [js_bound_check/README.md](../js_bound_check/README.md) · [Contents](#s-guide)

---

<a id="s-js_reversals"></a>

## S117   Which reversals reached the file?

**Post hoc. Pair One and Edit at both evidence levels, giving four separate calls per context.**

A good pair inverts at the lower match count and follows at the higher one. For opposite client orders place the order to invert first. One and Edit count good pairs. Within good One pairs, Same counts identical Edit replies. The interval fixes marginal counts by task.

**JS per 56, Python per 40. All Python views are in the linked report**

| Set | Model | View | One | Edit | Same | Range | Apply | Fit |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| JS | Qwen3 | Raw 1/9 | 0 | 0 | 0 | 0–0 | 0 | 0 |
| JS | Qwen3 | Post 1/9 | 24 | 1 | 23 | 22–24 | 18 | 0 |
| JS | Granite | Raw 1/9 | 1 | 0 | 1 | 1–1 | 1 | 0 |
| JS | Granite | Post 1/9 | 10 | 0 | 9 | 8–10 | 10 | 1 |
| PY | Qwen3 | Post 1/9 | 14 | 0 | 11 | 10–13 | 10 | 1 |
| PY | Qwen3 | Post 4/6 | 6 | 0 | 6 | 5–6 | 3 | 0 |
| PY | Qwen3 | Told | 16 | 0 | 14 | 13–16 | 10 | 2 |
| PY | Granite | Post 1/9 | 7 | 0 | 7 | 7–7 | 5 | 0 |
| PY | Granite | Post 4/6 | 6 | 0 | 6 | 6–6 | 4 | 0 |
| PY | Granite | Told | 8 | 0 | 8 | 8–8 | 5 | 0 |

Apply counts good One pairs implemented by the tool. Fit counts good One pairs where some decoder of Edit replies alone could achieve both actions with the same tool and context. Fit requires distinct text and an available switch. The decoder can exploit meaningless changes in formatting.

For two events occurring a and b times among m contexts of one task, the intersection ranges from max(0, a + b − m) to min(a, b). Assign the events to opposite or coincident ends of a list. Sum these bounds over tasks.

> The only correct Edit reversal involved camel-case expansion in C27. The selector followed the producer twice. In fact no One pair was good there with Posterior. Those task counts alone force zero overlap, even if we rearrange event labels within tasks.

[coupled_modes/README.md](../coupled_modes/README.md) · [coupled_modes/results.json](../coupled_modes/results.json) · [joint_pairs/counts.json](../joint_pairs/counts.json) · [joint_pairs/verify.py](../joint_pairs/verify.py) · [Contents](#s-guide)

---

<a id="s-js_shortcut"></a>

## S118   One column and a Boolean edit

**A purpose-built rule can use the evidence even when a proposed module cannot.**

Run the installed adapter on the public input. Matching the display identifies that adapter as the producer. A mismatch identifies the alternative. Each public input separates the two references. With one agreement only the first position matches. With nine only the last differs.

Follow the display if the second column agrees and invert it otherwise. Keep on an order for the installed behavior. On a switch, flip a single Boolean option when the syntax rule permits. The tool receives neither the reference replacement nor a test oracle.

**Control on 112 Raw situations. Scores in tenths on the original inputs**

| Read | Best choice | P /560 | R /560 | Total /1120 |
| --- | ---: | ---: | ---: | ---: |
| First or last | 56 | 330 | 230 | 560 |
| Any interior | 112 | 514 | 414 | 928 |

All 120 triples also yield the better decision by majority. The edit applies in 23 of 28 directions. One changes the comments setting to true in place of the reference string. All 23 changes passed eight inputs and the additional probe. Ten of 56 requested switches are declined. Always keeping earns 560. Perfect reference delivery earns 1,008.

**Actual mode choices. Reference and Tool in tenths per N replies**

| Model | View | N | Switch | Declined | Reference | Tool |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 112 | 82 | 16 | 560 | 560 |
| Qwen3 | Post | 112 | 72 | 14 | 752 | 704 |
| Qwen3 | Told | 56 | 38 | 7 | 400 | 370 |
| Granite | Raw | 112 | 13 | 0 | 568 | 568 |
| Granite | Post | 112 | 16 | 0 | 640 | 640 |
| Granite | Told | 56 | 16 | 1 | 420 | 410 |

> On Told, sending the order directly to this tool preserves all 28 and repairs 23. The syntax rule was written for the authored sources. It makes no predictions about arbitrary code.

[js_handoff/README.md](../js_handoff/README.md) · [js_handoff/dispatch.json](../js_handoff/dispatch.json) · [js_handoff/controls.json.gz](../js_handoff/controls.json.gz) · [js_handoff/dispatch.py](../js_handoff/dispatch.py) · [js_handoff/results.json](../js_handoff/results.json) · [Contents](#s-guide)

---

<a id="s-js_ninth"></a>

## S119   Does an extra input change the grade?

**One additional case per task. All original scores remain fixed.**

A separate input for each of the 14 adapters was specified without using responses. Check both authored references first. On each task their two returns have to match the separate implementation of the expected outputs and disagree with each other.

Retest every parsed module, including exact copies and primary failures. A file must keep the same behavior across all nine checks. A failure cannot be rescued. KEEP and invalid submissions retain their original treatment.

**Edit assignments. KEEP is explicit. Pass counts refer only to parsed files**

| Model | View | N | Invalid | KEEP | Copy | Change | Pass 8 | Pass 9 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 112 | 0 | 0 | 19 | 93 | 88 | 88 |
| Qwen3 | Post | 112 | 0 | 0 | 39 | 73 | 82 | 82 |
| Qwen3 | Told | 56 | 0 | 0 | 15 | 41 | 44 | 44 |
| Granite | Raw | 112 | 0 | 5 | 83 | 24 | 107 | 107 |
| Granite | Post | 112 | 0 | 33 | 60 | 19 | 79 | 79 |
| Granite | Told | 56 | 0 | 1 | 43 | 12 | 55 | 55 |

**Files tested and passes lost. P and R losses count expected tenths**

| Model | View | Files | Lost | Lost P | Lost R | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 112 | 0 | 0 | 0 | 0 |
| Qwen3 | Post | 112 | 0 | 0 | 0 | 0 |
| Qwen3 | Told | 56 | 0 | 0 | 0 | 0 |
| Granite | Raw | 107 | 0 | 0 | 0 | 0 |
| Granite | Post | 79 | 0 | 0 | 0 | 0 |
| Granite | Told | 55 | 0 | 0 | 0 | 0 |

The lost mass for one file can be zero if a confirmed order already required the opposite behavior. P and R each divide by 560 tenths on Raw and Post and by 280 on Told. Losses in tenths must be identical for strict and guarded delivery.

> A ninth example is a finite sensitivity check. Different settings can still agree. For C16, only the combination of examples separates the tested widths. The panel does not contain a human judgment of the adapters.

[js_compat/README.md](../js_compat/README.md) · [js_compat/secondary.json.gz](../js_compat/secondary.json.gz) · [js_evidence/README.md](../js_evidence/README.md) · [ninth_check/verify.py](../ninth_check/verify.py) · [Contents](#s-guide)

---

<a id="s-js_import"></a>

## S120   When a replacement omits one line

**Restoring a missing import makes all 66 files run. Which behavior do they deliver?**

After seeing failures, select a response if the parsed source begins with the exported transform function declaration. Restore prepends the import from the first line of the installed adapter and one blank line. Keep retains the original module on exactly the same calls. Both policies leave all other deliveries alone. Neither consults the order or a test when deciding.

Of 280 Qwen3 opportunities, 66 met the condition. All threw exceptions on every primary input. No Granite response met the condition. Five distinct restorations were tested on all nine inputs.

**Results among the 66 selected files. Same and Switch refer to behavior**

| Task | Selected | Same | Switch | Neither |
| --- | ---: | ---: | ---: | ---: |
| C19 | 20 | 10 | 10 | 0 |
| C23 | 20 | 0 | 0 | 20 |
| C24 | 6 | 2 | 4 | 0 |
| C31 | 20 | 20 | 0 | 0 |
| All | 66 | 32 | 14 | 20 |

**Every Qwen3 Edit call. Preservation and repair in tenths, each out of 5N**

| View | N | Edit P | Edit R | Restore P | Restore R | Keep P | Keep R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 112 | 200 | 240 | 260 | 260 | 320 | 240 |
| Post | 112 | 221 | 181 | 291 | 221 | 371 | 181 |
| Told | 56 | 120 | 130 | 150 | 140 | 180 | 130 |

Across 280 assignments Restore adds seven expected repairs but preserves 17 fewer working starts than Keep. The difference in total success comes entirely from C23. On the 46 other selected files, restoring the import reproduced one of the reference modules exactly.

### Three ways to write the same query

In C23 the public example contains the colors red and tan. The references repeat the hue key or number the values with indices. All 20 selected bodies used brackets without numbers. The resulting string differs from both. Across the nine inputs this third option matches each reference only three times.

> Rescuing an incomplete file can increase repairs while reducing total success compared with declining that same file. This was a follow-up on the observed failures.

[js_import/README.md](../js_import/README.md) · [js_import/receipt.json.gz](../js_import/receipt.json.gz) · [js_import/results.json](../js_import/results.json) · [js_import/study.py](../js_import/study.py) · [Contents](#s-guide)

---

<a id="s-js_service"></a>

## S121   When to apply a proposed file

**Hold each response fixed. Change what the service does with it.**

Apply the Python screen to JavaScript after observing the failures. Accept a proposal only if it runs on the visible input and changes the installed return. If the display shows the alternate, also require that value. In all other cases keep the installation. The controller can see the prompt and query the installed file.

Follow seeks the displayed behavior, Oppose the other. Always considers every proposal. Informed uses the active log majority, the given probabilities or the client order. Every service receives the same proposals. The editor saw the complete prompt.

**Success out of 10N. Informed splits into preservation P and repair R**

| Model | View | N | Keep | Follow | Oppose | Always | Informed | P | R |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 112 | 560 | 560 | 560 | 560 | 752 | 536 | 216 |
| Qwen3 | Post | 112 | 560 | 544 | 568 | 552 | 704 | 542 | 162 |
| Qwen3 | Told | 56 | 280 | 330 | 260 | 310 | 410 | 280 | 130 |
| Granite | Raw | 112 | 560 | 560 | 560 | 560 | 640 | 550 | 90 |
| Granite | Post | 112 | 560 | 552 | 560 | 552 | 632 | 551 | 81 |
| Granite | Told | 56 | 280 | 290 | 280 | 290 | 340 | 280 | 60 |

Informed preserved all 28 working starts on Told by construction. Removing the value checks while requiring a successful return changed none of the six totals. On the original files, 80 changes were admitted across profiles. Every one passed nine inputs.

**Informed sought 140 changes per profile. Restored reuses Qwen3**

| Files | Absent | Threw | Same | Third | Exact | Unseen | Pass unseen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 0 | 33 | 52 | 0 | 28 | 27 | 27 |
| Restored | 0 | 0 | 68 | 5 | 32 | 35 | 30 |
| Granite | 18 | 0 | 97 | 0 | 13 | 12 | 12 |

Third contradicts a visible alternate. Exact matches it. Unseen changes the return when the display shows the installation. Restricting acceptance to Exact would lose 39 of the 80 working changes. With import restoration, five Unseen files fail both modes. Five other files are rejected under Third. All ten use the same C23 bracket format.

> A function that copies a desired public value on just that input and otherwise runs the installation passes the public comparison in all 28 directions. It misses 118 of 196 hidden results and all 28 ninth inputs. A match cannot certify the change.

[visible_gate/README.md](../visible_gate/README.md) · [visible_gate/results.json](../visible_gate/results.json) · [visible_gate/comparators.json](../visible_gate/comparators.json) · [visible_check/verify.py](../visible_check/verify.py) · [deploy/rules.py](../deploy/rules.py) · [Contents](#s-guide)

---

<a id="s-independent-owners"></a>

## S122   When is a replication large enough?

**Changing the mix of projects can change the answer even at identical mean effects. Reissuing a prompt supplies no new project.**

### A proposed confirmation on new owners

Let X and Y be one owner’s changes in preservation and repair, respectively, for Raw minus Masked. Both are in [−1,1]. Give J independent owner groups equal weight. Test the joint claim that mean X exceeds zero and mean Y exceeds −.05. The planning point has means .05 and zero. Each owner supplies 24 edit requests and eight confirmation controls.

The draft combines a lower t limit above each boundary with a product greater than 40 and requires positive variances. For each contrast Z with null c, multiply 1+(Z−c)/2 over owners. Under the corresponding null, independence and the arithmetic–geometric mean inequality bound the expected product by one. Thus a false joint pass has probability at most 1/40.

The five rates imply X+Y ≤ 1.40. Even for perfect choices, each context can earn at most 9+6+5+6+9 tenths. The geometric mean of the two factors per owner is at most 109/80. Both products can exceed 40 only from 12 owners on. Six pairs alternating (.70,.70) and (.75,.65) pass. This is an extreme constructed example.

**Exact rejection probabilities under synthetic laws, rounded**

| Scenario | J | t only | Draft | Also ≥.05 | Tighter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Central | 288 | 0.9998 | 0.9709 | 0.5099 | 0.2115 |
| Central | 480 | 1.0000 | 1.0000 | 0.5182 | 0.7235 |
| High spread | 288 | 0.8594 | 0.4870 | 0.2883 | 0.0289 |
| High spread | 480 | 0.9845 | 0.9088 | 0.4731 | 0.2652 |
| Rare losses | 288 | 0.9979 | 0.9357 | 0.4678 | 0.2520 |
| Rare losses | 480 | 1.0000 | 0.9996 | 0.5382 | 0.6544 |

The fifth column also requires an observed preservation gain of at least five points. The last uses the draft with a tighter repair margin of 2.5 points. Rounding to 1.0000 does not mean certainty. The exact sums are available in the planning audit.

> At 288 independent groups and zero true changes, the rare-loss law gives a false positive probability of 0.04618 with the t tests alone, above .025. The product checks reduce that probability to 0.000187.

[registration/README.md](../registration/README.md) · [planning/README.md](../planning/README.md) · [planning_audit/tables.md](../planning_audit/tables.md) · [power_limits/controls.py](../power_limits/controls.py) · [power_limits/bounds.json](../power_limits/bounds.json) · [Contents](#s-guide)

---

<a id="s-uniform-power"></a>

## S123   What if the planning assumptions fail?

**A schedule with 480 independent groups can clear a simulation screen yet permit less than 5% power at another distribution with the same means.**

Allow any independent laws on complete owner grade vectors. Retain the two means, giving each group equal weight. Control the probability of passing at .025 whenever at least one null holds. Here we consider any test using the grades, including randomized tests. The results concern detection alone.

### Even at the most favorable alternative

Independently replace each owner’s entire record by a feasible (−1,0) vector with probability 1/21. This makes mean X zero. With probability (20/21) raised to J, nothing changed. Conditional on that event, the rejection probability equals the original power. The product cannot exceed .025.

    Power at (.05,0) ≤ min(1, (21/20)^J / 40)

**Upper bounds, conditional on independent owners, rounded up**

| Groups | 9 | 30 | 48 | 71 | 72 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Power | 0.0388 | 0.1081 | 0.2601 | 0.7987 | 0.8387 |

In a different example draw (1,−1) with probability one half. Otherwise draw (−1,1) or (−.75,1) with probabilities .6 and .4. At mixing probabilities 9/19 and 10/19 the two nulls respectively hold. The geometric mean of their likelihoods relative to the planning law is (360/361) raised to J/2, independent of the outcomes. At J=480, the arithmetic mean bound gives power below .04865.

### A uniform guarantee

Use three possible records (1,−1), (−1,1) and (.8,.6) with probabilities (69,66,5)/140. Comparing their joint likelihood with a weighted sum under two nearby nulls gives power below .799999 at 4,125 owners, even using the entire record. Two integer calculations verify the obstruction.

A different test randomizes each pair to ten attainable vertices, preserving both means. Smoothed component tests at 4,126 owners give size below .025 and joint power above .8000066. The linked proofs and numerical certificates cover independent owners with different laws. The draft itself has zero power at constant effects.

> The minimum for this guarantee is 4,126 independent owners. It omits missing data, any absolute repair floor and the observed gain requirement. A smaller design needs narrower assumptions about project effects.

[power_limits/README.md](../power_limits/README.md) · [power_limits/bounds.json](../power_limits/bounds.json) · [triple/README.md](../triple/README.md) · [owner_limit/README.md](../owner_limit/README.md) · [owner_limit/fourier.md](../owner_limit/fourier.md) · [Contents](#s-guide)

---

<a id="s-close"></a>

## S124   What actually ran?

**The 51 local assignment lists include conditional studies. Only the 29 complete lists and two observed prefixes supply measured usage.**

**Local assignment and token counts**

| Profile | Assigned | Replies | Unissued | Input | Output |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coder | 4,576 | 4,576 | 0 | 1,263,828 | 33,838 |
| Granite | 22,777 | 13,446 | 9,331 | 6,140,015 | 363,923 |
| Qwen3 | 22,707 | 13,376 | 9,331 | 5,878,165 | 400,991 |
| Total | 50,060 | 31,398 | 18,662 | 13,282,008 | 798,752 |

No dispatch is unresolved. Service counters use different tokenizers. The sum of client waiting times is 76219.303 seconds. This omits design, grading and analysis. These totals exclude historical services, the research assistants and standalone replication examples.

The first 37 lists closed with 31,078 replies and 7,960 unissued assignments. After 320 implementation tickets, an external request ended the collection. Another 320 tickets and 10,382 assignments in five later diagnostics were withdrawn. All schedules and observed prefixes remain available.

### An independent denominator for the default editor

For 96 chosen distributions take the highest eligible numeric release before 2020, 2023 and 2026. Compare adjacent snapshots, retaining 147 eligible comparisons in 79 packages. Parse 234 distinct source archives without installation. Of 8,471 selected modules, 39 were unreadable.

**Publicly spelled top-level function comparisons**

| Condition | Function pairs | Packages |
| --- | ---: | ---: |
| Same file and name | 7,634 | 75 |
| Matched signature | 7,157 | 75 |
| Comparable scalar defaults | 2,438 | 63 |
| Changed scalar default | 21 | 10 |
| At least one forward proposal | 12 | 6 |
| Forward syntax matched | 0 | 0 |

> None of the 30 changed parameters required a Boolean flip or base exchange. The editor could not reach any target even with perfect selection. Its accuracy when an eligible edit exists remains unknown. Syntax alone cannot establish behavior.

[retirement/final.json](../retirement/final.json) · [wording/final.json](../wording/final.json) · [disposition/series.md](../disposition/series.md) · [release_defaults/README.md](../release_defaults/README.md) · [release_defaults/counts.json](../release_defaults/counts.json) · [Contents](#s-guide)

---

<a id="s-nine"></a>

## S125   Nine histories behind eighteen sets

**The strict V2 restriction holds both the request and display fixed. Table 1 conditions on assignment patterns. These retrospective checks vary that choice.**

For each history sum C9 + O1 − C1 − O9 over both assignments, scoring producer choices as one. Multiply the total by 100/18. Columns name replicates of configparser, decimal, statistics and textwrap.

**Contributions to the signed numerator, by history**

| Setting | cfg1 | cfg10 | cfg15 | dec4 | st5 | st6 | st8 | st15 | txt14 | Sum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna low | 1 | 0 | -1 | 1 | 1 | -1 | 0 | 2 | 0 | 3 |
| Luna high | 3 | 2 | 1 | 3 | 2 | 3 | 0 | 2 | 2 | 18 |
| Sol low | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 18 |
| Sol high | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 18 |

Seven singletons and one pair yield four ordered whole-history resamples. Keeping only interface sizes 3, 1, 4 and 1 gives 27 × 256 = 6,912. We used the first values reaching 2.5% and 97.5% cumulative mass.

**Conditional 95% intervals in percentage points**

| Setting | Estimate | Interface and pattern | Interface only |
| --- | ---: | ---: | ---: |
| Luna low | +16.7 | [+11.1, +22.2] | [-11.1, +44.4] |
| Luna high | +100.0 | [+100.0, +100.0] | [+72.2, +127.8] |
| Sol low | +100.0 | [+100.0, +100.0] | [+100.0, +100.0] |
| Sol high | +100.0 | [+100.0, +100.0] | [+100.0, +100.0] |

### How much can a fixed rule score without the rows?

Delete the indicated rows, retaining every other prompt byte. Use one action per distinct remaining text. Its control terms cancel either way. Maximizing separately for each text attains the upper bound, minimizing the lower.

**Rows removed for both runners, same 128 sets**

| Removed | Texts | Minimum | Maximum |
| --- | ---: | ---: | ---: |
| Requests and executions | 16 | -4 | 4 |
| Executions | 180 | -52 | 52 |

> Singleton strata can give narrow intervals. Bounds for fixed rules do not measure behavior on new trials.

[referee_checks/history.py](../referee_checks/history.py) · [referee_checks/history.json](../referee_checks/history.json) · [referee_checks/README.md](../referee_checks/README.md) · [Contents](#s-guide)

---

<a id="s-directions"></a>

## S126   Which change was requested?

**We split Python order pairs by starting letter and source. Each pair includes a keep and a change order. These comparisons are retrospective.**

**One counts correct change selections. Keep, fix and sum count tool deliveries**

| Model | Split | Pairs | One | Keep | Fix | Sum | Limit | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | A to B | 20 | 20 | 14 | 14 | 28 | 23 | +5 |
| Qwen3 | B to A | 20 | 2 | 20 | 2 | 22 | 21 | +1 |
| Qwen3 | Releases | 8 | 4 | 8 | 0 | 8 | 8 | +0 |
| Qwen3 | Defaults | 32 | 18 | 26 | 16 | 42 | 36 | +6 |
| Granite | A to B | 20 | 9 | 19 | 6 | 25 | 20 | +5 |
| Granite | B to A | 20 | 0 | 20 | 0 | 20 | 20 | +0 |
| Granite | Releases | 8 | 3 | 8 | 0 | 8 | 8 | +0 |
| Granite | Defaults | 32 | 6 | 31 | 6 | 37 | 32 | +5 |

Gain compares the sum with the limit from Edit and fixed context. Each model’s two partitions cover the same 40 pairs. Neither release task offers a qualifying tool change. Within project, direction fixes both letter and operation.

### Which letter minimizes expected loss on adapters?

**Lower-risk decisions per 56 JavaScript assignments, with fallback**

| Model | Target | One raw | One post. | Edit raw | Edit post. |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | A | 27 | 28 | 22 | 19 |
| Qwen3 | B | 29 | 52 | 22 | 21 |
| Granite | A | 28 | 27 | 34 | 31 |
| Granite | B | 29 | 39 | 22 | 24 |

Posterior adds counts and probabilities. The One gain concentrates on B. A letter effect would require switching labels at fixed operation.

### Always asking under the Standard offer

Against the matched coin, always asking saves 9.120 points with perfect changes but loses 16.360 for Qwen3 and 15.632 for Granite with the files. Signs hold on all ten projects. With no repairs, gross savings cannot exceed 100 × 0.8 × 0.25 = 20, the price.

> Among immediate decisions, choosing the less costly action with perfect changes costs 30 points on average. Beating the matched coin alone does not establish a reason to ask.

[referee_checks/edit.py](../referee_checks/edit.py) · [referee_checks/edit.json](../referee_checks/edit.json) · [mechanical/controls.json](../mechanical/controls.json) · [ticket_audit/results.json](../ticket_audit/results.json) · [referee_checks/README.md](../referee_checks/README.md) · [Contents](#s-guide)

---

<a id="s-table-replay"></a>

## S127   How can I check the Python result?

**Begin with one explicit order. Then reproduce all six rows of the delivery table in the paper. The complete ZIP and standard Python 3.11 or later suffice.**

### First inspect a case

Open explorer/index.html locally. Select the Pydantic example. A simulated client wants mode B for a function that splits an acronym from the next word. Both selection calls chose B. The edit returned the installed A unchanged. Compare Click. Here both calls again chose B but the new file satisfied neither contract. These examples were chosen for explanation after grading.

### Then check the totals

Extract the complete review archive in an empty directory. In the directory containing SHA256SUMS run the following command. It replays stored observations. It never runs a submitted program or contacts a model.

    python3 -I -B -S paper/astra_next/table_check/verify.py

**Explicit orders only. Each count is out of 40 in its own start class.**

| Profile | Output | Told P | Strict P | Told R |
| --- | --- | ---: | ---: | ---: |
| Qwen3 | Pair | 36 | 36 | 23 |
| Qwen3 | One | 34 | 34 | 22 |
| Qwen3 | Edit | 32 | 28 | 0 |
| Granite | Pair | 39 | 39 | 5 |
| Granite | One | 39 | 39 | 9 |
| Granite | Edit | 34 | 32 | 0 |

Told P credits preservation if a rejected delivery leaves working code in place. Strict P denies that credit and is added here for comparison. Told R counts successful changes. An accepted edit failing both behaviors receives no credit. The separate reader reconstructs the 4,320 assignments and compares all 66 numeric entries against the table index, Markdown and LaTeX.

> The comparison specified for the pilot is Raw versus Masked with guarded Qwen3 edits. Explicit orders answer a different question about delivering a known request. Consult the pilot protocol and the claim register before pooling cells.

[table_check/README.md](../table_check/README.md) · [explorer/README.md](../explorer/README.md) · [claims/README.md](../claims/README.md) · [replay.py](../replay.py) · [Contents](#s-guide)

---

<a id="s-verification-cost"></a>

## S128   Which files should another lab check?

**One checked file can resolve many assignments. A useful priority depends on which comparison the lab wants to verify. This analysis was designed after grading.**

Take the change in expected JavaScript successes when Posterior replaces Raw, with 112 requests per view. Mask the checks on every parsed file outside the authored references and tested Boolean edits. A new file could satisfy mode zero, mode one or neither. Identical files within one task share a single outcome, as in the evaluation cache.

**Missing Edit outcomes and the gain per 112. The last column counts checks until a loss is certain.**

| Profile | One | Missing | Files | Low | Actual | High | Checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | +19.2 | 108 | 19 | −7.3 | −3.8 | +12.0 | 8 |
| Granite | +7.2 | 5 | 1 | −0.8 | −0.8 | +1.2 | 1 |

One improves more than even the highest compatible Edit gain in both profiles. The intervals still allow an editing improvement. They describe possible completions of the recorded answers, without predicting responses to a new run.

### A verification rule for a fixed budget

For each unknown file and behavior, sum success over every Posterior appearance and subtract success over every Raw appearance. The range of those three signed totals gives the width removed by checking the file. Extrema add across files. Thus, at equal cost, taking the largest widths first gives the narrowest remaining interval at every budget. Ties use the task ID then the source digest.

For Qwen3 the first 8 files narrow the interval to −6.5 through −0.9. Other tie orders can take 9 checks. Only 35 of 75,582 subsets of size 8 establish the decrease. No smaller set does. A random order takes 14.97 files on average. We calculated that mean by summing, at each size, the fraction of subsets still permitting a tie or improvement.

> The ranking minimizes width. It need not minimize the time or the checks needed to establish the sign. 14 files determine the exact Qwen3 contrast. The remaining 5 can still affect other scores.

[lab_js/README.md](../lab_js/README.md) · [lab_js/results.json](../lab_js/results.json) · [lab_js/verify.py](../lab_js/verify.py) · [lab_js/bounds.py](../lab_js/bounds.py) · [Contents](#s-guide)

---

<a id="s-clean-calls"></a>

## S129   What if prompts share a history?

**Several assignments use the same function. Earlier messages can supply the very file a later edit is meant to generate. These are counterfactual scores.**

For each profile in each language, consider a separate chat with all user messages from its roster in their recorded order. Use only strings in the current and earlier messages. Key each listing by the two contract descriptions, input and letter. Store it after deciding. A Python Pair request shows both programs.

Honor the client letter or use printed request probabilities. A non-tie Posterior message identifies the producing letter. For example, A produced the output if its probability equals the match frequency. Associate that output with A and the other output with B. Reuse the association when only the log or count is given. Invert below half. Keep on ties, absent information or missing replacement.

**Earlier alternative visible (Seen), desirable changes (Due) and exact copies made with full history.**

| Language | Order | Edits | Seen | Due | Copies |
| --- | --- | ---: | ---: | ---: | ---: |
| Python | Qwen3 | 720 | 630 | 280 | 245 |
| Python | Granite | 720 | 648 | 280 | 252 |
| JS | Qwen3 | 280 | 190 | 140 | 95 |
| JS | Granite | 280 | 180 | 140 | 91 |

**Expected successes out of all edits, with the stated number of previous messages available.**

| Language | Order | Edits | 0 | 1 | 10 | 20 | 80 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Python | Qwen3 | 720 | 360.0 | 362.6 | 404.6 | 450.6 | 500.0 |
| Python | Granite | 720 | 360.0 | 361.0 | 407.8 | 446.8 | 504.0 |
| JS | Qwen3 | 280 | 140.0 | 143.8 | 202.0 | 219.8 | 219.8 |
| JS | Granite | 280 | 140.0 | 143.2 | 202.8 | 216.6 | 216.6 |

The rule assumes flawless copying and delivery of a known reference. It reads no model answers. Shuffling individual messages offers little protection. If the alternative appears k times, only one of k + 1 equally likely relative ranks puts the edit before all of them. Here k is 144 for Python and 20 for JavaScript.

> Give the tested model only the current message and settings. Clear chats and retrieval between trials. All 5,440 prepared request hashes match single-message bodies. They cannot rule out hidden state inside a service.

[carryover/verify.py](../carryover/verify.py) · [carryover/results.json](../carryover/results.json) · [lab_edit/README.md](../lab_edit/README.md) · [lab_js/README.md](../lab_js/README.md) · [record.py](../record.py) · [Contents](#s-guide)
