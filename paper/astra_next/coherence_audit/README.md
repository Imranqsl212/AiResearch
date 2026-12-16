# Independent check of the four posterior offers

This check uses only the offer design and synthetic choices. Each four-symbol
string follows cheap, standard, expensive, unavailable in that order. K means
keep the installed mode, S switch, A ask the client, L ask the runner and ?
an invalid choice. A means ASK here even if the installed mode is called A
on the wire. Each group fixes the project, start, producer and match fraction.
The raw offer gives different evidence and is outside this comparison.

In [the question constructor](../clarify/plan.py), these four offers use the
same header, posterior evidence, labels and action order. The order key uses
the project, start and producer. Only the two-digit fee or the availability
digit varies in the prompt. The sequence of calls is shuffled separately.

## Complete optimal strings

Use one common parameter pair for all four offers. Relative to keeping, the
gains in units of a mistake are 0 for K, r − d for S, ar − c for A and −c
for L. Here r is the probability mass repaired by a switch, d the mass
damaged, a the chance of an answer and c the fee divided by 100. All fees
are positive so L always loses to K. An invalid choice never gets credit.
Every tie permits any maximizing choice independently in each offer.

With perfect execution r = b and d = 1 − b, where b is the probability
that the installation is faulty. A timely answer is possible with probability
4/5 in the first three offers. A is optimal there if and only if
5c/4 ≤ b ≤ 5(1 − c)/6, by comparing its gain to each direct action.

| Offer | Fee in points | Range of b for ASK |
| --- | ---: | --- |
| Cheap | 5 | [1/16, 19/24] |
| Standard | 20 | [1/4, 2/3] |
| Expensive | 45 | Empty |
| Unavailable | 20 | Empty since a = 0 |

For **fixed** b of 1, 4, 5, 6 and 9 tenths respectively, the optimal strings
are `AKKK`, `AAKK`, `AADD`, `AASS` and `SSSS`, where each D independently
stands for K or S. For **belief**, allow any common b in [0, 1]. The two
intervals are nested. Below 1/2 the better direct action is K, above 1/2
it is S, and at 1/2 the first two offers strictly favor ASK. This yields
exactly eight strings, `KKKK`, `SSSS`, `AKKK`, `ASSS` and the four
expansions of `AADD`. Endpoint ties introduce no others.

With imperfect execution the maximum acceptable fee for a possible reply
is t = 4r/5 − max(0, r − d). If r ≤ d this is 4r/5. Otherwise it is
d − r/5 ≤ 4d/5. Hence t ≤ (4/5) min(r, d). The **quality** rectangle
0 ≤ r ≤ b and 0 ≤ d ≤ 1 − b gives an upper bound of (4/5) min(b, 1 − b).
The **flexible** triangle r, d ≥ 0 and r + d ≤ 1 gives an upper bound of
2/5. Every nonnegative t up to the respective bound is attained by setting
r = d = 5t/4, which also ties the two direct actions. Negative t adds no
new choices. The expensive and unavailable offers thus always require
a direct action. The remaining ASK decisions must form a prefix.

| Complete strings | Witness r = d | Count | Feasible in quality |
| --- | ---: | ---: | --- |
| `DDDD` | 0 | 16 | All supplied b |
| `ADDD` | 1/10 | 8 | All supplied b |
| `AADD` | 1/4 | 4 | 4, 5 and 6 tenths |

All three rows are attainable in flexible. Fixed is contained in both
belief and quality, and each of those is contained in flexible. Belief and
quality can be incomparable. At b = 1/10, belief permits `AASS` and rules
out `KSKS`. Quality does the reverse. Compatibility allows ties and does
not establish that a selector used any particular belief.

## Partial observations and verification

Any feasible subset extends to a complete string by selecting a maximizing
action in each omitted offer under the same parameters. Conversely every
subset of matches with a complete optimal string is feasible. The verifier
enumerates these subsets in `subsets(pattern, model, b)` as bit masks, with
bits 0 through 3 in offer order and b a string such as `"4"`. For example,
`KASS` under belief can retain the first choice alone or any subset of the
last three. The largest cardinality is three. This counts simultaneous
agreements without requiring a unique explanation for them.

There is a short independent check on the flexible maximum. Discard every
L or ?, then any A in the expensive or unavailable offer. If cheap is
direct and standard is A, discard either one of this pair. Each discard
is necessary and the remaining choices extend to a row of the table, so
the number retained is the maximum. Quality has the same rule except
at b = 1/10 or 9/10, where every standard A must be discarded regardless
of the cheap choice.

From `paper/astra_next`, run the standalone tests and then compare the
synthetic lookup when available.

~~~sh
python3 -B -S -m unittest coherence_audit.test_verify
python3 -B -S -m coherence_audit.verify
~~~

The tests independently maximize integer-scaled gains on a grid of step
1/240 containing all interval endpoints and witnesses above. They check the
complete sets, all 16 observation masks per string and the 12,500 maxima
from 625 strings, five probabilities and four classes. The proof above
excludes additional strings between grid
points. The comparison reads only `../coherence/lookup.json` and checks its
keys, types and every count. Neither command needs any recorded decisions.
