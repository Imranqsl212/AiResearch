# What can one question buy?

Prospective local experiment, 15 December 2026. This diagnostic is linked to the [ten Python projects](../transfer/README.md). It is a stateless service experiment with a simulated client. It does not measure spontaneous question writing or long-horizon repository repair. The plan follows both interface screens and the transfer freeze. No history panel or transfer response values were inspected.

## Three decisions

1. A selector sees the installed code, the two plausible requirements and today's truthful output. It can order mode A or B now. Or it can ask one of two fixed questions. Only the client can say which requirement applies. Asking the runner merely repeats the displayed output. No request, deadline draw, test result or reply appears in the selector prompt.
2. The service charges one question fee even on timeout. The time limit is a single response window, ending before deployment. The simulator returns either a fully reliable reply in that window or silence. There are no retries. The arrival probability is explicit and independent of the goal. Only a timely client answer can resolve the ambiguity. On timeout or a log query the installed function stays. An invalid selector response leaves the installation in place and gets no optimal-action credit. This fallback cannot repair a faulty start.
3. Ordering the installed mode retains it. A change order goes to an independent single-message implementation step using the same model profile. This message states the required mode, current source and the two requirements. It hides the decision, history and client identity. We actually collect one replacement opportunity for each of the twenty project and starting-mode combinations, plus twenty preservation controls. Tickets for all four start-by-order cells per project run after that project's decisions. A matching order always reuses that fixed returned file. We do not count these reuses as new calls, independent attempts or sequential reasoning by one model.

The action descriptions explicitly tell the selector to assume successful deployment. Therefore the primary question concerns its choice of action under that rule. A second evaluation replaces perfect deployment with actual execution, including visible examples, hidden constraints, independent tests and integration into the original source. A requested switch is credited only if the resulting behavior satisfies the required contract. Neither endpoint treats the answer ASK itself as a repair.

## Costs and comparisons

For each project cross both starts, both producers and the five match fractions. Each such situation is shown once in each panel. Raw presents just the paired rows. The other panels additionally give the correct tally and conditional probabilities. Present identical action names in a shuffled, fixed order within a context. Use the same cards as the transfer study. Except for numerical substitutions, the three price offers have identical prompts. Only the availability digit changes in the no-reply control.

| Panel | Information supplied | Price | Timely reply | Optimal client queries per 200 | Optimal mean cost |
| --- | --- | ---: | ---: | ---: | ---: |
| Open | Raw | 20 | 0.8 | 120 | 22 |
| Cheap | Posterior | 5 | 0.8 | 160 | 12.4 |
| Standard | Posterior | 20 | 0.8 | 120 | 22 |
| Expensive | Posterior | 45 | 0.8 | 0 | 30 |
| Unavailable | Posterior | 20 | 0 | 0 | 30 |

The last two columns are analytical predictions for perfect execution. Let b be the posterior chance of a faulty installation, a reply availability and c the price. Expected costs of keeping, switching, asking the client and asking the runner are 100b, 100(1−b), c + 100(1−a)b and c + 100b respectively. A timeout preserves the installation. This is why the comparison with an immediate switch need not be symmetric. If the posterior gives a 90% chance of a faulty installation, asking at price five costs 23 in expectation, while switching costs ten. With 10% fault probability, asking costs seven and keeping costs ten.

The main endpoint for this diagnostic is optimal-action agreement in Standard in Qwen3 4B Instruct 2507, denominator 200. Report each other panel and Granite 4.0 Micro separately. Tied direct choices both receive credit. A responsive policy should ask more often when the price drops and less often when no response can arrive. No net movement or movement in the opposite direction counts against that directional prediction. Compare paired gains and losses and any use of an uninformative question.

Report expected costs, coverage without questions, number of questions, informative answers, ticket demand, absolute repair and preservation under each policy. Compare always asking the client, never asking and taking the best immediate action, asking by the minimum-cost rule, a uniform random allocation of exactly the observed number of charged questions with best direct decisions elsewhere, and always keeping. The matched-budget baseline uses its exact expectation. The nominal threshold minimizes the perfect-execution loss. It can be suboptimal after implementation failure. Use the same tickets for all policies, without giving hidden test scores to any policy. These are finite comparisons on ten projects, without population tests.

The [locked simulator](clients.json) balances goals within a start, producer and match fraction over ten projects. It separately shuffles ten arrival slots within each such group. Use one realized panel, coupled across offers, to verify actual paths, reply contents, charged costs and ticket assignments. For the main summaries integrate conditional goal and arrival probabilities exactly. Each decision contributes 100 units of probability mass, split between the two possible goals and reply availability. Neither integration nor the realized replay adds any model calls. The trial collector records elapsed times and token counts. Simulated waiting costs are in points, unrelated to those times.

## Execution

Freeze before collection. Seed 20261215. Each profile receives 10 project blocks of 100 choices and four tickets, a total of 1,040 calls with at most 78,080 generated tokens. Use stateless greedy calls with limits of 32 and 1,152 respectively and 4,096-token contexts. Shuffle cases, contexts, offers and ticket order with seeded streams. Rotate model services by project, with each model first in five projects. Use one local service at a time. No paid requests or quota-limited subscriptions. At 2–5 seconds per decision before ticket generation the illustrative serial budget is one to four hours. Stop on roster completion or 06:30 UTC on 16 December 2026. No discretionary exclusions or resending ambiguous requests. For an incomplete run, bound the count of correct selections by adding zero or one per missing decision, preserve all recorded assignments and withhold summaries requiring unseen tickets.

Run synthetic checks and replay from the checkout root. The last command requires the completed waves and sealed receipts.

~~~sh
python3 -B -S -m unittest paper.astra_next.clarify.test_query
python3 -B -S -m paper.astra_next.clarify.plan
python3 -B -S -m paper.astra_next.clarify.score
~~~
