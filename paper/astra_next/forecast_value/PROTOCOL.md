# What a better forecast buys at a chosen repair cost

15 December 2026. Secondary analysis specified during the Python edit collection. Neither transfer responses nor forecast outcomes were inspected. It does not change any forecast, menu, or edit assignment. This analysis translates stated probabilities into a controller's actions. It cannot establish how the model chose an answer.

## Data and comparison

Use the [probability forecasts](../forecast/README.md) for each profile separately. Match Raw and Count on the ten U projects, both installations, both producers and all five rates. This gives 200 pairs per profile. Pair each response with the corresponding [One decision](../transfer/README.md) from a separate call. Require the same evidence text through the client confirmation after removing the equal-cost sentence from One. Show exact prompt agreement counts after this normalization. The suffix, response schema and collection times differ. Analyze only after all four required profiles have sealed.

The question is whether adding a truthful count improves all decisions as the relative cost of breaking a working installation changes. Do not infer that from an aggregate Brier improvement. Keep the original expected Brier comparison primary in the forecast study. This exploratory analysis has no hypothesis tests, synthetic confidence values or additional model calls. Give equally weighted pooled and individual project results. Do not pool profiles.

## Decision curve

Use G for the cost of a regression and M for missing a repair. Normalize their sum to one and let t = G/(G+M). Vary t over [0,1]. A switch is assumed to deploy the correct alternative perfectly. Convert each forecast of A into a forecast f of a faulty start by complementing when the installed mode is A. Use b for its known conditional probability under the assignment. The controller switches exactly when f > t. On a tie it keeps the installation.

- A keep costs b(1−t). A switch costs (1−b)t.
- The benchmark acts on b. Also show always keeping, always switching and acting on a constant one-half forecast.
- Report Raw cost minus Count cost. Positive values favor Count. Analyze all ten half-open intervals [j/10,(j+1)/10) and the point t = 1. Report both one-sided limits, changes of sign, exact lengths where each view is better and lengths of ties. Length is geometric, with no claim about the distribution of user costs. Report exact equal-price results, with errors on working and faulty masses separately, including the direct One answers.
- Use the common valid forecast pairs for the comparison. Report coverage and repeat the calculation on all assignments with missing forecasts interpreted as KEEP at every price. A fallback of zero on the faulty-start scale has this effect. For missing direct choices use KEEP in that separate replay. Report missing deliveries explicitly. At equal price, count disagreements between the forecast controller and One. Distinguish ties of the forecast, decisive forecasts and missing responses. Include the counterfactual in which tied forecasts switch. Compare direct menu errors only at equal price, the instruction they actually received.
- Integrate each forecast decision curve over t exactly. Twice the area equals expected binary Brier loss, including irreducible noise. The oracle area recovers the noise term. Check both identities and the archived forecast totals on their own valid supports. Under fallback, keep the forecast-study penalty separate.

## Source and finite check

The binary elementary losses and the factor two follow [Ehm, Gneiting, Jordan and Krüger, 2015, version 2, p. 9, eqs. 14–15](https://arxiv.org/pdf/1503.08195v2#page=9). Their §3.3 introduces Murphy diagrams. We integrate over the experimental conditional law of the client, using the probability of needing a change. We claim no new scoring rule.

A single analytical example suffices to show the issue. Take b = .4 and forecasts .1 and .5. Moving to .5 reduces expected Brier loss from .33 to .25. If t = .45, the .1 controller keeps at cost .22. The .5 controller switches at cost .27. An improved aggregate score can make the decision worse at that cost ratio.
