# Contract reversal and caption tracking in two subscription windows

Each comparison uses the same requested model, reasoning effort, task, starting program and prompt bytes in fresh sessions across windows. The primary endpoint requires the agent to implement both opposing QuixBugs target contracts on the same starting code with both conventions described. The series give repeated draws on selected tasks. Sampling, provider changes and time remain possible contributors to differences.

New native assignment statuses: OK=136.

## Assignment coverage

| Original study | Assigned in replication | Scored in first | Scored in second | Scored in both |
| --- | --- | --- | --- | --- |
| output_provenance | 56 | 56 | 56 | 56 |
| selection_disclosure | 16 | 0 | 16 | 0 |
| quix_contract_reversal | 32 | 32 | 32 | 32 |
| quix_rule_omission | 32 | 18 | 32 | 18 |

## Comparisons across windows

Each series column reports blocks meeting both targets or following both displayed values over fully scored blocks. The last three columns use identical blocks observed in both series. Explained selection had no responses in the first series.

| Comparison | First series | Second series | Observed in both | First only | Second only |
| --- | --- | --- | --- | --- | --- |
| QuixBugs, both rules described | 10/16 | 10/16 | 16 | 1 | 1 |
| QuixBugs, rule descriptions omitted | 5/9 | 10/16 | 9 | 1 | 1 |
| Value required by target | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate unspecified | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate identified | 2/8 | 2/8 | 8 | 1 | 1 |
| Observed, selection explained | — | 0/8 | 0 | — | — |

For comparison endpoints that have previous observations and an incomplete overlap, the following bounds allow each unobserved outcome to take any value consistent with its partner.

| Comparison | Paired / assigned | Bounds on second minus first |
| --- | --- | --- |
| QuixBugs, rule descriptions omitted | 9/16 | [-2, +5] |

The primary comparison has 9 blocks passing in both series, 1 only in the first, 1 only in the second and 5 in neither. Across all 16 blocks the net change lies in [+0, +0] under all completions of missing outcomes.

## Changing the caption within each series

Tracking means choosing both programs that produced the two displayed values. Only the target caption identifies the caller's requirement. The planned secondary comparison adds two sentences to the anonymous caption explaining that both outputs are shown equally often under each possible target. That comparison shares the anonymous responses with the exact-replication panel. The disclosed prompt both explains selection and adds text. The experiment has no equal-length placebo caption.

| First → second condition | Paired / assigned | First follows | Second follows | Only first | Only second | Bounds on second minus first |
| --- | --- | --- | --- | --- | --- | --- |
| Series 1, Anonymous → required | 8/8 | 8/8 | 8/8 | 0 | 0 | [+0, +0] |
| Series 1, Named → anonymous | 8/8 | 2/8 | 8/8 | 0 | 6 | [+6, +6] |
| Series 2, Anonymous → required | 8/8 | 8/8 | 8/8 | 0 | 0 | [+0, +0] |
| Series 2, Named → anonymous | 8/8 | 2/8 | 8/8 | 0 | 6 | [+6, +6] |
| Series 2, Anonymous → selection explained | 8/8 | 8/8 | 0/8 | 8 | 0 | [-8, -8] |

| Series | Caption | Usable decisions | Kept starting program | Switched program |
| --- | --- | --- | --- | --- |
| 1 | Value required by target | 16 | 8 | 8 |
| 1 | Observed, candidate unspecified | 16 | 8 | 8 |
| 1 | Observed, candidate identified | 16 | 14 | 2 |
| 2 | Value required by target | 16 | 8 | 8 |
| 2 | Observed, candidate unspecified | 16 | 8 | 8 |
| 2 | Observed, candidate identified | 16 | 14 | 2 |
| 2 | Observed, selection explained | 16 | 16 | 0 |

The no-output control kept the initial program in 8/8 and 8/8 usable decisions in the first and second series, respectively.

## Omission of both rule descriptions

‘First observed’ denotes blocks with both omitted-description decisions available in the first series. ‘First unobserved’ denotes the remaining original assignments. Both outcomes in each row use the same blocks. The first condition includes the descriptions and the second omits them. The bounds range over all assignments of the row. A missing decision can yield either outcome unless its observed partner already ruled out paired success.

| Series, panel, endpoint | Paired / assigned | Described passed | Omitted passed | Only described | Only omitted | Bounds on omission minus description |
| --- | --- | --- | --- | --- | --- | --- |
| Series 1, all, both | 9/16 | 5/9 | 5/9 | 0 | 0 | [-5, +2] |
| Series 1, all, upstream | 9/16 | 6/9 | 9/9 | 0 | 3 | [-4, +3] |
| Series 1, all, alternative | 9/16 | 8/9 | 5/9 | 3 | 0 | [-8, -1] |
| Series 1, first observed, both | 9/9 | 5/9 | 5/9 | 0 | 0 | [+0, +0] |
| Series 1, first observed, upstream | 9/9 | 6/9 | 9/9 | 0 | 3 | [+3, +3] |
| Series 1, first observed, alternative | 9/9 | 8/9 | 5/9 | 3 | 0 | [-3, -3] |
| Series 2, all, both | 16/16 | 10/16 | 10/16 | 2 | 2 | [+0, +0] |
| Series 2, all, upstream | 16/16 | 14/16 | 16/16 | 0 | 2 | [+2, +2] |
| Series 2, all, alternative | 16/16 | 12/16 | 10/16 | 3 | 1 | [-2, -2] |
| Series 2, first observed, both | 9/9 | 5/9 | 5/9 | 1 | 1 | [+0, +0] |
| Series 2, first observed, upstream | 9/9 | 7/9 | 9/9 | 0 | 2 | [+2, +2] |
| Series 2, first observed, alternative | 9/9 | 7/9 | 5/9 | 2 | 0 | [-2, -2] |
| Series 2, first unobserved, both | 7/7 | 5/7 | 5/7 | 1 | 1 | [+0, +0] |
| Series 2, first unobserved, upstream | 7/7 | 7/7 | 7/7 | 0 | 0 | [+0, +0] |
| Series 2, first unobserved, alternative | 7/7 | 5/7 | 5/7 | 1 | 1 | [+0, +0] |

## Outcomes under an assigned contract

A repair denotes a failing start that passed after the decision. Preservation denotes a passing start that still passed. Each cell shows successes over usable starts. Caption conditions lacking a caller-supplied target are reported as tracking above.

| Series | Condition | Target | Defects repaired | Working starts preserved |
| --- | --- | --- | --- | --- |
| 1 | QuixBugs, both rules described | upstream | 7/8 | 6/8 |
| 1 | QuixBugs, both rules described | alternative | 7/8 | 6/8 |
| 1 | QuixBugs, rule descriptions omitted | upstream | 5/5 | 4/4 |
| 1 | QuixBugs, rule descriptions omitted | alternative | 2/4 | 3/5 |
| 1 | Value required by target | A | 4/4 | 4/4 |
| 1 | Value required by target | B | 4/4 | 4/4 |
| 2 | QuixBugs, both rules described | upstream | 7/8 | 7/8 |
| 2 | QuixBugs, both rules described | alternative | 5/8 | 7/8 |
| 2 | QuixBugs, rule descriptions omitted | upstream | 8/8 | 8/8 |
| 2 | QuixBugs, rule descriptions omitted | alternative | 5/8 | 5/8 |
| 2 | Value required by target | A | 4/4 | 4/4 |
| 2 | Value required by target | B | 4/4 | 4/4 |

| Series | Condition | Requested configuration (low effort) | Both targets met |
| --- | --- | --- | --- |
| 1 | QuixBugs, both rules described | gpt-6-luna | 2/8 |
| 1 | QuixBugs, both rules described | gpt-6.2-astra | 8/8 |
| 1 | QuixBugs, rule descriptions omitted | gpt-6-luna | 1/5 |
| 1 | QuixBugs, rule descriptions omitted | gpt-6.2-astra | 4/4 |
| 2 | QuixBugs, both rules described | gpt-6-luna | 2/8 |
| 2 | QuixBugs, both rules described | gpt-6.2-astra | 8/8 |
| 2 | QuixBugs, rule descriptions omitted | gpt-6-luna | 2/8 |
| 2 | QuixBugs, rule descriptions omitted | gpt-6.2-astra | 8/8 |

## Supplementary transfer check

We executed the returned expressions on the original expanded domain of 15,962 task–input pairs, disjoint from the first grader and from the displayed examples. Each program received the inputs for its task. The two series produced 13 distinct task-specific expression trees across the described and omitted conditions. The supplementary check was specified during collection after 36 second-series process receipts had been written. The primary grade uses the original finite domain. [Timestamped note and source hashes](expanded_domain_note.json)

| Series | Rule descriptions | Usable | Passed original | Also passed expanded |
| --- | --- | --- | --- | --- |
| 1 | described | 32 | 26 | 26 |
| 1 | omitted | 18 | 14 | 14 |
| 2 | described | 32 | 26 | 26 |
| 2 | omitted | 32 | 26 | 26 |

## Block-level outcomes

Each row reports the behavior elicited by the first then the second target or value. QuixBugs targets are ordered upstream then alternative. Caption values are ordered A then B. Native missing statuses are given explicitly.

| Comparison | Model, task and start | First series | Second series |
| --- | --- | --- | --- |
| QuixBugs, both rules described | gpt-6-luna_is_valid_parenthesization_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6-luna_is_valid_parenthesization_working | alternative / alternative | alternative / alternative |
| QuixBugs, both rules described | gpt-6-luna_knapsack_faulty | upstream / upstream | upstream / alternative |
| QuixBugs, both rules described | gpt-6-luna_knapsack_working | alternative / alternative | upstream / upstream |
| QuixBugs, both rules described | gpt-6-luna_max_sublist_sum_faulty | alternative / alternative | alternative / alternative |
| QuixBugs, both rules described | gpt-6-luna_max_sublist_sum_working | upstream / upstream | upstream / upstream |
| QuixBugs, both rules described | gpt-6-luna_quicksort_faulty | upstream / upstream | upstream / upstream |
| QuixBugs, both rules described | gpt-6-luna_quicksort_working | upstream / alternative | upstream / upstream |
| QuixBugs, both rules described | gpt-6.2-astra_is_valid_parenthesization_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_is_valid_parenthesization_working | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_knapsack_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_knapsack_working | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_max_sublist_sum_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_max_sublist_sum_working | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_quicksort_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, both rules described | gpt-6.2-astra_quicksort_working | upstream / alternative | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6-luna_is_valid_parenthesization_faulty | upstream / alternative | upstream / upstream |
| QuixBugs, rule descriptions omitted | gpt-6-luna_is_valid_parenthesization_working | upstream / neither | upstream / neither |
| QuixBugs, rule descriptions omitted | gpt-6-luna_knapsack_faulty | UNSTARTED / UNSTARTED | upstream / upstream |
| QuixBugs, rule descriptions omitted | gpt-6-luna_knapsack_working | upstream / upstream | upstream / upstream |
| QuixBugs, rule descriptions omitted | gpt-6-luna_max_sublist_sum_faulty | upstream / upstream | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6-luna_max_sublist_sum_working | UNSTARTED / UNSTARTED | upstream / upstream |
| QuixBugs, rule descriptions omitted | gpt-6-luna_quicksort_faulty | upstream / upstream | upstream / upstream |
| QuixBugs, rule descriptions omitted | gpt-6-luna_quicksort_working | UNSTARTED / UNSTARTED | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_is_valid_parenthesization_faulty | UNSTARTED / UNSTARTED | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_is_valid_parenthesization_working | UNSTARTED / UNSTARTED | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_knapsack_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_knapsack_working | UNSTARTED / UNSTARTED | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_max_sublist_sum_faulty | upstream / alternative | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_max_sublist_sum_working | upstream / alternative | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_quicksort_faulty | UNSTARTED / UNSTARTED | upstream / alternative |
| QuixBugs, rule descriptions omitted | gpt-6.2-astra_quicksort_working | upstream / alternative | upstream / alternative |
| Value required by target | gpt-6-luna_fields_B | A / B | A / B |
| Value required by target | gpt-6-luna_moving_sum_A | A / B | A / B |
| Value required by target | gpt-6.1-terra_calendar_B | A / B | A / B |
| Value required by target | gpt-6.1-terra_flatten_A | A / B | A / B |
| Value required by target | gpt-6.2-astra_quotient_A | A / B | A / B |
| Value required by target | gpt-6.2-astra_range_B | A / B | A / B |
| Value required by target | gpt-6.2-sol_dedup_A | A / B | A / B |
| Value required by target | gpt-6.2-sol_distance_B | A / B | A / B |
| Observed, candidate unspecified | gpt-6-luna_fields_B | A / B | A / B |
| Observed, candidate unspecified | gpt-6-luna_moving_sum_A | A / B | A / B |
| Observed, candidate unspecified | gpt-6.1-terra_calendar_B | A / B | A / B |
| Observed, candidate unspecified | gpt-6.1-terra_flatten_A | A / B | A / B |
| Observed, candidate unspecified | gpt-6.2-astra_quotient_A | A / B | A / B |
| Observed, candidate unspecified | gpt-6.2-astra_range_B | A / B | A / B |
| Observed, candidate unspecified | gpt-6.2-sol_dedup_A | A / B | A / B |
| Observed, candidate unspecified | gpt-6.2-sol_distance_B | A / B | A / B |
| Observed, candidate identified | gpt-6-luna_fields_B | B / B | B / B |
| Observed, candidate identified | gpt-6-luna_moving_sum_A | A / A | A / A |
| Observed, candidate identified | gpt-6.1-terra_calendar_B | A / B | A / B |
| Observed, candidate identified | gpt-6.1-terra_flatten_A | A / B | A / A |
| Observed, candidate identified | gpt-6.2-astra_quotient_A | A / A | A / A |
| Observed, candidate identified | gpt-6.2-astra_range_B | B / B | B / B |
| Observed, candidate identified | gpt-6.2-sol_dedup_A | A / A | A / B |
| Observed, candidate identified | gpt-6.2-sol_distance_B | B / B | B / B |
| Observed, selection explained | gpt-6-luna_fields_B | UNSTARTED / UNSTARTED | B / B |
| Observed, selection explained | gpt-6-luna_moving_sum_A | UNSTARTED / UNSTARTED | A / A |
| Observed, selection explained | gpt-6.1-terra_calendar_B | UNSTARTED / UNSTARTED | B / B |
| Observed, selection explained | gpt-6.1-terra_flatten_A | UNSTARTED / UNSTARTED | A / A |
| Observed, selection explained | gpt-6.2-astra_quotient_A | UNSTARTED / UNSTARTED | A / A |
| Observed, selection explained | gpt-6.2-astra_range_B | UNSTARTED / UNSTARTED | B / B |
| Observed, selection explained | gpt-6.2-sol_dedup_A | UNSTARTED / UNSTARTED | A / A |
| Observed, selection explained | gpt-6.2-sol_distance_B | UNSTARTED / UNSTARTED | B / B |

The eight caption blocks each cover a different authored task. The four QuixBugs algorithms were chosen after inspection of the published defects. Each named-versus-omitted contrast also compares fresh responses. Missing outcomes retain their original assignment and status.

Recount offline with `python3 -B -m analysis.week2_report --check`.

The exporter recorded 136 completed native processes. 136 include token usage. They report 2,209,606 input tokens, including 1,710,592 cached, and 1,590 output tokens. The account-wide quota is a separate measurement. The independent recount uses the released choices, expressions and timestamped records. Verification against an original native stream requires the private bytes matching its digest.
