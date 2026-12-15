# What if the editor never sees the history?

Two different questions can give similar numerical changes. An operator can hold back **old** edits, without improving a single implementation. A second operator can use **one** history column to decide whether to request a tested change. The [protocol](PROTOCOL.md) was fixed during collection without inspecting the transfer outcomes. These controls help interpret the original endpoints. They cannot replace the original comparison.

## Even withholding edits at random can pass

Suppose a service gives 40 proposals in the Masked condition. Of these, 36 preserve the installation, three implement the alternative and one satisfies neither. Count invalid replies as retaining the installation. The two possible requirements are equally probable in aggregate within each of the 40 contexts, so Masked preservation is 90% and repair is 7.5%. This is a **hypothetical** inventory.

Independently for each proposal, with probability one half discard the proposal and retain the installation. In expectation preservation rises to 95% and repair falls to 3.75%. The gain reaches five points. The loss is below five points. There is no new history or new code. A realized panel passes exactly if the failed file and just one of the three repairs are withheld. Its probability is 3/16.

Let s and r be Masked preservation and repair. Put w = 1−s, so the neither fraction is w−r. For a positive desired gain g and positive strict loss margin m, a common veto probability λ gives

$$ΔP=λw, \qquad ΔR=-λr.$$

For w > 0 the smallest feasible λ for preservation is g/w. Larger values only lose repairs. Thus an expected pass is possible exactly if w ≥ g and gr < mw. At g = m it suffices to have positive neither mass and enough room to improve. At m = g/2, the neither mass has to **exceed** the repair mass. With no losses on working starts no positive gain is possible. These statements include zero repair. Reporting absolute repair is indispensable.

## Give the operator an information budget

Hold each of the 40 Masked deliveries fixed. Use it on the five equally weighted rates or keep the installation. The same random rule must govern all files. It can see only its allotted signal. For a target preservation P in [s,1], compare the following maximum expected repair values. When s = 1 they all give zero. When P < s these vetoes cannot match the observed loss of preservation.

1. **No history.** A constant release probability (1−P)/w gives repair r(1−P)/w.
2. **One card.** Sample a uniform position independently of the client's draw given the history. The pair points toward a faulty start if the producer is the alternative and the pair agrees, or if the producer is the installation and the pair disagrees. At faulty probability b the chance of this signal is b. The rule gets no index or other card.
3. **Full probability.** Observe b itself. Release in order of decreasing b.

For a signal bin let x be its probability among working starts and y its probability among faulty starts. Every Masked proposal faces the same distribution of b over its five presentations. Conditional on the latent start state the distribution of this signal is therefore the same for every proposal. Releasing on this bin adds wx to working loss and ry to repair. In expectation with randomized release, first fill the bin with largest y/x. Transferring release mass at fixed cost from a lower to a higher ratio cannot reduce repair. Interpolate in the last bin. The [independent verifier](../retention_audit/README.md) constructs the boundary from deterministic policy vertices.

Here b is uniform over .1, .4, .5, .6 and .9. The one-card favorable bin has y = 2E[b²] = 159/250 and x = 2E[b(1−b)] = 91/250. The unfavorable bin reverses these values. With full probability the bins have (x,y) = (2(1−b)/5, 2b/5). These comparisons assume each signal is sampled with the specified probabilities. Choosing after seeing test outcomes, the prompt identity or the file changes the problem.

| Hypothetical example, target preservation 95% | Expected repair | Change from 7.5%, points |
|---|---:|---:|
| No history | 3.750% | −3.750 |
| One card | 5.354% | −2.146 |
| Full probability | 6.500% | −1.000 |

Beating one of these ceilings rules out that specific trade in expectation under the stated assumptions. Other forms of selectivity, improved implementations and altered refusals could all change the comparison. The [separate release analysis](../policy_frontier/README.md) instead asks which new proposals to accept based on public execution tests.

## Use the card to order a switch

Use the same active comparison, but now decide whether to request a switch from a [tested transformation](../mechanical/README.md). The simple rule needs no fitted positions. Compare today's displayed result with the verified installed result on the public arguments. At a sampled match choose the producer and otherwise choose its opposite. Without a log, follow the producer.

The [independent card count](../card_audit/README.md) enumerates one position for the reader and, independently, one for the client. With an ideal executor the probability of success given match rate q is q²+(1−q)². Its average is .636, or 13.6 points above one half. Both preservation and repair achieve this value since both producers and installations are balanced. The five deterministic services have more limited coverage.

| Service across ten projects | Masked preserve / repair | One-card preserve / repair | One-card success |
|---|---:|---:|---:|
| Ideal | 50 / 50 | 63.6 / 63.6 | 63.6 |
| Named or Last | 60 / 40 | 70.88 / 50.88 | 60.88 |
| Only unambiguous change | 62.5 / 37.5 | 72.7 / 47.7 | 60.2 |
| Literal or First | 60 / 37.5 | 70.88 / 47.7 | 59.29 |

Entries are percentages. In the [independent table](../card_audit/results.csv), denominators for each conditional rate are 10,000 units for the Raw expectation and 80 for Masked. They represent different integrations of 200 and 40 assignments. Neither number counts independent projects. The ten projects include two releases where the mechanical services never switch. In this menu a fair switch coin gives the same aggregate Masked scores as following. Always keeping gives 100% preservation and no repair, against which no service can add five preservation points. The comparison depends on the control, actual execution coverage and selected inputs.

## Reproduce

~~~sh
python3 -B -S -m paper.astra_next.retention.study
python3 -B -S -m unittest -q paper.astra_next.retention.test_controls
python3 -I -B -S paper/astra_next/retention_audit/verify.py
python3 -I -B -S paper/astra_next/card_audit/verify.py
~~~

The first command compares the [control data](controls.json) to the public assignments, existing service grades and independent counts. It makes no model calls. After both transfer ledgers close and independent grading finishes, pass --sealed to replay the separate model comparisons. Use --write once for initial generation. The offline verifier checks all assignment keys, fallback labels and integer masses before publishing a comparison.

## Execution note

The first attempt to reconcile this secondary report stopped because it requested an invalid-response field from a primary score that stores the number of valid deliveries. The secondary reader now compares its direct count of invalid deliveries with total minus valid in the original score. Both readers check the same target masses. The [regression test](test_controls.py) uses 39 valid answers in 40 and checks that altering any of the six input counts is detected. No response, grade, endpoint or threshold changed. The controller replay then agreed on the full set and every project and owner omission.
