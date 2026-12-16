# What does a log leave unobserved?

**A fair mix of outputs can conceal a completely uninformative selection rule.** All 960 code-and-log decisions per profile in the [panel](../PANEL.md) admit that explanation if a card can always run A or always run B. In 912 of the 960 the preference can even reverse by the original margin.

This is a stress test of applying the experiment to an unknown system. The actual prompts specify that each card follows either request or flips either request. Those words rule out constant cards. The benchmark scores stand. We do not infer that real systems contain constant cards or that any participant considered such a possibility.

[Exact counts](summary.json) · [Shared decisions](design.json) · [Independent column check](../card_check/README.md) · [Independent policy check](../coupled_check/README.md)

## Two systems, one log

Consider the first history of the [sorting example](../article/figures/decision.png). A list preserves duplicate eights and an index removes them. Suppose one distinguishable card was used in each column, and today's fresh draw from the full deck is uniform. Both requests have probability one half. Today B ran. The installed program is A. Either wrong decision costs the same.

~~~text
Observed requests     A B A A B A B B A B
Observed executions   A A A B A B A B B B

Unobserved requests   B A B B A B A A B A
Stated rule           B B B A B A B A A A
Another possible rule B A B B A B A A A B
~~~

The last two rows specify what each card would do on its other input. The first gives four matches for either request across ten cards. The second gives six. Both yield equal frequencies of A and B in the population of fresh runs. The first makes keeping A preferable. The second favors B. Only the first is permitted in the study.

A third rule works on **every balanced request log** here. Pair the first request for A with the first request for B, the second with the second, and so on. Give each card the opposite of its partner's observed execution on its unobserved input. The two executions for request A in each pair now differ, as do those for B. Either request therefore produces A exactly half the time. Even the combination of the original log with the exact marginal output distribution leaves this explanation open.


## Why the bounds are sharp

Let x and y be the observed match counts on requests A and B, and u and v the respective mismatches. There are n deterministic cards. Let k and l count correct executions if we replay all n cards on requests A and B respectively. Every integer pair in the rectangle

    x ≤ k ≤ n − u         y ≤ l ≤ n − v

is attainable. The first missing set concerns cards originally shown request B and the other set concerns the remaining cards. Their hidden entries are disjoint, so fill the required number of matches independently. With equal prior odds the chance of seeing producer A is (n+k−l)/(2n). Exact marginal fairness therefore requires k=l. On this diagonal the posterior chance of wanting the producer, whichever was observed, takes every value t/n for

    max(x,y) ≤ t ≤ n − max(u,v).

Under the stipulated follow-or-flip rule both k and l must equal m=x+y. The assumed equality of long-run display frequencies is additional information for the relaxed model. It does not follow from equal counts on two printed lines.

| Rows per profile | Nominal matches | Fair agreement in tenths | Strict reversal | Probes to certify strict choice |
|---|---|---|---|---|
| 480 panel | 4 | 2–7, 3–6 or 4–5 | 456/480 | 1–3 |
| 480 panel | 6 | 3–8, 4–7 or 5–6 | 456/480 | 1–3 |
| 40 Python | 1 | 1–5 | 0/40 | 1 |
| 40 Python | 4 | 2–7 | 40/40 | 3 |
| 40 Python | 5 | 3–7 | Nominal tie | — |
| 40 Python | 6 | 3–8 | 40/40 | 3 |
| 40 Python | 9 | 5–9 | 0/40 | 1 |

The Python rows are the raw Edit designs in the ten-project [transfer pilot](../transfer/README.md). The raw clarification designs yield the same counts. An edit still needs a working implementation. The table only certifies which behavior to prefer if execution succeeds. Counts weight assignments, including repeated log strings. We do not pool profiles.


## Check a decision without estimating the whole deck

A probe runs **the same identifiable card** on the request it did not see before. Assume every probe in a proposed certificate agrees with the stated rule. A verified match raises a lower bound by one on the opposite request. A verified mismatch lowers an upper bound by one. To guarantee that t lies in [L,H] containing m, write [a,b] for the current feasible interval. The minimum number is

    max(0,L−a) + max(0,b−H).

Use matches from the smaller matched group to raise the larger lower bound, breaking a tie consistently. Use mismatches from the smaller mismatched group to reduce the smaller upper bound. The stipulated deck reaches m, so enough cards exist. No probe improves both bounds. When any probe contradicts the rule this certificate no longer applies. Update the rectangle with the observed results. An empty diagonal rejects the fairness assumption or the setup. The implementation accepts partial probes and checks feasibility.

For a strict choice alone we can relax the marginal constraint. Allow |k−l| ≤ d, or a producer-A frequency within d/(2n) of one half. Call a match favorable if m>n/2, otherwise take mismatches as favorable. Exclude a nominal tie. Let X≥Y count favorable observations by request type and write h=X+Y. For present producers the sign of the preference is the sign of k+l−n, with its direction reversed for inversion. For example, after display A the two possible request masses are proportional to k and n−l.

Let U,V be the two lower bounds on favorable counts after any agreeing probes. Under this tolerance the smallest feasible total is max(U+V, 2U−d, 2V−d). Raise the smaller bound only as far as necessary. Each upper bound is at least h, since the original deck remains feasible. Strict preference requires a total greater than n. There are two ways to establish this.

1. Verify n+1−h favorable cards in any mixture.
2. Raise the larger bound alone using max(0, floor((n+d)/2)+1−X) probes from the smaller group. This option exists only if the number fits within Y.

Take the cheaper feasible option. Fewer probes cannot raise the sum or either bound far enough. In the panel, allowing display A a frequency anywhere between 40% and 60% already requires five checks on all 960 rows. Under exact fairness, 48 rows need one check, 448 need two and 464 need three. These are deterministic certificates under a specified model. They require access to the original card state. Repeating an uncontrolled draw cannot substitute for a probe.


## One question, four linked decisions

Use the 200 raw [question menus](../clarify/README.md) per profile. A mistake costs 100 points. A 20-point question has a timely, correct answer four times in five, otherwise the installed behavior stays. If w is the probability the installation works, the perfect-deployment losses are

| Action | Loss |
|---|---|
| Keep | 100(1−w) |
| Switch | 100w |
| Ask the client | 20 + 20(1−w) |
| Ask to repeat the log | 20 + 100(1−w) |

Ask the client strictly between 1/3 and 3/4. Switch below that range. Keep above it. None of the possible tenths ties these thresholds. A probe set for all four combinations of start and producer must certify both orientations. For example at four matches the fair range 2–7 must narrow to 4–6, requiring two confirming match probes and one confirming mismatch probe. Across 50 project-by-history blocks this takes 140 successful targeted probes. Estimating t exactly takes 220. Certifying the 200 decisions separately, foregoing reuse, takes 400. These are counts of hypothetical probes, not measured actions or a claim that extra tests are free.

### Choosing before the mechanism is known

One deck must account for all four decisions in each block. The adversary chooses a fair completion in each of 50 blocks before any private randomization. It can use the same rule in every block to make the log uninformative. At w=1/2, asking alone minimizes loss at 30. Conversely the cost of always asking averages 30 for every common completion because w and 1−w occur equally often.

| Ideal policy | Original loss N | Largest shared loss W |
|---|---:|---:|
| Ask in every case | 30 | 30 |
| Switch when the stated model gives the start probability 0.1, otherwise ask | 24.4 | 34 |
| Also keep when that probability is 0.9 | 22 | 38 |

These are the three corners of the exact lower boundary. Each deviation from asking to a direct answer costs 20 at the uninformative completion. The largest original savings are 28 for switching at 0.1 and 12 for keeping at 0.9, with 40 opportunities each. Nothing else saves points. A log query costs at least as much as keeping. Take the cheaper gains first. Both direct actions have their largest penalty relative to asking at the uninformative extreme of their respective intervals. Thus the same completion attains each bound, even for mixtures. Equivalently W ≥ 30, 7W+5N ≥ 360 and 3W+5N ≥ 224. See the [independent enumeration](../coupled_check/README.md) for all actions and probe witnesses.


Allowing a different completion on every row instead gives costs of 34.4, 36.8 and 40.8 in the worst case. These higher losses require some copies of the same situation to disagree. In that game an isolated choice whose lowest w is below 1/3 can mix SWITCH with probability 1/6 and ASK with 5/6. The result is a constant 100/3 loss. The adversary can mix the low endpoint with the uninformative value to attain mean w=1/3, proving optimality. If the lowest w is at least 1/3, choose ASK and the lower endpoint is worst. The separate game is useful for showing why the shared restriction matters.

## Prespecified sensitivity calculation for delivered answers

This local secondary analysis uses the panel after measurement and the two question rosters before collecting any clarification responses. It is conditional on both complete clarification seals and original ticket grades. The calculations above remain possible even without those responses. No confirmatory hypothesis or new inference call is involved.

For each profile keep all 200 open-menu choices fixed. Charge invalid answers as KEEP with no fee and preserve their count. Evaluate mean selection loss and then loss using the locked deployment ticket for each project and start. Agree with the original nominal losses before calculating any sensitivity interval. A rejected ticket keeps the installation. An admitted broken ticket satisfies neither behavior. In each block sum the four affine losses and maximize or minimize the sum using **one** feasible endpoint. The worst loss also gets a stricter check pooling the two repeated active logs across projects, leaving 48 distinct strings. We do not require the same policy for different requests. These calculations change the scoring law while holding responses fixed. They do not predict answers to a rewritten prompt.

For interpretation, an oracle can inspect ticket grades. Where a ticket delivers the alternative, use the boundary above. Else keep in every case. Neither an unchanged nor a broken alternative can outperform keeping for that start, even with a reply. Every start is equally represented at every count and on both producer sides. If a fraction r of the 20 change tickets succeeds, each oracle corner becomes (rN+50(1−r), rW+50(1−r)). The uninformative completion still attains the lower bound. We report the distance above the best attainable W at a nominal budget no greater than the observed N. A hidden-grade oracle is a diagnostic bound. It is unavailable to the selector.


## Offline replay

From the repository root run

~~~sh
python3 -B -S -m paper.astra_next.card_law.study
python3 -I -B -S paper/astra_next/card_check/check.py
python3 -I -B -S paper/astra_next/coupled_check/verify.py | cmp - paper/astra_next/coupled_check/results.json
python3 -B -S -m paper.astra_next.card_law.report
python3 -B -S -m unittest paper.astra_next.card_check.test_check paper.astra_next.card_law.test_law
~~~

After both original clarification receipts pass, use `python3 -B -S -m paper.astra_next.card_law.report --sealed`. Rational point values in its readout are strings. The [functions](bounds.py) and [tests](test_law.py) use zero-based column positions. The separate [witness file](../coupled_check/results.json) numbers columns from one.
