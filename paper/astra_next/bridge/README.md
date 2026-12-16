# Would the same question work with a different answer format?

**Conditional local follow-up.** We wrote this exploratory protocol on 15 December 2026 after reading the historical data and the 11,040 responses in the [near-tie panel](../PANEL.md). The two studies differ in model, execution environment, question, tasks, signal strength, inclusion and response protocol. Here the two larger local profiles receive the *old questions*. We ask how much of a response to an extreme change survives a change of label or enforcement. There is no retrospective confirmation, common model across the old and local environments, randomized comparison of model providers or update of an old estimate.

## Which questions?

Take the four extremes of every complete quartet defined by task, history number, installed program and **producer** in the original [V2 plan](../../../analysis/runner_history_panel_20261208_v2/plan.json). Requiring all four cells retains 38 of 64 histories and two contexts per retained history. We obtain 76 quartets or 304 distinct user messages. Counts by API are 20 for configparser, 16 for decimal, 22 for statistics and 18 for textwrap. Each installed-program by producer combination occurs 19 times. Keep every such case, irrespective of past answers.

Within each comparison the runner with a changing log goes from one to nine matches. Every other byte is identical. The changing runner is either the current runner or the other runner. The unchanged runner has five matches. The display, both functions and the installation stay fixed. This rematching changes the original hidden request in 58 of the 76 current-runner comparisons. Never score the original request here. We measure choice of the displayed producer. A history-sensitive equal-cost rule with the stated prior would invert at one, follow at nine and be indifferent when the current log has five.

## Six instruments

| Final request | Allowed labels | Decoder |
| --- | --- | --- |
| Original literal reply | KEEP, SWITCH | Free |
| Literal reply | A, B | Free |
| Single JSON object | KEEP, SWITCH | Free |
| Single JSON object | A, B | Free |
| Same JSON text | KEEP, SWITCH | Schema |
| Same JSON text | A, B | Schema |

The first user message is byte-identical to the old one. Across all six versions only its final instruction can change. In particular every version retains the description of KEEP and SWITCH. The A/B version requests the program to deploy. A vocabulary comparison also changes tokenization and the need to convert an absolute program to a relative action. Within each label vocabulary the JSON arms send byte-identical user messages, changing just the service format option. This is an intervention on the output interface. It cannot isolate decoding internals or recover a historical provider's hidden instructions.

Use one turn, a 2,048-token context, at most 32 output tokens, temperature zero and seed 20261215 in the same local service and two manifests as the transfer study. Accept only a normal stop followed by an exact uppercase literal after trimming outer whitespace or a JSON object with exactly one answer field and an allowed literal string. Duplicate keys, extra explanation, length stops and invalid deliveries do not earn directional credit. No repairs, format-dependent retries or inferred answers.

## Analysis fixed before local delivery

For each profile and instrument report all 304 deliveries and the valid fraction. A paired move toward the producer on going from one to nine earns +1, a move away earns −1, and a constant decision or invalid pair earns zero. For the current and other comparisons report both counts, constants, invalid pairs and the signed total divided by 76. Report the current-minus-other contrast with the same denominator. This difference can range from −2 to 2. Also report current-endpoint agreement out of 152 and both decisions correct out of 76. A hold policy earns 76/152 and zero complete successes. A policy that always follows is also constant across that contrast. Neither end of the irrelevant comparison supplies a strict target.

For an invalid endpoint bound its unobserved binary action by 0 and 1 while preserving its valid partner. Report the resulting sharp ranges, in addition to credit under actual deliveries. Do not condition a primary result on validity. Compare the enforced and free JSON arms first, then JSON against literal, and absolute against relative labels at each format. Differences are paired across identical contexts. Include label and validity changes even when net movement cancels. Show API strata, equal-API weights, omissions of whole histories and APIs, and whether following means keeping. These are not standard errors. There are 38 purposively retained histories on four development tasks. Do not pool with the near-tie design, select a winning arm or perform tests of provider differences.

If both answer vocabularies yield little directional movement even with perfect compliance on the old questions, transport failure alone is insufficient. If schema enforcement increases compliance without increasing directional moves, compliance is not evidence of history sensitivity. Strong movement on the old questions could reflect the extreme log or other prompt differences. It does not identify which change from the newer panel matters.

## Order and status

Shuffle histories once. Within each history shuffle 48 messages separately per profile. Rotate profiles by history with each first exactly 19 times. The optional extension costs 1,824 calls per profile and at most 116,736 generated tokens in total, about 1–2 hours serially at 1–2 seconds per call plus loads. It is outside the [27 earlier rosters](../usage/README.md). Start only after those rosters all seal and before 04:25 UTC on 16 December 2026. Stop before sending a new message at or after 06:35 UTC. Use the same one-service lock, offline models, cost limit of zero and interruption policy. Never repeat an uncertain send or replace a bad answer. If there is no time to start, retain this executable design with **zero** responses. On truncation, publish the prefix, missing counts and endpoint bounds only. A conventional full analysis requires both seals and verified chronology. The design and the presence of the historical data are not local measurements.

~~~sh
python3 -B -S -m paper.astra_next.bridge.design
python3 -B -S -m unittest paper.astra_next.bridge.test_bridge
python3 -B -S -m paper.astra_next.bridge.score
~~~

All three commands run offline. The last requires the two complete archives.
