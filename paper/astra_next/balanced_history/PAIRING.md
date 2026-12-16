# Does the direction of a switch depend on how we pair the logs?

Exploratory extension on 16 December 2026. We inspected the schedule and progress counts while collection was running. We had not opened any of the new answers. The earlier panel, including its [overlapping swaps](../transpositions/README.md), had already been scored. This adds no calls and does not change the [primary outcome](PROTOCOL.md).

## Intervention

Use only the 40 new execution words in each of 16 contexts. Pair every four-match word once with a six-match word by exchanging one executed A with one executed B. Hold the other eight letters and all other prompt text fixed. Fit no choices and allow no repeated endpoint. Apply **the same matching to all contexts and profiles**. Repeat for every such matching. Exclude the 128 repeated calls per profile.

Define a gain as inversion on the low row and following on the high row. A loss does the reverse. A pair with an invalid choice is incomplete. Count unchanged valid decisions separately. Report sharp minimum and maximum gains, losses, unchanged and incomplete pairs over these common matchings per profile. For a direct comparison report sharp bounds on the difference in gain counts for each pair of profiles, still using the same matches for both. These are sensitivity ranges, not confidence intervals. The pair count per profile is 320. Complete otherwise missing endpoint actions in both directions to bound the signed count. Do not replace a failed delivery in the primary result.

## What is fixed by the design?

There are 70 possible exchanges per context. Among the 20 words on each side, a given column agrees with the request in eight low words and twelve high ones. An exchange must correct two mismatches. Thus **each of the ten columns changes exactly four times under every perfect matching**. No optimization can put extra weight on the end of the log. The joint distribution of swapped positions can still change.

Write F₆ and F₄ for counts of following the display at six and four matches. With complete answers the gain count minus the loss count is F₆ − F₄ for every matching. The primary score is 320 + F₆ − F₄. A single endpoint, matched once, contributes to the signed count at most once. Thus the choice of matching can change a claim about switching in the correct direction without changing the net count. A tendency to switch on many pairs can coexist with little net movement.

## Two independent calculations

Count every perfect matching and check equal column usage. Our preliminary design count by recursion on occupied columns is 16,829. For an independent sensitivity check use a minimum assignment calculation on the common graph, giving each exchange the number of contexts with the event of interest. Publish separately the results for a uniform draw over matchings as a descriptive average. No exchange distribution is assumed for a future deployment.
