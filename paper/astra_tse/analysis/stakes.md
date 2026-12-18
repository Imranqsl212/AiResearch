# What a pair of replies can be worth

This retrospective calculation changes the decision problem *after* collection. It holds the recorded strings fixed. The prompts told each model to use equal priors. None of these release replies could ask a question. The analyses below make no prediction about what a model would emit after seeing new probabilities, fees or answer options.

## Conditional law

Consider a fixed context, including the installed signature, menu and displayed value. Write K for a request to keep and S for a request to switch. Let X denote the request favored by the visible deck under the original equal prior. For a display equal to the installation, X is K with the high deck and S with the low deck. When the display differs, reverse this interpretation. We index the two rows by X even when another prior or loss later changes the best decision.

Give K probability π, holding the two conditional signal distributions fixed. Let q be the chance that X names the request. The joint masses for one pair are

| Signal | K requested | S requested |
| --- | ---: | ---: |
| X = K | πq | (1 − π)(1 − q) |
| X = S | π(1 − q) | (1 − π)q |

For the archived pairs q = 0.9. With the two deck regimes initially equally likely, the probability of the fixed display given either request is one half. Conditioning on this display cancels the factor one half from the deck mixture. This explains why each column above preserves its prior mass. It would generally be incorrect to keep the rows equally weighted when changing π. The new row probabilities are their sums. For π = 0.8 they are 0.74 and 0.26. The chance of a keep request in each row becomes 36/37 and 4/13 respectively.

For row masses a, b, the posterior keep probability is a/(a + b) when the row has positive mass. An impossible row has no posterior and contributes zero to expected loss. With cost m for retaining a binding against a request to switch, and cost h for switching against a request to keep, the unconditional risk contribution is b m for KEEP and a h for SWITCH. An ideal question at fee c contributes (a + b)c. Minimize these contributions within each available observation and sum across observations. Keep all ties.

Under equal unit error costs, with no question, the two optimal actions differ for 0.1 < π < 0.9. At either boundary one row has a tie. Outside this range one constant action is optimal. At π = 0.5, making an unwanted switch cost 12 and a missed switch cost one also makes KEEP optimal on both rows. With π = 0.8, equal error costs and a perfect question costing 0.15, keep when X = K and ask when X = S. This is an illustration of a decision rule. The release study has no measured clarification success.

A check outside the collected design uses q = 0.6 and π = 0.2. On seeing X = K, the posterior keep probability is 3/11. Even a correct majority rule would choose a less likely request. Tripling the cost of an unwanted switch then makes KEEP the cheaper action. Mirroring the labels, prior and losses reverses the physical choice. This calculation assumes the prior already incorporates any information the installation supplies.

## Optimal use of a stored reply

The comparison of observations by attainable risk follows [Blackwell](https://doi.org/10.1525/9780520411586-009). The optimization over actions for each possible message follows [Alvim et al.](https://doi.org/10.1109/CSF.2012.26). The following identity uses this study's two-state construction.

Let g identify the context, which a downstream component can see. The component also receives one of the two recorded reply strings. It lacks the deck and other inputs that vary within g. Give it a lookup for every g, fitted on those very strings. Let R0 be the minimum loss without seeing a signal and Rd the minimum loss with the signal. The same finite menu and loss table, prior and signal law define the risk at every g.

* If the strings differ, seeing the reply identifies the row. The minimum attainable risk is Rd.
* If the strings coincide, a map from strings to actions must use the same decision on both rows. The minimum is R0. Randomization cannot lower it because a mixture averages action losses.

For N equally weighted pairs with C identical strings, the minimum mean loss Rr using the reply is [C R0 + (N − C) Rd]/N. Thus R0 − Rr = (1 − C/N)(R0 − Rd). The ratio is defined only when R0 > Rd. The multiplier applies to the **reduction in loss**. Model accuracy and Shannon information are different quantities.

At equal priors with a perfect question costing 0.2, R0 is 0.2, Rd is 0.1 and Rr is 227/1200 for the Qwen3 letter records. A question costing 0.05 is optimal even with the full deck, giving no gain to recover. These values are for a fitted lookup. They include no query time or implementation cost and no mistaken reply by the client.

## What if some edits matter more?

Let Dg equal one for distinct replies and zero otherwise. Let wg be the weight of the context and Δg its reduction in risk from the full signal. For positive total value the recoverable fraction is

    sum(wg Dg Δg) / sum(wg Δg).

Concentrating all the value on contexts with a repeat makes this zero. Concentrating it on a pair with distinct strings makes it one. A constant fraction therefore needs restrictions on weights and stakes.

As a bounded illustration, keep Δg common and positive and allow the two labelings of a site to have one shared site weight between 1 and b. Let di be the number of distinct pairs for site i. The ratio is the weighted mean of di/2. Varying any one weight with the others fixed makes the mean monotone or constant. Hence an extremum occurs at an endpoint for every weight. For a fixed number of high weights, assigning them to the smallest di minimizes the ratio by the exchange argument. Assigning them to the largest maximizes it. The [analysis](stakes.py) checks each possible count. A [separate program](../checks/stakes.py) visits every possible combination of high-weight counts among sites with zero, one or two distinct pairs.

## Reweighting what the model actually said

Expected agreement with the true request need not reach the optimum. Let k and s be the differences between recorded visible and masked agreement conditional on a keep and a switch request. Reweighting these same replies gives π k + (1 − π) s. For Qwen3 letters the conditional differences are −19/1200 and 11/1200, so the gap is (11 − 30π)/1200. It changes sign at π = 11/30. The optimum without a signal is free to use the new prior. The actual masked replies are fixed and can have a different score.

The [machine results](../results/stakes.json) give exact fractions for the four complete primary series. The [independent check](../checks/stakes.py) enumerates each latent goal and card position, then all constant actions and all maps from the two signals or recorded strings to the available actions. The [unit tests](../checks/test_stakes.py) include ties, impossible observations, uninformative and inverted signals, zero fees, unequal penalties, symmetry and a direct enumeration of site weights.
