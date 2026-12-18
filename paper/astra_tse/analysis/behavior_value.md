# How much is a reference result worth for choosing a file?

This derivation interprets the [migration follow-up](../holdout/protocol.md). It is an additional diagnostic. Its test-input version describes an optimistic rule allowed to choose its policy **after** seeing the test outcomes. Only the policies fixed on the earlier inputs are used for the primary contrast.

## One package and one direction

One destination file must serve every input. For each setting z let d(z) be the mean mismatch rate for keeping the installation **minus** that for switching, using the explicit setting on the reference release to define the desired result. Positive d favors a switch. Under an equal prior, set

    m = (d(old) + d(new))/2
    v = (d(new) − d(old))/2.

When the archived result distinguishes its producer, the posterior on the newer setting takes the two values q and 1 − q with equal probability. The corresponding advantages of a switch are m + (2q − 1)v and m − (2q − 1)v. Their order is immaterial. If the result does not distinguish the producer, both advantages reduce to m. Let r be |2q − 1| in the first case and zero in the second.

With no signal the best file saves max(m,0) relative to keeping the installation. With the signal the expected saving is the average positive part of the two conditional advantages. The difference is

    G = max(0, r |v| − |m|) / 2.

To see this, substitute max(d,0) = (d + |d|)/2. The two linear terms average to m. The absolute terms average to max(|m|,r |v|). Equality at the decision boundary permits a tie with no reduction in loss. The sufficient and necessary condition for a strict reduction is r |v| > |m|. An observation can identify the producer perfectly and still have zero value because the preferred action never changes.

## What transfers to other inputs?

Write F and S for the test losses of the calibrated fixed and signal policies. Write F* and S* for the corresponding minima fitted to **all** test inputs in that direction. Both minima observe the same earlier probe as the calibrated policies. The latter can only condition on the visible result and the law.

    F − S = (F* − S*) + (F − F*) − (S − S*).

The first term is G computed using test losses. The remaining terms are excess losses due to calibration. The observed gain can exceed the fitted value if the fixed rule transfers poorly, or be negative if only the conditional rule transfers poorly. It is incorrect to describe G as a general upper bound on the difference of two calibrated risks. The identity holds separately in each direction. For these data r is 0.8 whenever the two archived results differ and zero otherwise.

The [analysis](behavior_value.py) reconstructs these terms from the mismatch indicator columns of the [input ledger](../results/holdout.csv), without any calls to packages or language models. It checks the test-input expression against the fitted policies in the [locked scorer](../holdout/score.py). Exact fractions in the [result table](../results/behavior_value.csv) include a column for the strict threshold on |2q − 1| above which a distinguishable signal could help under the fitted losses. A threshold of zero admits any non-neutral law. The word never means that even perfectly revealing the producer would not improve on the best fixed action with the chosen probe. This quantity refers to the same fixed input panel. Extrapolation to another caller requires new measurements.
