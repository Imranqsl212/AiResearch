# How much could unobserved Rnj decisions matter?

Local retrospective sensitivity plan, 26 December 2026 UTC. Written after seeing all primary outcomes, controls, the loader deviation, the strict missing-block bounds, input-frequency diagnostics and the rate-pair decomposition. Written before calculating the new response-set extrema. It changes no data, labels, analysis rule, registration or model. It assumes no future access to a functioning runtime.

## Question

The default Rnj loader did not yield any study replies. When it is required, all Rnj losses are unknown. Retain the [registered worst-case bounds](results/bounds.csv) on that question. Separately ask how the answer could change **if** Rnj had returned a complete set of responses on exactly the same hidden and stated tasks. Treat the other two profiles and all execution results, settings and weights as fixed. No inference, imputation, learned error rates, missing-at-random assumption or equivalence between runtimes.

## Response sets and distances

Consider two nested sets. First permit either valid physical file on every Rnj trial. Then also permit a completed invalid response, scored as unit loss. Do not conflate a hypothetical invalid terminal with an unknown outcome. Count the number of hidden and stated Rnj rows whose file or validity differs from the implemented reply. A hidden row counts once across its two rates. A change in wording alone is irrelevant. The control and posterior arms never enter the contrast or the count. Do not use a control result to restrict feasible replies.

For each input law, display, observation and fixed true-request distribution in the primary comparison, calculate losses by comparing actual recorded calls with the explicit references. Account for ambiguous calibrations. Bound the possible increase and decrease in the equal-weight average by retaining the most consequential changes up to a specified count. Use exact rational values. Compare with a dynamic program optimizing directly over available response states. Check unrestricted extrema against the two-file formula and show these limits inside the registered bounds.

## Report both constraints

1. A single total number of changed Rnj responses across all projects. Report the minimum number that could bring the panel **mean** to zero or above, strictly above zero and to at least +0.05. Report the most negative and most positive attainable means with no cap. Check each first crossing and retain an attaining example as a mathematical certificate. No percentile statements under this total-count restriction.
2. A common upper limit on the **count per project**, from zero to the largest number of primary-contrast prompts in a project. This gives different fractional limits for shared calibrations. For each limit, calculate the lower and upper possible mean, and the lower and upper extremes of each bootstrap endpoint under the same 10,000 registered project draws. The project extrema hold jointly for this constraint. Check the order-statistic bounds by coordinatewise monotonicity and by recomputing the intervals of attaining vectors. Report the first per-project cap, if any, for which an assignment could make the upper endpoint nonnegative, the lower endpoint positive, and the lower endpoint at least +0.05.

Under both constraints report infeasible thresholds, include the unaltered origin and use the fixed roster order. Resolve ties by project and prompt identifiers for displays only. Retain exact weights throughout. If the baseline is incomplete, any observed primary reply is invalid, or explicit and matched files disagree, stop this diagnostic. No counterfactual assignment is a measured response, a model capability claim, a bound on likely software behavior or a new test of H1. Even a feasible assignment cannot give the missing registered comparison a confirmatory outcome.
