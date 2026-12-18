# What would it take to see the same direction in two families?

This is a planning exercise for a possible larger study. The [caller pilot](../future/PROTOCOL.md) has no model data. Its three informative packages cannot support a conventional two-sided sign test. Its directional conjecture requires a gain on **every** package in both families. The calculations here concern a different, weaker question about the distribution of project differences in a new population. They leave the instrument, its targets and its primary comparison unchanged.

## A hypothetical future endpoint

Choose an independent sampling frame and two model families in advance. Screen for a caller observation that identifies a setting and a decision in which different settings favor opposite files. Select sites and eligible probes by fixed rules before observing model outputs. Keep a ledger of the rejected projects. A package must not qualify by producing a favorable response. Shared repositories, maintainers or duplicated adapters can break the independence assumption. Define an independent project unit before drawing the panel.

For each model and project, subtract the fraction of four-choice blocks solved with the two-branch deployment from the fraction solved with its truth table. A block fixes caller, direction, display, labels and menu order, and crosses two deployment rules with two reporting rates. Compare matched blocks only. Missing or invalid responses fail the affected block. Use the scheduled denominators. Count one sign per project, giving each project equal weight. Report ties and the sizes of the differences as well. A positive sign means the table did better. It gives no measure of how much better or of the practical cost of the mistakes.

Suppose the signs across projects are independent and identically distributed within a family. A project ties with probability t. Conditional on a difference, the table wins with probability p. Before examining any qualification results, the number M of non-ties among N projects has the binomial law with parameters N and 1 − t. Given M, the number W of wins has the binomial law with parameters M and p.

## Decision and error control

Retain the pilot's planning threshold of 0.025 for each two-sided sign test, with a familywise bound of 0.05 for two named families. A positive result needs the upper null tail at W to be at most 1/80. Double this tail for the two-sided probability. A rejection in the opposite direction is an adverse result. It never counts toward detection in the direction of interest. Report both tails.

Let a and b be the marginal probabilities of upper-tail rejection for the two families before imposing qualification. The probability that both occur is between max(0, a + b − 1) and min(a, b). The probability that at least one test misses the effect cannot exceed the sum of the two marginal failure probabilities. The same projects can be easy for both models. We do not multiply their probabilities.

Qualification is a separate event. If the chance that **at least one** family fails a required control is at most f, subtract f from the lower bound and truncate at zero. This is another union bound. It needs no independence from the outcomes, and it is an unconditional guarantee under the assumptions. It gives no selective p-value among models that passed. Missing evidence about qualification leaves the lower bound for passing and detecting together at zero.

## Scenarios and audit

* Use conditional table win probabilities of 0.65, 0.75 and 0.85, the scenarios from the [pilot calculation](../future/design.json). Also check 0.50 for null calibration. These values are illustrative. No model responses informed the assumed effects.
* Use tie probabilities of 0, 0.25 and 0.50. Give both families the same marginal scenario in the main grid. A sensitivity check can combine different marginals on the same project count.
* Allow any control failure with probability at most 0, 0.05 or 0.10 as hypothetical inputs. The first case omits the qualification penalty. No such guarantee exists for a real model here.
* Evaluate each fixed size from 1 through 400 projects. Report the first size attaining a joint lower bound of 0.80, and the first size that stays at or above that level through 400. Exact tests have discrete cutoffs. Crossing once need not mean that every larger sample meets the bound. This is a fixed-sample comparison. Repeated testing until rejection would not have its error guarantee.
* Price the full design for a new eligible project and show an optional reduced schedule. Screening, further diagnostics, retries and transport tests are outside those counts. A different design can have a different sign distribution.

No estimate of the real tie rate, cross-family effect or eligibility yield is available. A separate development panel, an outcome loss criterion, a stopping rule, a costed plan and an independent prospective sample would be necessary before a confirmatory claim.
