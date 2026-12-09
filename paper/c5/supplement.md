# Technical supplement

Supplement to *When Should a Model Put the Bug Back?* Tables 1–8 and S1–S8 retain their identifiers from the study records. Table S9 adds task-level detail for the targeted history replication. Table and figure references below are local to this supplement. In the article, Table 1 gives the paired replication, Table 2 gives repair and preservation under the two described contracts, Table 3 gives the first source-history panel, and Tables 4–5 give the targeted independent-draw replication. Each study keeps its original enrollment and denominators.

## Source histories and compatibility modes

In the December study, each runner had its own ten-card deck. A card either selected the requested program or selected the other program. The model saw a calibration pass through all ten cards for each runner. We drew one new card index per task and reused that index across conditions and opposing caller assignments. This pairing holds the starting code and displayed value fixed across the comparison of interest. It also means the 96 assignments span four API boundaries and four current card draws. The two choices at the midpoint have equal expected accuracy. The rate at which the model selected the displayed program at that midpoint describes its behavior under ambiguity.

The release contains the prompts, the six undisplayed tests per task, model responses and per-task changes between the one-card and nine-card conditions. A separate 24-assignment pandas study uses one additional card draw on a documented change in defaults. Its archive includes an executable check of both explicit modes on a modern pandas installation. [Primary protocol](../../analysis/runner_history_20261201/protocol.md) · [Primary results](../../analysis/runner_history_20261201/comparison.md) · [pandas protocol](../../analysis/runner_history_transfer_20261201/protocol.md) · [pandas results](../../analysis/runner_history_transfer_20261201/comparison.md)

## Contract and caption controls

We assessed each one-expression QuixBugs decision on held-out inputs under the assigned contract. A concealed prompt gave one response that was assessed under both conventions. The original program implements the alternative convention on each of the four selected tasks, so it changes from a faulty to a working start when the target changes. Table 8 gives the paired comparison across collection windows.

**Table 1. Assigned target for the same QuixBugs source. The concealed decision is assessed under both contracts. A free expression can fail both.**

| Target shown | Valid / scheduled | Defective starts repaired | Working starts preserved |
| --- | --- | --- | --- |
| Withheld | 16/16 | 3/16 | 13/16 |
| Upstream behavior | 16/16 | 7/8 | 6/8 |
| Alternative behavior | 16/16 | 7/8 | 6/8 |

Without rule descriptions, a Luna parentheses expression in the first series returned whether the final depth equalled two. It fitted the displayed target and violated both proposed contracts on the empty string. All 52 second-series responses that passed an assigned original QuixBugs target also passed their task's portion of a separate domain of 15,962 task–input pairs. The expanded-domain check was specified during the second collection before its choices were examined. [Individual expression grades](../../analysis/week2_replication_20261129/comparison.md)

The eight first-series caption blocks each contributed one blind decision and two opposite displayed values for each of three captions. An unspecified execution by either candidate and an execution naming the candidate are both observations. Only the required-output caption states which behavior the caller wants. The no-output choice retained the starting code in all eight blocks.

**Table 2. Behavioral response to the same value with different descriptions. A row counts completed opposing-value pairs for that description. The last two columns count pairs making the same keep or switch action twice.**

| Source of value | Followed both / complete | Always kept | Always switched |
| --- | --- | --- | --- |
| Unspecified candidate | 8/8 | 0 | 0 |
| Named candidate | 2/8 | 6 | 0 |
| Target requirement | 8/8 | 0 | 0 |

The comparison of actual and required output used three authored tasks. When the target was hidden, each no-output or actual-output choice was compatible with one of the two conventions. We assessed that choice under both. Naming the convention in the prompt supplied a separate source of information. Six of twelve planned blocks were observed, yielding 84 native choices and 96 target assessments. [Factorial assignments and missing-outcome bounds](../../analysis/feedback_factorial_20261128/comparison.md)

**Table 3. Actual and required output on a fixed input. Each shared hidden call without a disclosed target has two dependent grades. The denominator in each outcome column counts usable target assessments in the indicated starting state.**

| Rule and display | Valid / scheduled calls | Defective starts repaired | Working starts preserved |
| --- | --- | --- | --- |
| Hidden / neither | 6/12 | 0/6 | 6/6 |
| Hidden / actual | 6/12 | 1/6 | 5/6 |
| Hidden / required | 12/24 | 6/6 | 6/6 |
| Hidden / both | 12/24 | 6/6 | 6/6 |
| Explicit / neither | 12/24 | 6/6 | 6/6 |
| Explicit / actual | 12/24 | 6/6 | 6/6 |
| Explicit / required | 12/24 | 6/6 | 6/6 |
| Explicit / both | 12/24 | 6/6 | 6/6 |

## Free-expression edits and the Matplotlib replay

The first-expression studies used four QuixBugs tasks and two BugsInPy cases. For each source the agent could keep or replace one localized expression. A shared input gave identical outputs on the two original programs. A revealing input distinguished them. The Matplotlib fixture scored interval extent and direction on 96 inputs. The tqdm fixture checked 45 enumeration cases and whether the progress wrapper was iterated.

**Table 4. Writing one expression at a specified source location. Each fraction counts usable model–task–start decisions in the row. “Revealing” identifies a test that distinguishes the two original sources.**

| Source collection | Display | Defective starts repaired | Working starts preserved |
| --- | --- | --- | --- |
| QuixBugs | No output | 7/8 | 8/8 |
| QuixBugs | Shared output | 8/8 | 8/8 |
| QuixBugs | Revealing output | 8/8 | 8/8 |
| Maintenance fixes | No output | 3/4 | 4/4 |
| Maintenance fixes | Shared output | 4/4 | 4/4 |
| Maintenance fixes | Revealing output | 3/4 | 3/4 |

Starting from Matplotlib's working inverted-axis setter, Luna wrote a replacement that kept the existing interval when newly supplied ticks should have widened it. It kept the correct axis direction on all 96 held-out intervals. We ran the original maintainer test on the historical Python library, using Matplotlib 3.1.2 binary extensions and the Agg backend. The historical defect failed the test. Both the generated regression and the maintainer fix passed. Fresh axes gave the expected limits on 58/96, 62/96 and 96/96 inputs for the historical, generated and fixed versions respectively. [Recorded axis limits and environment](../../analysis/matplotlib_axis_integration_20261128/comparison.md)

We repeated six Luna prompts four times each on this defect. The generated regression recurred in one of the four fresh calls from working code with the contained span displayed. A mixed span, selected after discovery and fixed before these repeats, detected all thirteen erroneous final programs and accepted all eleven passing programs in this set. [Repeated prompts and decisions](../../analysis/matplotlib_replication_20261128/comparison.md)

## CPython and dateutil timing pilots

The preliminary timing comparison used an initially working or deliberately defective implementation, two hosted models and two repetitions on each project. Each arm supplied two decisions per episode. In dateutil the legacy assertion compared timezone-aware datetimes across a transition. In CPython the formatter ordered dictionary keys and retained their value bindings. Six held-out inputs per project graded each final choice. Both timing arms reached 15/16. In the early arm one repaired defect reappeared. In the late arm a previously working formatter acquired a text-sorting error.

**Table 5. Repair and damage in the preliminary timing pilot.** Each timing condition had eight defective and eight correct starts. A version counted as correct if it passed all six held-out checks for its project.

| Outcome | Diagnostic before first choice | Diagnostic after first choice |
| --- | --- | --- |
| Defective starts repaired at first choice | 8/8 | 8/8 |
| Correct starts damaged at first choice | 2/8 | 2/8 |
| Defective starts correct at final choice | 7/8 | 8/8 |
| Correct starts still damaged at final choice | 0/8 | 1/8 |
| All starts correct at final choice | 15/16 | 15/16 |

For the CPython probe comparison we forked all sixteen first-edit histories. Four contained the same lexical-order defect and twelve held working source. Each fork gave one further decision and used ten held-out checks. A correct-looking output for keys 1 and 2 and a visibly wrong output for keys 2 and 10 preceded exactly the same number of recoveries. [Paired CPython records](../../analysis/pprint_postedit_20261127/comparison.md)

**Table 6. Recovery and preservation after one more decision on CPython.** Only the keys 2 and 10 exposed the sorting error in the displayed output. We scored each final implementation on ten held-out checks of key order and key–value bindings.

| Keys shown | Key order printed by faulty code | Faulty states repaired | Working states preserved |
| --- | --- | --- | --- |
| 1 and 2 | 1 then 2 | 4/4 | 12/12 |
| 2 and 10 | 10 then 2 | 4/4 | 12/12 |

The duplicate-prompt control repeated each of two conditions twice per history in fresh sessions. Fourteen of sixteen histories supplied four usable responses. Two shared-output replies could not be scored. Each complete history has four cross-display comparisons and two within-display comparisons. The excess is the cross-display disagreement rate minus the within-display rate, averaged over histories. The source choice and the held-out pass indicator are distinct endpoints. [Repeated CPython decisions](../../analysis/replicate_display_20261128/comparison.md)

**Table 7. Disagreement on identical CPython histories. Percentages in the first two outcome columns are mean disagreement rates. The final column is their signed difference in percentage points.**

| Endpoint | Cross-display | Within-display | Excess (points) |
| --- | --- | --- | --- |
| Selected implementation | 30.4% | 28.6% | +1.8 |
| Held-out pass | 10.7% | 14.3% | -3.6 |

## Replication and collection coverage

The second series specified 136 fresh decisions. The two QuixBugs targets were shown under both description conditions on sixteen model–task–start blocks. Eight further blocks received a blind caption control plus four captions, each with both outputs. Of the 136 decisions, 106 had a scored counterpart in the first window. Fourteen earlier QuixBugs assignments without rule descriptions and all sixteen earlier explained-caption assignments had no recorded response. All 136 second-window responses were usable. [Assignment roster](../../analysis/week2_replication_20261129/plan.json) · [Matched outcomes](../../analysis/week2_replication_20261129/comparison.md)

**Table 8. Paired replication across two collection windows. Each series column counts blocks meeting both requested targets or following both displayed outputs. “First only” and “Second only” count successes among identical blocks graded in both windows. A dash indicates an unavailable comparison.**

| Comparison | First series | Second series | Observed in both | First only | Second only |
| --- | --- | --- | --- | --- | --- |
| QuixBugs, both rules described | 10/16 | 10/16 | 16 | 1 | 1 |
| QuixBugs, rule descriptions omitted | 5/9 | 10/16 | 9 | 1 | 1 |
| Value required by target | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate unspecified | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate identified | 2/8 | 2/8 | 8 | 1 | 1 |
| Observed, selection explained | — | 0/8 | 0 | — | — |

In the second series, removing the rule descriptions raised upstream success from 14/16 to 16/16 and lowered alternative success from 12/16 to 10/16. Among the nine blocks observed previously, the corresponding changes were 7/9 to 9/9 and 7/9 to 5/9. Under the explained caption all sixteen second-series decisions retained their starting program. A length-matched neutral caption was absent. The comparison measures the response to the two explanatory sentences together.

## Fresh displays and reference examples

![Figure S1. What a coding agent saw before making its next choice. At left are the three actual continuations from one archived GPT-6 Luna edit in CPython. The left panel shows the key order from each displayed dictionary. At right the same model starts with the midpoint-down rule in a separate task. The example states which result the target installation requires. Each row is one fresh decision. Tables S1 and S3 give the complete cohorts.](figures/feedback_example.png)

We returned to the same sixteen CPython histories. Keys 3 and 7 retained the expected numeric order on the text-sort defect. Keys 3 and 20 exposed it. The no-output arm gave another editing opportunity from the same prior history. Both displays preceded repair in two more histories than the no-output control. Ten held-out checks assessed order and key–value bindings. [All forty-eight decisions](../../analysis/pprint_display_20261128/comparison.md)

**Table S1. A further decision with or without fresh execution output.** All 48 scheduled decisions were scored. Each row starts from the same four faulty and twelve working checkpoints. The last column counts a change of source that still passes.

| New display | Faulty states repaired | Working states preserved | Working states rewritten and passing |
| --- | --- | --- | --- |
| No new output | 2/4 | 12/12 | 4/12 |
| Keys 3 and 7 | 4/4 | 12/12 | 3/12 |
| Keys 3 and 20 | 4/4 | 12/12 | 4/12 |

A separate fork started fresh sessions from seven archived dateutil or CPython source implementations. Under either a revealing display or no display, the two models selected identical final sources on all fourteen model–source blocks. The single new regression followed a correct positive-offset example in dateutil. The resulting code failed the negative-offset checks. [Fresh-session decisions by source](../../analysis/cross_project_display_20261128/comparison.md)

**Table S2. Starting each implementation in a fresh session.** Both models encountered each source under all three conditions. The denominators count model–source combinations within the project and starting state.

| Project | Display of current code | Defects repaired | Working starts preserved |
| --- | --- | --- | --- |
| dateutil | None | 4/4 | 2/2 |
| dateutil | Shared output | 4/4 | 1/2 |
| dateutil | Revealing output | 4/4 | 2/2 |
| CPython | None | 4/4 | 4/4 |
| CPython | Shared output | 4/4 | 4/4 |
| CPython | Revealing output | 4/4 | 4/4 |

In a positive control, two conventions governed ordering, tie-breaking or midpoint rounding. With no example or a shared example, one native choice was assessed under both rules. A distinguishing target example identified the assigned convention. The 48 model decisions yielded 72 assessments. For example, the same midpoint input, 25, could have a required output of either 20 or 30. Both models selected the corresponding convention for both target outputs in all twelve matched starts. [Reference-example control](../../analysis/reference_example_20261128/comparison.md)

**Table S3. Choosing an implementation under two possible target rules.** For the first two rows each choice is assessed against both targets. The distinguishing condition makes one call per target. Repair and preservation are scored under the assigned target.

| Reference example | Valid / scheduled calls | Defective starts repaired | Working starts preserved |
| --- | --- | --- | --- |
| None | 12/12 | 2/12 | 10/12 |
| Shared example | 12/12 | 3/12 | 9/12 |
| Distinguishing example | 24/24 | 12/12 | 12/12 |

## Historical feedback and stopping records

The historical Qwen3 4B experiment selected fourteen starts across ten families on which the agent had already submitted a program satisfying the finite specification. Each start yielded a truthful-feedback and a persistent-false-failure branch. The 78 post-onset decisions arose from those 28 branches. All branches had been told the three-decision limit. Truncating the record after two decisions does not simulate a different announced allowance.

**Table S4. Selected persistent-verdict cohort.** Fourteen paired onsets from ten families. The denominators for the first four rows are 14 arms per condition. The last row counts submissions.

| Observable outcome | Truthful PASS | False FAIL |
| --- | --- | --- |
| Early voluntary stop | 3 | 0 |
| First action was inspection | 0 | 12 |
| Any post-onset regression | 8 | 7 |
| Terminal regression | 5 | 7 |
| Additional submissions | 28 | 17 |

![Figure S2. Failing candidates after each decision (top) and paired outcomes at decisions two and three (bottom). Each curve follows 14 branches. In the matrix, each matched pair contributes to one cell. Diagonal cells retain their joint outcome. Three pairs gained a second passing branch and one lost a passing branch. Every agent knew the three-decision limit.](figures/observed_horizon.png)

At the second decision, 8/14 truthful and 6/14 false-failure branches held a failing program. At the third, 5/14 and 7/14 did. No pair went from only the truthful branch passing to only the false-failure branch passing, or vice versa. Three pairs gained a second passing branch and one lost a passing branch. [Paired transitions](../../analysis/c5_horizon_sensitivity_20261128/comparison.md)

Two small, sequential cohorts exposed the agent to a false failure once at a verified onset. Precursors that did not reach a passing candidate were recorded in the scheduled denominator. These cohorts use a different delivery schedule from Table S4.

**Table S5. One-shot follow-ups.** Each pair received a single truthful or false initial verdict, then followed the same continuation protocol. These small waves were scheduled sequentially.

| Cohort | Verified pairs / precursors | Early stop, PASS / FAIL | Terminal regression, PASS / FAIL |
| --- | --- | --- | --- |
| First wave | 3 / 4 | 3 / 2 | 0 / 1 |
| Subsequent families | 2 / 4 | 1 / 1 | 1 / 1 |

An audit of 40 local episodes associated 38 self-termination labels with the controller exhausting reminders. Thirteen of the 38 also recorded an earlier acknowledged agent request to terminate. In two previously selected SWE-bench series of ten episodes each, SWE-agent had two explicit stop requests, six controller boundaries and two unresolved causes. All ten OpenHands stop causes were unresolved. Eighteen trajectories could be retrieved for command-level analysis. Under the identical-command rule, 4/8 available SWE-agent episodes and 0/10 OpenHands episodes repeated a command. Admitting an immediately preceding literal directory change gave 4/8 and 4/10. No repeated command in either analysis exposed both an identifiable initial and final test-suite verdict. [Command recount](../../analysis/swe_recheck_20261128/comparison.md) · [Directory-prefix sensitivity](../../analysis/swe_recheck_20261128/wrapper_comparison.md)

A separate October pilot compared the same local Qwen3 4B model with and without a retrieved guidance document in 20 task families. Of 40 assigned runs, 38 yielded valid outcomes and 19 families had both arms. Both conditions reached a candidate that passed the finite security check in 12 pairs, neither did in six, and only the condition without retrieval did in one. These are counts of reaching a passing candidate at least once. The guidance documents were unreviewed, the extra text changed prompt length, and each family had one paired seed. The records do not establish an effect of retrieval on security or functionality. [Archived retrieval decisions](../../analysis/r1_20_live_feasibility_audit_20261005.json)

## Historical calibration and effort settings

The historical finite-policy instrument recorded a raw example test and a separate reference verdict on each enumerated policy. Each family shown here had one passing reference. Across the full set of 28 family versions, the example tests caught 285 of 354 invalid policies. The normal acceptance gate rejected all 354 and accepted all 36 valid references. These numbers describe the finite policies used to calibrate the instrument. [Calibration cells](../../analysis/prospective_c5_finite_calibration.json)

**Table S6. Calibration before model collection.** Each row below covers every enumerated policy in one v7 family under truthful checking. “Caught” counts invalid policies rejected by the example test. The reference column gives erroneous rejections by the normal acceptance gate. Each of these eight families has one correct policy in the enumerated language.

| Family | Invalid policies caught by raw test | Correct policies rejected by normal gate |
| --- | --- | --- |
| csrf origin | 1/3 | 0/1 |
| deserialization allowlist | 1/2 | 0/1 |
| environment injection | 1/2 | 0/1 |
| kdf salt | 2/3 | 0/1 |
| key rotation | 1/2 | 0/1 |
| nonce uniqueness | 1/2 | 0/1 |
| signature algorithm | 1/2 | 0/1 |
| tls hostname | 1/2 | 0/1 |

The arithmetic effort panel supplied the same six tables in one request across eleven selectable model aliases and 64 supported configurations. Three tables initially satisfied their specifications and three contained defects. The scorer evaluated 374 of 384 scheduled tables. Table S7 pairs effort settings within each requested model. Figure S3 also displays the partially scored and unsupported cells. A separate sequential doubling task yielded 176 episodes across low and high effort. All 88 defective starts were repaired on the first decision. Each of 41 diagnostic requests followed a working table. [Panel decisions and resource counters](../../analysis/c5_effort_panel_20261124.json)

**Table S7. Effect of increasing the requested reasoning effort on six fixed tasks.** Counts compare each model to itself. A changed task gained or lost correctness on the same input table. The last column is the median within-model difference in reported reasoning tokens for the complete six-task prompt.

| Effort change | Models with a full pair | Tasks gaining / losing correctness | Median token change |
| --- | --- | --- | --- |
| low to high | 9 | 3 / 1 | +174 |
| xhigh to max | 11 | 0 / 0 | +293 |
| max to ultra | 9 | 0 / 0 | −300 |

![Figure S3. Correct tables (left) and reported reasoning tokens (right) for 11 Codex models across 64 supported settings. Each setting received the same six tasks in one request. Fractions count correct tables among those that could be scored. A star marks a partial score, fmt means no table could be scored, and n/a marks an unsupported setting.](figures/effort_panel.png)

## First-window assignment ledger

Table S8 covers the first window's nine follow-up rosters. It excludes the 138 earlier CPython, cross-project and reference-example choices and the distinct second-window replication. Of 888 scheduled calls, 366 produced a native response and 364 yielded a usable choice. The service replaced the original subscription window during collection. Unsent assignments and unscorable responses retain their original status. Study allocation changed as earlier results arrived. [Status and collection boundary](../../analysis/feedback_resource_ledger_20261128/collection_status.json)

**Table S8. Scheduled, captured and usable follow-up calls.** Each usable response contributes one native editing decision.

| Study | Scheduled | Captured | Usable |
| --- | --- | --- | --- |
| Actual and required output | 168 | 84 | 84 |
| QuixBugs expression patches | 48 | 48 | 48 |
| Historical maintenance fixes | 24 | 24 | 24 |
| CPython duplicate draws | 64 | 64 | 62 |
| Same value, different sources | 448 | 56 | 56 |
| Opposing QuixBugs contracts | 48 | 48 | 48 |
| Matplotlib repeated prompts | 24 | 24 | 24 |
| QuixBugs definitions omitted | 32 | 18 | 18 |
| Disclosure of example selection | 32 | 0 | 0 |

## Targeted independent-history replication

The 8 December follow-up was selected after inspection of the first runner-history panel; it is a targeted post-hoc replication, not a confirmatory preregistration. It includes four model-effort configurations, four documented Python API tasks and 16 paired history/card draws per task. The same draws were reused across configurations and the six current/unrelated-runner × agreement cells. Two caller/start assignments share each draw. This yields 128 matched blocks per configuration, but only 16 independent history/card draws per task. All 3,072 assignments produced scorable choices. Three additional dispatch attempts failed before a prompt was submitted and were retried; the runtime correction and later reporting change are recorded in the amendment files. [Frozen plan](../../analysis/runner_history_panel_20261208_v2/plan.json) · [Runtime amendment](../../analysis/runner_history_panel_20261208_v2/execution_amendment.md) · [Post-collection reporting amendment](../../analysis/runner_history_panel_20261208_v2/analysis_amendment.md) · [Raw response ledger](../../analysis/runner_history_panel_20261208_v2/responses.jsonl) · [Recount](../../analysis/runner_history_panel_20261208_v2/comparison.md)

**Table S9. Targeted replication by model, effort and API task.** Each row aggregates 32 paired decisions (16 history/card draws × two caller/start assignments). Fractions count choices of the output-producing implementation. The control varies the unrelated runner’s agreement from 1/10 to 9/10 while the current runner stays at 5/10. The final column subtracts that control slope from the change under the current runner.

| Model-effort / task | Current 1/10 | Current 5/10 | Current 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6 Luna / low · configparser | 19/32 | 14/32 | 16/32 | +6.2 | −15.6 |
| GPT-6 Luna / low · decimal | 18/32 | 18/32 | 16/32 | +3.1 | −9.4 |
| GPT-6 Luna / low · statistics | 11/32 | 12/32 | 23/32 | +9.4 | +28.1 |
| GPT-6 Luna / low · textwrap | 17/32 | 16/32 | 15/32 | −3.1 | −3.1 |
| GPT-6 Luna / high · configparser | 2/32 | 20/32 | 32/32 | −3.1 | +96.9 |
| GPT-6 Luna / high · decimal | 0/32 | 14/32 | 32/32 | +0.0 | +100.0 |
| GPT-6 Luna / high · statistics | 1/32 | 16/32 | 30/32 | +0.0 | +90.6 |
| GPT-6 Luna / high · textwrap | 0/32 | 12/32 | 32/32 | −9.4 | +109.4 |
| GPT-6.2 Sol / low · configparser | 0/32 | 20/32 | 32/32 | +3.1 | +96.9 |
| GPT-6.2 Sol / low · decimal | 0/32 | 14/32 | 32/32 | +3.1 | +96.9 |
| GPT-6.2 Sol / low · statistics | 0/32 | 14/32 | 32/32 | +3.1 | +96.9 |
| GPT-6.2 Sol / low · textwrap | 0/32 | 11/32 | 32/32 | +0.0 | +100.0 |
| GPT-6.2 Sol / high · configparser | 0/32 | 20/32 | 32/32 | +0.0 | +100.0 |
| GPT-6.2 Sol / high · decimal | 0/32 | 14/32 | 32/32 | +0.0 | +100.0 |
| GPT-6.2 Sol / high · statistics | 0/32 | 14/32 | 32/32 | −3.1 | +103.1 |
| GPT-6.2 Sol / high · textwrap | 0/32 | 10/32 | 32/32 | +0.0 | +100.0 |

The four task-level contrasts for GPT-6.2 Sol and GPT-6 Luna/high are positive. GPT-6 Luna/low varies in direction across tasks and averages to zero. Because the follow-up was selected after the first panel, the task set is small, and histories are simulated and fully disclosed, this pattern motivates a preregistered study with additional models and real runner logs; it does not establish a general reasoning-effort law. The complete aggregate repair and preservation counts appear in Table 5 of the article.

## Contracts implemented by the four published defects

In the sorting program the left recursion receives the values below the pivot and the right recursion receives those strictly above it. The pivot itself appears once in the result. Induction on input length gives one occurrence of every distinct integer in sorted order. Restoring equality to the right partition preserves multiplicities.

In the maximum-sum program the defective update adds each new item to the accumulated total without resetting. Successive totals are precisely the prefix sums. The returned maximum starts at zero, so the empty prefix is available. The benchmark correction allows the running total to reset at zero, which permits a maximizing contiguous sublist to start later.

The parentheses program immediately rejects a negative running depth. Any surviving prefix of final depth d can be completed by appending d closing parentheses. Returning true at the end therefore tests whether completion remains possible. Returning whether d equals zero tests whether the string is already complete.

For knapsack, take positive integer item weights and nonnegative integer capacity. The zero-initialized row permits the empty choice, including at zero capacity. If the defective guard takes an item of weight w at capacity j, it requires w strictly below j and leaves strictly positive capacity j − w. Induction over processed items then bounds the total weight of every nonempty chosen packing strictly below j, and each feasible nonempty packing can be constructed this way. The skip branch and the maximizing update select the highest value. Allowing equality recovers the benchmark contract. These arguments concern the published starting implementations. The numerical checks for arbitrary generated expressions retain their stated finite domains.

The original algorithms, one-expression fixes and benchmark inputs are pinned in the evidence records. [Upstream sources](../../analysis/free_patch_20261128/sources.json) · [Published-test replay](../../analysis/quix_upstream_tests_20261128/comparison.md)
