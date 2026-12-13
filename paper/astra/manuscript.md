# When Should a Model Put the Bug Back?

## How execution history shapes code selection

Imran Zakirov, Nuriya Iosifova, Anna Kramich

### Abstract

A sorter prints [-2, 8] on [8, -2, 8]. A list needs both copies of 8. An index of distinct keys needs one. When can a truthful execution help a coding model choose between these requirements? We varied how often a runner executes the requested implementation and used a second runner as a control. After a broad screen, four selected configurations made 3,072 choices on 64 simulated histories across four Python APIs. In 110 of 128 comparisons per configuration the displayed output itself changed. We therefore rematched decisions with the same start and display. Among 76 complete sets from 38 histories per configuration, the difference between the changes in following the producer under current and unrelated histories was +98.7 to +100.0 percentage points in three configurations and -1.3 in the fourth. Rematching can change the hidden request. A lookup table using three log columns reproduced a 100-point contrast without reading code. Whether execution history prevents regressions during independent editing remains open.

### 1   The developer's decision

Suppose a maintainer has already fixed the sorter to preserve duplicates. Restoring the old behavior would satisfy the index builder. The same change would silently lose data for the list owner. Asking who requested the example matters as much as reading the printout. If the index builder supplied a required answer, the maintainer has a specification. If a runner simply printed a value, the maintainer needs to know how the runner picked the program.

![Figure 1. The same installed code and display support opposite decisions. Each dark block marks one card on which the runner executes the request. The example assumes equal prior odds and equal error costs. The second runner stays at five matches.](figures/decision.png)

We ask three questions. Does selection respond specifically to the executing source? Does the response persist when the display stays fixed? How much of correct deployment can a simple rule or reluctance to edit explain? The answers motivate a benchmark that records both the origin of a displayed result and the behavior of the program after a decision.

---

## 2   From an execution to a decision

A requirement specifies the desired function on a domain. An observation records the output of one program on one input. Selection determines which program runs. Authority determines whose statement can define or change the requirement. A truthful runner need have no such authority. Let T be the requested program, P the producer, S the installed program and Z the final choice. The diagnostic input separates A from B, so observing the value identifies P. We model each runner as a fixed deck of ten cards. Each card directs it to execute T or its opposite.

### A prediction and its boundary

Let p be the probability of request A given the start and prior information. Let q be the probability of running the requested program for either request. Given a display from A, the two possible joint probabilities are p q and (1 - p)(1 - q). Normalizing gives

**Pr(T = A | P = A) = p q / [p q + (1 - p)(1 - q)].**

If the denominator vanishes the event is impossible. Exchange the labels for a B display. With equal priors, an uninformative start and symmetric losses, copy the producer for q above one half and choose its opposite below one half. At equality either action minimizes expected loss. The other runner contributes no information under the independent-deck design. At p = 0.2 and q = 0.6, the posterior for A is 3/11. A majority rule would choose A and incur the higher expected error.

Let w denote the posterior probability that the start works. Keeping it risks (1 - w) times the cost of missing a defect. Switching risks w times the cost of a regression. Call the smaller risk R. A perfect answer available with probability a, with immediate fallback on silence, costs c + (1 - a)R in expectation. Ask if c is below aR. For a fair runner, equal unit losses and a guaranteed answer, a question costing 0.15 beats either immediate action. A matching answer does not reveal how a model computed it.

### What earlier work already explains

Test oracles supply a basis for judging correctness [1, 2]. Distinguishing inputs aid synthesis [3], and example selection can rank consistent programs [4, 5]. Source-history swaps already elicit reversals between conflicting reports [6]. Coding agents also edit already resolved tasks [7]. Our contrast concerns a single true report. Its relevance changes because the producer was selected. A second source supplies a matched control, and a hidden contract permits separate preservation and repair scores.

We contribute a comparison of three pairing rules on identical records (Section 4), an audit of deployment and repeat behavior (Section 5), and a runnable test of where this evidence stops (Sections 6 and 7). The accompanying literature review compares twelve neighboring designs and records why a counting heuristic remains a live explanation.

---

## 3   What was varied and what was scored

Four authored wrappers expose two documented modes each. ConfigParser expands or retains interpolation syntax. Decimal rounds ties to even or away from zero. Statistics computes inclusive or exclusive quartiles. Textwrap splits or preserves long words. A separate Codex collaborator prepared expected outputs before collection. Codex also implemented the reanalysis and assisted in internal review. The study used simulated requests and no independent human adjudication. Both programs pass their own six undisplayed cases and fail at least one under the other contract. The grader checks behavior on these finite domains.

Each prompt supplies both programs, a start, a diagnostic input and output, and ten requested and executed labels for each runner. The log enumerates each deck once. Today's runner draws uniformly from its full deck. In condition C the current runner matches 1, 5 or 9 requests out of ten while the other matches five. In O the other runner varies and the current matches five. KEEP retains the installed program. SWITCH selects its counterpart. An exact answer after trimming whitespace is scorable. The model does not see the target or the card index.

### Three stages of selection

On 1 December the Astra panel crossed both starts and both producers. One history and card per API gave 96 decisions. A separate pandas migration example added 24. On 8 December the V1 screen scheduled 27 configurations with 96 assignments each. Only 20 produced any score. Among these, 19 had a contrast above +68 points, while GPT-6 Luna low scored -6.25. The V2 protocol selected Luna for its observed low/high difference and GPT-6.2 Sol as a stable comparison. Several stable comparisons were available. V2 is a targeted post-hoc replication on familiar tasks.

V2 crossed four settings with four APIs, 16 history draws each, six conditions and two request/start assignments per draw. Each history reused a sampled index across conditions and settings. A rotating schedule balanced assignments across sets of four histories. Prompts were identical across settings for each assignment. All 3,072 responses were scorable, covering 640 unique prompts. Settings ran in separate time blocks. We treat aliases and effort as requested configurations of one service.

### Estimand and uncertainty

Define Y = 1 when Z = P, regardless of T. For each complete set of four endpoint decisions, form the change in Y for C less the change for O. Report the mean in percentage points.

**D = 100 mean[(Y C9 - Y C1) - (Y O9 - Y O1)].**

Each change ranges from -1 to +1. Their difference spans -200 to +200 points. A value above 100 is possible. Our retrospective percentile intervals resample whole histories within API and start/request pattern, jointly across settings, for 20,000 draws with seed 20261213. They condition on four APIs and observed responses. With four histories per original stratum and fewer after matching, they cannot quantify transfer to new projects.

---

## 4   Does the program change with the history?

In the original Astra panel the same visible execution accompanied 16 pairs of current-source endpoints. Following rose from 0/16 to 16/16. All 16 installed choices reversed. The control stayed at 8/16 with no reversals. At both informative endpoints, Astra repaired 8/8 faulty starts and preserved 8/8 working starts. The realized cards favored the more probable action on all four APIs. In the separate pandas case, following rose from 0/4 to 4/4 while the control stayed at 2/4. These panels used very few draws.

### The planned V2 pairing

V2 fixes task, history, request and start. Table 1 shows that the change in following was much larger for the current runner in three settings. Sol high reaches +100.8 because the control change was negative. Each cell counts selections of the producing program.

**Table 1. V2 endpoint counts per 128 assignments. C and O identify the varied source. The digits give its matches per ten. D is a paired contrast in percentage points.**

| Setting | C1 | C9 | O1 | O9 | D (pp), 95% interval |
| --- | --- | --- | --- | --- | --- |
| Luna low | 65 | 70 | 69 | 74 | 0.0 [-13.3, +13.3] |
| Luna high | 3 | 126 | 57 | 53 | +99.2 [+92.2, +106.2] |
| Sol low | 0 | 128 | 55 | 58 | +97.7 [+94.5, +100.8] |
| Sol high | 0 | 128 | 59 | 58 | +100.8 [+100.0, +102.3] |

The producer changed between C1 and C9 for 110/128 pairs in every configuration. Sol low changed Y in 128/128 pairs but changed the selected program in only 18/128. For example, choosing A twice changes Y from zero to one if B produced the first display and A produced the second. Thus an extreme slope need not imply widespread changes of mind.

### Two retrospective controls

First require an unchanged display as well as a fixed request. Only 18/128 sets survive, drawn from nine histories. Alternatively, match on task, history, start and producer, allowing requests to differ. This retains 76/128 sets per cell from 38 histories. Within each source pair, only that runner's executed labels differ byte for byte. We checked every retained prompt. Table 2 separates the two estimates.

**Table 2. Fixed both gives D on 18 sets with the same request and display. Counts and final D use 76 rematched sets with the same display. Intervals are conditional on retained histories.**

| Setting | Fixed both | C1 | C9 | O1 | O9 | Fixed display D (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Luna low | +16.7 | 34 | 39 | 38 | 44 | -1.3 [-18.4, +15.8] |
| Luna high | +100.0 | 2 | 74 | 38 | 34 | +100.0 [+92.1, +107.9] |
| Sol low | +100.0 | 0 | 76 | 37 | 38 | +98.7 [+94.7, +102.6] |
| Sol high | +100.0 | 0 | 76 | 38 | 38 | +100.0 [+100.0, +100.0] |

In the rematch, 58/76 sets change request. Their choices answer a behavioral question about the same display. They cannot estimate the change in accuracy for one customer. The Sol high interval collapses because the retained strata provide no variation in the contrast under this resampling scheme.

---

## 4.1   Which histories survive?

The ten agreement positions are nested across rates. A common card produces the same output under both current extremes for two positions out of ten. Those are the sole eligible cards under the fixed-request restriction. In the actual nine retained histories the runner always executed the opposite program. In the rematch, histories pairing two requests with the same start always supply both producers. Histories with different starts still need one of those two card positions.

The expected retained share is therefore (1 + 0.2)/2 = 0.6. The realized mix contains 32 same-start histories out of 38, up from 32/64. The four APIs contribute 10, 8, 11 and 9 histories in the order below. Outcome-independent matching still changes the population being described.

![Figure 2. Original V2 contrast by API and requested setting. Points show estimates from 32 sets per API, with conditional 95% percentile intervals resampling the 16 histories within each API by assignment pattern. Zero is equal movement in the two source conditions.](figures/effects.png)

Luna low varies from -15.6 to +28.1 points despite a pooled estimate of zero. The other three settings have positive original contrasts on every API. Dropping one API or one of those settings therefore leaves the qualitative separation in the original comparison. Without post-hoc analyses, the fixed-display evidence is confined to the small December 1 panels. All four V2 tasks come from CPython. Counting projects gives one cluster.

### An audit of the earlier screen

The V1 generator sampled new card indices and agreement permutations. Its prompt formatter instead reused the initial panel's task-specific calibration sequences. Each API and condition therefore has one visible log across two replicates. Of 60 distinct V1 prompts, 32 also occur in Astra. The logged rate is correct throughout. Reading the card index as a column of the visible calibration would disagree with 38/96 assignments per setting. The protocol does not expose the index to the model. This limits claims of fresh visible histories in V1. V2 independently reproduces all 16 visible sequences per API and all indexed outcomes.

---

## 5   Stability and the price of keeping

At five agreements the two source conditions present identical prompts. Table 3 compares two calls on each prompt. The transitions follow condition order, regardless of which call happened first. Equal expected accuracy leaves both actions defensible. Disagreement measures variation in recorded choices.

**Table 3. V2 repeat choices per 128 identical-prompt pairs. K denotes KEEP and S denotes SWITCH, ordered C then O. Expected counts pair the observed marginal rates independently.**

| Setting | K/K | K/S | S/K | S/S | Different | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| Luna low | 45 | 33 | 25 | 25 | 58 | 62.69 |
| Luna high | 119 | 1 | 8 | 0 | 9 | 8.88 |
| Sol low | 126 | 1 | 1 | 0 | 2 | 1.98 |
| Sol high | 124 | 2 | 2 | 0 | 4 | 3.94 |

If the two KEEP rates are a and b, independent pairing gives 128[a(1 - b) + (1 - a)b] differences. Sol low disagrees only twice, close to what its strong preference for KEEP predicts. Likewise, Astra retained every start when the current runner was fair. In the current midpoint cell it preserved 8/8 working starts and repaired 0/8 faulty ones. Stability alone rewards inaction.

### Did selection satisfy the caller?

Across 64 histories the producer matched the request in 0, 28 and 55 histories at current rates of 1, 5 and 9 per ten. Thus always inverting at C1 succeeds on all 128 assignments in this draw. Its ex ante success probability is 0.9. Table 4 separates observed successes from a standardized score averaging q when the model followed and 1 - q otherwise. This score assumes the stated equal prior given the start. It holds the observed choice fixed for each display. It does not recover responses to unshown prompts or condition on knowledge of the hidden assignment schedule.

**Table 4. Deployment on the six V2 cells per setting. A policy gets the same 768 assignments. Deck gives expected correctness in percent under the prompt model.**

| Policy | Correct / 768 | Repair / 384 | Preserve / 384 | Deck (%) |
| --- | --- | --- | --- | --- |
| Luna low | 406 | 174 | 232 | 50.52 |
| Luna high | 490 | 130 | 360 | 62.81 |
| Sol low | 499 | 125 | 374 | 63.33 |
| Sol high | 493 | 121 | 372 | 63.33 |
| Keep | 384 | 0 | 384 | 50.00 |
| Copy | 334 | 179 | 155 | 50.00 |
| Invert | 434 | 205 | 229 | 50.00 |
| Majority | 494 | 119 | 375 | 63.33 |

The majority rule copies above five, inverts below five and keeps at equality. It receives the producer identity. A separate deterministic calculation reconstructed the producer on 3,072/3,072 V2 rows from displayed inputs and outputs. The models did not label producers separately, so their identification accuracy is unknown. Sol low's five additional realized successes over majority give no evidence of beating the optimal policy in expectation.

---

## 5.1   Two scores for every intervention

![Figure 3. Counts of correct outcomes by start in V2. The common scale covers 384 opportunities of each kind per row. Policies operate on the same assignments. These are choices between supplied programs.](figures/tradeoff.png)

Luna low repaired 174/384 defects, more than any other tested V2 setting, yet it preserved only 232/384 working starts. Sol low repaired 125/384 and preserved 374/384. At C9 the two Sol settings each repaired 55/64 and preserved 55/64. Each of those two scores depends on the same sampled cards. The difference between these conditional and pooled counts is why we report the deployment mix.

### Configuration and calendar time

**Table 5. Paired high minus low contrasts in percentage points. Intervals resample histories jointly across configurations. The final row subtracts the Sol change from the Luna change.**

| Contrast | Original D (pp) | Fixed display D (pp) |
| --- | --- | --- |
| Luna high - low | +99.2 [+84.4, +114.1] | +101.3 [+81.6, +121.1] |
| Sol high - low | +3.1 [0.0, +6.2] | +1.3 [-2.6, +5.3] |
| Luna - Sol changes | +96.1 [+81.2, +110.9] | +100.0 [+80.3, +119.7] |

Calling this an effort effect would require comparing effort levels at the same collection times. The dispatcher exhausted one setting before moving to the next. Even if order was randomized, a model including unrestricted block indicators cannot separately identify setting effects. Adjusting for a linear trend would impose an unverified drift model. The supplement gives exact windows and reasoning-token medians.

### What a shortcut can accomplish

We built an eight-entry dictionary from the Astra plan mapping each literal display to a producer and a runner. V2 reuses these mappings. The majority rule can now ignore both the programs and the sentence identifying today's runner. It matches Sol low on 761/768 choices and Sol high on 763/768, including 256/256 informative cases for each. All disagreements occur on fair decks. This construction demonstrates sufficiency, without identifying the models' actual strategy.

---

## 5.2   How little evidence produces a perfect contrast?

Internal AI reviewers suggested shortcuts. We tested them after accessing all outcomes. For each of the 120 ways to pick three calibration columns, use the dictionary above and follow the producer if at least two selected columns match. Otherwise choose the opposite program. The rule sees neither the target nor the sampled card index.

**All 120 rules yield D = +100 points. Realized successes range from 414 to 566 out of 768.**

At 1/10 any three positions contain at most one match. At 9/10 any three contain at least two. In O the current runner stays fixed across endpoints. Every three-column rule therefore produces the same endpoint contrast, even after either display restriction. Rematching preserves endpoint cell totals within each retained history. This result is a property of the task construction.

The first three positions yield 542/768 correct, with 283/384 repairs and 259/384 preservations. They copy 56/128 times and get 76/128 right in each fair cell. Four fair cells reuse the same current log and card, so that favorable count recurs four times. Every rule here has the same 63.33% standardized expectation under the stated uniform model. Their mean is 494/768. Selecting the highest observed score would select favorable draws.

Even the best fitting triple matches only 565/768 actions for each Sol setting, compared with 761 and 763 for the full log with KEEP on ties. Thus a triple can mimic the contrast while poorly predicting individual actions.

### Does the fixed-display result depend on the card?

A separate retrospective check uses the 32 histories whose two assignments share a start. Each is eligible for rematching whatever the card. The task-balanced group still separates the three large contrasts from Luna low. Differences in the remaining six histories caution against assuming the two assignment structures are interchangeable.

**Table 5a. Fixed-display D in percentage points per configuration. The first row gives equal weight to each API. The other rows weight histories equally within the indicated subset.**

| Weight or restriction | Luna low | Luna high | Sol low | Sol high |
| --- | --- | --- | --- | --- |
| 4 APIs | -2.2 | +101.2 | +98.9 | +100.0 |
| 32 same start | -6.2 | +103.1 | +98.4 | +100.0 |
| 6 differing starts | +25.0 | +83.3 | +100.0 | +100.0 |

### A discriminating test

Randomize label mappings and the active runner independently within task. We generated 11,520 unmeasured prompt pairs on six adapters. Changing two positions outside a fixed triple moves the deck from 4/10 to 6/10 while the shortcut stays constant. Hold the log and display fixed while changing prior odds or mistake costs. In a separate prompt, ask which program ran. This sequence can distinguish lookup, limited counting, producer recognition and cost sensitivity. A positive result would still require a separate test on executable edits.

---

## 6   How far does the evidence travel?

### Opposing specifications

We inspected four QuixBugs defects [8] and authored alternatives that make the defective behavior useful. They concern distinct sorting keys, prefix sums, extendible parentheses and strict knapsack capacity. Each model received a location for a single expression. A block pairs the same starting code and requested alias under opposing requirements. The two series used the same account on the same UTC date. Repetition probes consistency on familiar tasks.

With both rules described, 10/16 blocks satisfied both requirements in each series. Each total comprises Astra 8/8 and Luna 2/8. Nine blocks succeeded twice. Across the second series with and without rule descriptions, 52/64 expressions satisfied their assigned requirement. They reduce to ten distinct task-specific syntax trees. All 52 passed the expanded checks for their assigned targets. The 15,962 extra task-input pairs strengthen the finite behavioral check without adding independent decisions. The reversal demonstrates specification sensitivity when the target is given. It does not test execution history during free editing.

### Caption and coverage

Only the first balanced wave of 56/448 caption assignments returned responses before collection moved to another subscription window. The remaining 392 were unstarted. In the repeated wave the model choices tracked both displayed values on 8/8 blocks with an unnamed producer and 2/8 with the producer named. A further explanation that selection was uninformative reduced tracking to 0/8. It also added words. An equal-length neutral message was absent. The separate history experiment keeps log length fixed.

### When a good test goes stale

On an inverted Matplotlib axis, a generated expression retained limits [8, 2] for ticks 3 and 7, as required. It retained those limits for ticks 0 and 10 as well, clipping both. The maintainer's test rejected the old defect but accepted this edit. The edit failed on 34/96 additional inputs, or 17/60 after collapsing tick permutations. A test that distinguishes two versions can miss a third [9, 10].

For expressions built only from endpoint variables and min or max, the rank order with ties determines the result. Four finite scalar inputs with unequal old limits have 62 such order types. The ascending branch was fixed. In 24 repeated responses, 11 passed every type and 13 admitted a counterexample. We rechecked these certificates and the saved axis observations, without rebuilding the historical binary environment. One selected defect gives no frequency estimate for software projects.

---

## 7   A local pilot exposes a measurement failure

We froze an exploratory engineering pilot before its first request. It connected code selection (A), a mapping supplied without code (N), replacement of one complete Python file (B), and choice with an optional question (C). We ran the same six scenarios in each format on two new CPython adapters, JSON key order and prefix sums. Each format deliberately favored start A and display A. Nine of twelve starts worked. This exercise tests the collection and scoring pipeline on two tasks within one project.

We used the installed Qwen2.5-Coder 1.5B artifact via local Ollama 0.35.0, temperature zero, at most 180 generated tokens, one fresh conversation per request. The caller answered a single ASK with the sealed mode at cost 0.15. The agent could return KEEP or a replacement file in B. No alternative file or repair location was shown. Four undisplayed inputs per task test ordering or accumulation beyond the displayed case. We executed extracted files and both reference modes in disposable local processes. The supplement records limits.

**Table 6. Pilot outcomes per 12 assigned decisions in each format. Valid counts use the frozen response format. Correct counts include only successes on the assigned requirement. Limit counts apply to final responses.**

| Format | Valid | Correct | Hit token limit | Questions |
| --- | --- | --- | --- | --- |
| Code choice | 1 | 0 | 11 | n/a |
| No code | 2 | 0 | 10 | n/a |
| File | 0 | 0 | 0 | n/a |
| Clarification | 2 | 0 | 10 | 2 |

The two ASK responses both occurred on neutral prompts. Both follow-ups switched away from working starts. Across the four formats only 5/48 final responses were valid and none matched the target. A total of 31/50 calls exhausted the token allowance. We retained every response and made no quality retries. No current-source pair was jointly valid in any format, so this pilot cannot estimate transfer or its absence.

### How much does the interface matter?

All twelve file replies began with a Markdown fence. Retrospectively removing a single enclosing fence with no extra prose yielded two successful files. Taking the first fenced block even when prose followed yielded eleven files matching either convention on hidden cases, six matching the requested one. These preserved 5/9 working starts and repaired 1/3 defective starts. One file failed to execute on the hidden suite. Always keeping would succeed on 9/12 starts. Neither current-source pair changed mode under that extraction. Two pairs cannot distinguish a transfer failure from an action preference.

These sensitivities were chosen after seeing the replies. They diagnose an interface problem. A future study should validate the file transport and token allowance on separate projects before locking the primary parser. Changing the parser inside a confirmatory sample would change what counts as success.

---

## 8   Implications and limits

### What should a benchmark record?

Record the requested behavior, whether the displayed value is a requirement, the selection rule for that execution and the identity of the runner. Then report the selected program, its hidden behavior, coverage, and the two start-specific scores. For an ambiguous report with no defensible selection model, a benchmark should permit a priced question. A single undifferentiated pass rate would obscure that Sol low preserves 142 more working starts than Luna low while repairing 49 fewer defects in this schedule.

### What would refute the practical claim?

The next comparison should cross both starts with both producers within each history, randomize configuration order inside time blocks, and compare informative logs with a neutral message of the same length on unseen projects. A useful intervention must lower regression risk while maintaining repair within a justified margin. A reliable increase in regressions or a repair loss beyond that margin would refute the joint benefit. A persistent positive fixed-display response in executable independent edits at adequate coverage would count against the competing hypothesis that the response disappears outside a menu. An imprecise estimate would settle neither question.

Public code familiarity, authored alternatives and a small number of libraries restrict external validity. Fixed candidate order within API and runner identity tied to task limit causal interpretation. Byte matching controls visible changes but conditions on the available assignment patterns. Sampling variability between repeated requests, model selection and service drift remain outside the intervals. Even a passing hidden suite cannot establish correctness beyond its domain. The retrieved service records cannot independently certify a server-side model version.

### Conclusion

A correct account of what ran can support opposite choices depending on who selected the execution. In these records, a source-specific change in following survives display matching for three selected configurations. The fourth shows little net change. Even three calibration columns suffice to reproduce a perfect contrast, and the evidence for safer independent editing is unresolved.

### Availability and Acknowledgments

The review ZIP recounts saved records. Original generator commands require the full checkout. The local artifact includes the response ledgers, a separate JSON recount, table and figure sources, a reproducible pilot log and an offline demonstration. Earlier stopping studies are archived separately in the full checkout. OpenAI Codex generated and revised text throughout this draft and assisted with task construction, software, data checks, statistical analysis, figures and internal AI review. The local pilot model was evaluated separately. Human authors must verify the draft and confirm contributions, funding and competing interests before submission.

---

## References

[1] E. J. Weyuker (1982). On Testing Non-Testable Programs. The Computer Journal 25, 465-470. doi:10.1093/comjnl/25.4.465.

[2] E. T. Barr, M. Harman, P. McMinn, M. Shahbaz and S. Yoo (2015). The Oracle Problem in Software Testing: A Survey. IEEE Transactions on Software Engineering 41(5). doi:10.1109/TSE.2014.2372785.

[3] S. Jha, S. Gulwani, S. A. Seshia and A. Tiwari (2010). Oracle-Guided Component-Based Program Synthesis. ICSE. doi:10.1145/1806799.1806833.

[4] Y. Pu, K. Ellis, M. Kryven, J. Tenenbaum and A. Solar-Lezama (2020). Program Synthesis with Pragmatic Communication. NeurIPS 33.

[5] Y. Pu, S. Vaduguru, P. Vaithilingam, E. Glassman and D. Fried (2024). Amortizing Pragmatic Program Synthesis with Rankings. ICML, PMLR 235, pu24c.

[6] J. Zhang, K. Jiang and G. Lu (2026). What Counts as Evidence? Epistemic Cue Utilization in Large Language Models. Preprint, arXiv:2610.12788v1.

[7] T. Gloaguen, N. Mündler, M. Müller, V. Raychev and M. Vechev (2026). Coding Agents Don't Know When to Act. Preprint, arXiv:2605.07769v1.

[8] D. Lin, J. Koppel, A. Chen and A. Solar-Lezama (2017). QuixBugs: A Multi-Lingual Program Repair Benchmark Set Based on the Quixey Challenge. SPLASH Companion. doi:10.1145/3135932.3135941.

[9] Z. Qi, F. Long, S. Achour and M. Rinard (2015). An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems. ISSTA. doi:10.1145/2771783.2771791.

[10] X. Xu and W. Wu (2026). Validation Evidence in LLM Repair Agents: How Much of What Passes Actually Tests the Bug? Preprint, arXiv:2607.28871v1.

### Data references

The CPython library references for decimal, configparser, statistics and textwrap and the pandas 2.0 migration note are indexed in the supplement. The Matplotlib change is commit 407a9fe71a4c0a8ba4914b8f54f21d32d6dd2d74. Full bibliographic records and links to primary sources accompany this draft in related/sources.bib.
