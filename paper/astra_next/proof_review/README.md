# Independent check of the finite log tests

**All 72 reported losses agree.** I found no counterexample to the fixed or adaptive bounds, including the minimum supports of 30 and 60 for the one-third error margin. The 40/60 bound in [PANEL.md](../PANEL.md) applies to four individual binary queries with fixed context. A simple additional feature can break it, even with balanced requests.

From the checkout root, run

~~~sh
python3 -B -S paper/astra_next/proof_review/check.py
python3 -B -S paper/astra_next/proof_review/omissions.py
~~~

The only input is the public [schedule](../identification/decks.json). The checks import no project code and use no responses, saved certificates or fitted baselines. They do not audit empirical results or the historical attribution of the designs.

## Loss and support

[check.py](check.py) reconstructs the two grid families by row and column frequencies. It labels each cell of the ternary cube (unknown, zero, one) with the signed excess of high over low rows. For fixed positions, sum the absolute excesses on a common projection. For adaptive queries, maximize the sum over the two children separately at each cell, proceeding from complete words upward. The loss is half the sample size minus half the resulting sum. Thus six adaptive queries suffice on `quad60`, while six fixed queries cost 12 errors. Four queries of either kind cost 20.

Here are independent integer certificates for the [support argument](../identification/README.md). For a vector of coefficients, form a square matrix on equal-size subsets by indexing the vector by intersection size, starting at zero.

* On triples, the matrices given by `(0, 0, 1, −1)` and `(9, −11, 19, −1)` multiply to 400 times the identity. Let the first matrix be M and let W record triple containment in canonical four-sets. Then MW is twice the triple-majority error indicator. Each pair in the intersection contributes two contained triples, with a correction of four when the whole triple is contained. At the optimum all triple majorities tie their average loss N/3. Since M has row sum 20 and is invertible, every triple has canonical weight N/30. This requires at least 30 canonical sets.
* With four queries, a fair tie is an average of deterministic tie assignments. At the optimum none can improve, so changing any one tied word's action must leave loss unchanged. Summing the word balances gives the intersection-two matrix times the signed orientation weights equal to zero. On four-sets, `(0, 0, 1, 0, 0)` times `(4, −5, 6, −8, −2)` gives 540 times the identity. Both orientations therefore have equal weight, requiring at least 60 rows. The checker also verifies the [listed spectrum](../related/design.md) by matrix powers.
* At eight queries, each row ties on 15 of 45 omissions. Equality at the optimal 1/6 loss requires equal weights across every tied pair. The checker verifies connectivity on all 420 rows.

## A smaller test for a single error

Let m be the minimum number of rows needed to force at least one mistake from every fixed eight-position rule. This first audit established **18 ≤ m ≤ 25**. [omissions.py](omissions.py) gives a 13-low, 12-high witness covering all 45 omitted pairs. One extra distinct high row balances the labels. These are separate constructions from the panel schedules. The later [forest reduction and balanced witness](../eight_min/README.md) narrow the interval to **m = 24**. A [second enumeration](../eight_audit/README.md) independently checked the 23-row exclusion and the witness. The smaller degree argument below remains a fast check of the weaker bound.

For the lower bound, pad any smaller witness to 17 distinct rows. Let the two families of canonical sets have sizes a and b. Sort the ten points by their pairs of family degrees. For each point, disjoint cross-family pairs must accommodate 9 omissions containing it and 36 excluding it. For two points the four analogous demands are 1, 8, 8 and 28. The checker enumerates degree profiles and possible joint degrees using these demands, allowing even overlapping sets away from those points. Joint degrees at each point must sum to three times its degree in each family. Also, at most five distinct four-sets fit in any five points. No profile survives these necessary conditions.

## How the interpretation can fail

**One global count plus one bit.** Request `AAAAABBBBB`. Let b count executed A labels and let x be the third agreement bit. Follow if x is one when b is 1 modulo 4, or x is zero when b is 3 modulo 4. This gets **44/60** on `quad60`. The histogram alone gets at most 30/60 for every balanced request string.

In fact a histogram and at most three fixed bits suffice for at least 44/60 for *every* request string. Rename the less frequent requested label A and write R for its positions. Let X be the set of agreements. The true weight is

    10 − |R| − b + 2 |R ∩ X|.

For |R| ≤ 3, read R. Otherwise take the canonical block B containing any triple of R and replace R in the intersection by its symmetric difference with B, which has size at most three. Predict six for residue 2 modulo 4 and four for residue 0. This works exactly when |B ∩ X| is even. Among the 30 blocks, 18 meet B twice, three miss it and one equals it. Complements preserve parity. The extra count uses the whole field, so this example is outside the coordinate class. A useful additional baseline would fit the histogram jointly with selected bits per fixed context.

**Realized scores and fitting.** A single randomly selected triple used throughout `quad60` gives exactly 40 matches by majority. Fresh independent uniform triples give a binomial count with 60 trials and success probability 2/3. The chance of exceeding 40 is about 45.16% under this particular rule. It provides no general significance test. For direct fitting, use the observed valid labels in the cells. A synthetic respondent reversing every target has zero policy matches and still forces 20 errors for every best four-query fit. State the distance bound *for each comparator separately*. The discrepant rows can differ across comparators. Keep the full scheduled denominator for policy agreement and report the valid denominator for the fit.
