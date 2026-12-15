# How much does it help to ask the right client?

This post hoc comparison was devised after seeing the [clarification data](../clarify/README.md). It is a diagnostic on those same decisions and twenty fixed change tickets per model. All outcomes are integrated under the stated request law. It changes neither the primary action score nor the planned [controller comparisons](../query_value/README.md). See also [prior work on action probabilities and coding questions](../related/asking.md#does-paying-for-information-help-at-the-same-order-rate).

## Two ways to control the budget

The planned matched-budget analysis asks how well the selector spent its **question budget**. It buys the same number of questions at random using optimal direct decisions elsewhere. The analysis here asks how much the information helped while holding **expected change orders** fixed. It retains each direct decision verbatim. It replaces every LOG with a free keep and every ASK with an independent decision to order the same change. Neither uses the hidden goal. We call this the matched policy. It incurs no question fees.

Take a situation with posterior probability b that its installation is faulty. The chance of a timely reply is a, independent of the requirement. A timely answer identifies the right behavior. On timeout, keep. Ordering the current mode also keeps. When the selector chooses ASK, the system therefore sends the implementer a change with probability ab. For the matched comparison, flip a coin with probability ab of sending the change. Equivalently, draw an independent client from the same posterior and use that client's answer on time. This matches each situation's marginal probability of a change, including every reused ticket's expected demand. The realized number of orders may differ.

Let p be a switch's chance of repair on a faulty start, d its chance of damage on a working start. These conditional rates apply to the same ticket regardless of how it was requested. The loss for a missed repair or a regression is one and the fee c is paid whenever asking. In the manuscript's notation p equals the chance of reaching the alternative, and d equals one minus the chance of retaining the original behavior. The comparison per ASK is exact.

| Contribution | Paid ASK | Independent action | Gain from paying |
| --- | ---: | ---: | ---: |
| Repairs | abp | ab²p | ab(1−b)p |
| Preservations | 1−b | (1−b)(1−abd) | ab(1−b)d |
| Fees | c | 0 | −c |
| Orders | ab | ab | 0 |

The net value is **ab(1−b)(p+d) − c**. The preservation term measures the value of avoiding a bad switch when the installation works. A ticket that fails both contracts has p=0 and d=1. A precise answer still prevents damage even though the ticket cannot repair anything. The net gain can be negative despite a positive gross gain. For LOG the net is just −c. Neither comparison prices a second kind of work. Any common linear cost per change cancels. With costs M and G for a missed defect and a regression the gross benefit becomes ab(1−b)(Mp+Gd).

The formula needs an identical downstream implementation process, truthful answers and the specified fallback. The ab coin uses the analyst's law even in Open, where the prompt contains raw history. It is an accounting benchmark. A user free to choose the better immediate action or to proceed after a timeout faces a different comparison. An uninformative coin need not minimize any cost. No randomized change should be deployed on this evidence alone.

## What changes at the Standard price

Each row averages **all 200** decisions. Quantities below are expected points per decision. Effects are paid minus matched in successful behavior, then the question fee is subtracted. The final column is positive when paying is better. Granite's 175 charged questions include three repetitions of the log. Those add 0.300 points of fees with no gross gain.

| Model and implementation | Preservation | Repair | Fees | Net value |
| --- | ---: | ---: | ---: | ---: |
| Qwen3, perfect | 11.188 | 11.188 | 15.400 | +6.976 |
| Qwen3, delivered | 2.816 | 0.728 | 15.400 | −11.856 |
| Granite, perfect | 12.632 | 12.632 | 17.500 | +7.764 |
| Granite, delivered | 2.876 | 0.000 | 17.500 | −14.624 |

The expected number of change orders per 200 stays at 73.68 for Qwen3 and 69.76 for Granite. Within each of the ten projects the Standard net value changes from positive to negative in both profiles. Each project contributes 20 situations. Equal weights for nine repository owners and each leave-one-owner-out comparison preserve the direction. This is a finite sensitivity calculation. Neither the 200 decisions nor the differently weighted summaries are independent samples of software projects.

## Two ways to decline a question

1. Given only the fee and availability, decline every LOG and retain the installation. For an ASK, replacing it by a direct switch with probability x guarantees a saving of at least c − max(x,a−x). On a good start the maximum loss of success is x. On a bad start it is at most a−x for x≤a. A perfect switch and a known good or bad start attain the respective worst cases. The optimal uniform replacement sets x=a/2. Use it only when c>a/2. At a=.8 and c=.45 it saves at least five points per such question in expectation. An alternative deterministic rule cancels only LOG and unavailable ASK. It preserves every delivered outcome on this roster. The broader lottery can lose individual repairs and cause regressions. See the [independent guarantee and constraints](../fee_audit/README.md).
2. Given the correct b, the gross benefit at matched demand is at most 2ab(1−b). The selective policy waives LOG, and waives ASK only if c exceeds that bound. For each waiver the matched coin guarantees lower expected cost even with perfect execution. It does not guarantee the same success rate. Both policies keep the selected action at the threshold.

## How sensitive is the sign to the ticket pool?

In a second post hoc calculation, keep the selector, fee and histories fixed. For a subset of change tickets replace the delivered behavior by a perfect switch for every use in both arms. For a ticket, sum ab(1−b)(2−p−d) over its Standard ASK rows. This nonnegative increment is the most by which fixing that ticket can raise the net information value. There is no credit for unasked situations. An unneeded or already perfect ticket may have zero weight. An upgrade can also harm a system that orders the wrong change. The calculation measures sensitivity of a contrast. End-to-end performance may deteriorate.

[An exact count](threshold.json) uses the coefficients of a product of factors (1 + y z^weight) to count subsets by size and summed increment. A separate [enumeration](check_subsets.py) constructs request pairs and traverses every subset by changing one membership bit at a time.

| Model | First size with a positive net | Positive subsets at that size | First size with every subset positive |
| --- | ---: | ---: | ---: |
| Qwen3 | 9 / 20 | 280 / 167,960 | 16 / 20 |
| Granite | 11 / 20 | 1,794 / 167,960 | 15 / 20 |

If every ticket independently receives a perfect substitute with common probability s, linearity gives an indifference probability of 741/1177 for Qwen3 and 3656/5597 for Granite. Neither threshold estimates what a new model would achieve. The subset calculation makes no random-subset assumption.

## Audit

[Results](results.json) use 1,000 units of mass per decision. Divide total loss units by ten to get total points, then by the decision count for a mean. `saved` and `points_saved` favor the alternative when positive. Their signs are opposite to the net value of paying reported above. The two complete [offer-only](../fee_audit/results.json) and [independent-client](../shadow_audit/results.json) enumerations use different units. [Reconciliation](reconcile.py) converts them before comparing 660 fields. The checks take these orders and their [audited test outcomes](../ticket_audit/README.md) as fixed.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.fee_value.test_gate paper.astra_next.fee_audit.test_verify
python3 -B -S -m paper.astra_next.fee_value.study
python3 -I -B -S paper/astra_next/fee_audit/verify.py
python3 -I -B -S paper/astra_next/shadow_audit/verify.py --sealed | cmp - paper/astra_next/shadow_audit/results.json
python3 -B -S -m paper.astra_next.fee_value.reconcile
python3 -B -S -m paper.astra_next.fee_value.threshold
python3 -I -B -S paper/astra_next/fee_value/check_subsets.py
~~~
